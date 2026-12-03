import hashlib
import json
import os
import platform
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

from bench.dataset import CACHE
from bench.drivers import IndexStats, QueryResult

VERSION = "v0.12.1"
RELEASES = "https://github.com/DeusData/codebase-memory-mcp/releases/download"
TOOL_DIR = CACHE / "tools" / "codebase-memory-mcp" / VERSION
CALL_TIMEOUT = 900.0


def asset() -> str:
    system = {"Windows": "windows", "Darwin": "darwin", "Linux": "linux"}[platform.system()]
    arch = "arm64" if platform.machine().lower() in ("arm64", "aarch64") else "amd64"
    return f"codebase-memory-mcp-{system}-{arch}." + ("zip" if system == "windows" else "tar.gz")


def binary() -> Path:
    if override := os.environ.get("CBM_BIN"):
        return Path(override)
    name = "codebase-memory-mcp.exe" if platform.system() == "Windows" else "codebase-memory-mcp"
    return TOOL_DIR / "bin" / name


def install() -> Path:
    if binary().exists():
        return binary()
    TOOL_DIR.mkdir(parents=True, exist_ok=True)
    archive, sums = TOOL_DIR / asset(), TOOL_DIR / "checksums.txt"
    urllib.request.urlretrieve(f"{RELEASES}/{VERSION}/checksums.txt", sums)
    urllib.request.urlretrieve(f"{RELEASES}/{VERSION}/{asset()}", archive)
    expected = next(line.split()[0] for line in sums.read_text().splitlines() if line.split()[-1] == asset())
    actual = hashlib.sha256(archive.read_bytes()).hexdigest()
    if actual != expected:
        archive.unlink()
        raise RuntimeError(f"checksum mismatch for {asset()}: {actual} != {expected}")
    if archive.suffix == ".zip":
        with zipfile.ZipFile(archive) as bundle:
            bundle.extractall(TOOL_DIR / "bin")
    else:
        shutil.unpack_archive(archive, TOOL_DIR / "bin")
    return binary()


class McpClient:
    def __init__(self, command: list[str], env: dict[str, str]) -> None:
        self.proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     env=env, text=True, encoding="utf-8", errors="replace")
        self.lines: queue.Queue[str] = queue.Queue()
        threading.Thread(target=self.pump, daemon=True).start()
        self.next_id = 0
        self.request("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                    "clientInfo": {"name": "omni-graph-bench", "version": "0.1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def pump(self) -> None:
        assert self.proc.stdout is not None
        for line in self.proc.stdout:
            self.lines.put(line)

    def send(self, message: dict[str, Any]) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(message) + "\n")
        self.proc.stdin.flush()

    def request(self, method: str, params: dict[str, Any], timeout: float = CALL_TIMEOUT) -> Any:
        self.next_id += 1
        self.send({"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params})
        deadline = time.monotonic() + timeout
        while True:
            line = self.lines.get(timeout=max(deadline - time.monotonic(), 0.001))
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            if message.get("id") == self.next_id:
                if "error" in message:
                    raise RuntimeError(f"{method}: {message['error']}")
                return message["result"]

    def tool(self, name: str, arguments: dict[str, Any]) -> Any:
        result = self.request("tools/call", {"name": name, "arguments": arguments})
        text = "".join(c.get("text", "") for c in result.get("content", []) if c.get("type") == "text")
        if result.get("isError"):
            raise RuntimeError(f"{name}: {text[:500]}")
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text

    def close(self) -> None:
        self.proc.kill()
        self.proc.wait(timeout=30)


def isolated_env(home: Path) -> dict[str, str]:
    env = dict(os.environ)
    for name in ("HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME"):
        env[name] = str(home)
    return env


SYMBOL_LABELS = {"Function", "Method", "Class"}


def rows_of(payload: Any) -> list[dict[str, Any]]:
    if not isinstance(payload, dict) or not isinstance(payload.get("rows"), list):
        return []
    cols = payload.get("cols", [])
    return [dict(zip(cols, row, strict=False)) if isinstance(row, list) else row for row in payload["rows"]]


class CodebaseMemoryDriver:
    def __init__(self) -> None:
        self.home = Path(tempfile.mkdtemp(prefix="cbm-home-"))
        self.client: McpClient | None = None
        self.project = ""
        self.repo_dir = Path()

    def index(self, repo_dir: Path, cache_key: str, use_cache: bool = True) -> IndexStats:
        exe = binary()
        if not exe.exists():
            raise RuntimeError(f"codebase-memory-mcp binary missing at {exe}; run python -m bench.drivers.codebase_memory install")
        start = time.perf_counter()
        self.client = McpClient([str(exe)], isolated_env(self.home))
        self.project = cache_key.replace("@", "-").replace(".", "-")
        self.repo_dir = repo_dir
        result = self.client.tool("index_repository", {"repo_path": str(repo_dir), "name": self.project})
        seconds = time.perf_counter() - start
        info = result if isinstance(result, dict) else {"raw": str(result)[:500]}
        self.project = str(info.get("project", self.project))
        return IndexStats(seconds, int(info.get("files", 0) or 0), int(info.get("nodes", 0) or 0),
                          extra={"index_result": json.dumps(info)[:1000], "pid": self.client.proc.pid})

    def query(self, problem_statement: str, top_k: int = 20, variant: str = "") -> QueryResult:
        assert self.client is not None
        start = time.perf_counter()
        payload = self.client.tool("search_graph", {"project": self.project, "query": problem_statement, "limit": top_k * 5,
                                                    "format": "json", "max_output_tokens": 100_000})
        latency = (time.perf_counter() - start) * 1000
        rows = rows_of(payload)
        files: list[str] = []
        symbols: list[str] = []
        for row in rows:
            path = str(row.get("file") or "").replace("\\", "/")
            # drops synthetic entries such as '<python-builtins>' that have no file in the repo
            if not path or not (self.repo_dir / path).is_file():
                continue
            if path not in files:
                files.append(path)
            name = qualified_in_file(str(row.get("qn") or ""), path)
            if row.get("label") in SYMBOL_LABELS and name and f"{path}:{name}" not in symbols:
                symbols.append(f"{path}:{name}")
        extra = {"rows": len(rows), "search_mode": payload.get("search_mode") if isinstance(payload, dict) else None}
        return QueryResult(files[:top_k], symbols[:top_k], latency, extra=extra)

    def close(self) -> None:
        if self.client is not None:
            self.client.close()
        shutil.rmtree(self.home, ignore_errors=True)


def qualified_in_file(qn: str, path: str) -> str:
    module = path.removesuffix(".py").replace("/", ".")
    for marker in (module + ".", module.removesuffix(".__init__") + "."):
        if marker in qn:
            return qn.split(marker, 1)[1]
    return ""


def check() -> None:
    exe = install()
    client = McpClient([str(exe)], isolated_env(Path(tempfile.mkdtemp(prefix="cbm-check-"))))
    try:
        info = client.request("tools/list", {}, timeout=60)
        names = sorted(t["name"] for t in info["tools"])
        missing = {"index_repository", "search_graph"} - set(names)
        print(json.dumps({"binary": str(exe), "version": VERSION, "tools": names, "missing": sorted(missing)}, indent=2))
        if missing:
            raise SystemExit(1)
    finally:
        client.close()


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "check"
    if command == "install":
        print(install())
    else:
        check()
