import contextlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import psutil

from bench.dataset import CACHE
from bench.drivers import IndexStats, QueryResult
from bench.drivers.codebase_memory import McpClient, isolated_env
from bench.symbols import Definition, definitions, innermost

VERSION = "0.9.126"
VENV = CACHE / "tools" / "graphify-venv"
SCRIPTS = VENV / ("Scripts" if sys.platform == "win32" else "bin")
EXE = ".exe" if sys.platform == "win32" else ""
# query_graph renders ~3 chars per token; 20k tokens keeps far more than top_k files before the budget cut
TOKEN_BUDGET = 20_000
NODE = re.compile(r"^NODE .*? \[src=(?P<src>[^ \]]*) loc=L?(?P<line>\d*)", re.MULTILINE)
SECRET = re.compile(r"API_KEY|TOKEN|SECRET|^AWS_|^AZURE_|^OLLAMA_|^GOOGLE_APPLICATION")


def offline_env(home: Path) -> dict[str, str]:
    env = {k: v for k, v in isolated_env(home).items() if not SECRET.search(k.upper())}
    env.pop("NO_PROXY", None)
    env.pop("no_proxy", None)
    # zero-LLM guard: no backend, no keys, and any HTTP client is pointed at a dead proxy
    env |= {"GRAPHIFY_BACKEND": "none", "GRAPHIFY_QUERY_LOG_DISABLE": "1",
            "HTTP_PROXY": "http://127.0.0.1:9", "HTTPS_PROXY": "http://127.0.0.1:9"}
    return env


def run_peak(command: list[str], env: dict[str, str], log: Path, timeout: float = 1800) -> tuple[int, float]:
    with log.open("w", encoding="utf-8") as out:
        proc = psutil.Popen(command, stdout=out, stderr=subprocess.STDOUT, env=env)
        peaks: dict[int, float] = {}
        deadline = time.perf_counter() + timeout
        while proc.poll() is None:
            # venv python.exe on Windows is a redirector, so the real interpreter and its AST workers are descendants
            try:
                members = [proc, *proc.children(recursive=True)]
            except psutil.Error:
                members = []
            if time.perf_counter() > deadline:
                for member in reversed(members):
                    with contextlib.suppress(psutil.Error):
                        member.kill()
                raise RuntimeError(f"{Path(command[0]).name} exceeded {timeout:.0f} s; process tree killed")
            for member in members:
                try:
                    info = member.memory_info()
                    peaks[member.pid] = max(peaks.get(member.pid, 0.0), float(getattr(info, "peak_wset", info.rss)) / 2**20)
                except psutil.Error:
                    pass
            time.sleep(0.1)
    # shortcut: sums each process's peak even if they peaked at different moments, an upper bound on the true joint peak
    return int(proc.returncode), sum(peaks.values())


def ranked(text: str, repo_dir: Path) -> tuple[list[str], list[str]]:
    files: list[str] = []
    symbols: list[str] = []
    defs: dict[str, list[Definition]] = {}
    for match in NODE.finditer(text):
        path = match["src"].replace("\\", "/")
        # drops concept/doc nodes with no file and synthetic sources that do not exist in the checkout
        if not path or not (repo_dir / path).is_file():
            continue
        if path not in files:
            files.append(path)
        if not match["line"] or not path.endswith(".py"):
            continue
        if path not in defs:
            defs[path] = definitions((repo_dir / path).read_bytes())
        line = int(match["line"])
        found = innermost(defs[path], line, line)
        if found is not None and f"{path}:{found.name}" not in symbols:
            symbols.append(f"{path}:{found.name}")
    return files, symbols


class GraphifyDriver:
    def __init__(self) -> None:
        self.work = Path(tempfile.mkdtemp(prefix="graphify-"))
        self.client: McpClient | None = None
        self.repo_dir = Path()

    def index(self, repo_dir: Path, cache_key: str, use_cache: bool = True) -> IndexStats:
        env = offline_env(self.work / "home")
        start = time.perf_counter()
        command = [str(SCRIPTS / f"python{EXE}"), "-m", "graphify", "extract", str(repo_dir), "--code-only", "--out", str(self.work)]
        code, peak = run_peak(command, env, self.work / "extract.log")
        log = (self.work / "extract.log").read_text(encoding="utf-8", errors="replace")
        graph = self.work / "graphify-out" / "graph.json"
        if code != 0 or not graph.exists():
            raise RuntimeError(f"graphify extract exited {code}: {log[-800:]}")
        self.client = McpClient([str(SCRIPTS / f"python{EXE}"), "-m", "graphify.serve", str(graph)], env)
        self.repo_dir = repo_dir
        # graphify builds its trigram and node caches on the first query; count that one-time build as indexing
        self.client.tool("query_graph", {"question": "index warm up", "token_budget": 50})
        seconds = time.perf_counter() - start
        data = json.loads(graph.read_text(encoding="utf-8"))
        files = {n.get("source_file") for n in data["nodes"] if n.get("source_file")}
        own = float(getattr(psutil.Process().memory_info(), "peak_wset", 0)) / 2**20
        return IndexStats(seconds, len(files), len(data["nodes"]), peak_rss_mb=round(own + peak, 1),
                          extra={"edges": len(data.get("links", [])), "graphify_version": version_of(),
                                 "extract_peak_mb": round(peak, 1), "llm_backend": "none", "log_tail": log[-600:]})

    def query(self, problem_statement: str, top_k: int = 20, variant: str = "") -> QueryResult:
        assert self.client is not None
        start = time.perf_counter()
        text = str(self.client.tool("query_graph", {"question": problem_statement, "token_budget": TOKEN_BUDGET}))
        latency = (time.perf_counter() - start) * 1000
        files, symbols = ranked(text, self.repo_dir)
        return QueryResult(files[:top_k], symbols[:top_k], latency,
                           extra={"node_lines": len(NODE.findall(text)), "head": text[:200]})

    def close(self) -> None:
        if self.client is not None:
            self.client.close()
        shutil.rmtree(self.work, ignore_errors=True)


def version_of() -> str:
    done = subprocess.run([str(SCRIPTS / f"python{EXE}"), "-c", "from importlib.metadata import version; print(version('graphifyy'))"],
                          capture_output=True, text=True, timeout=60, check=False)
    return done.stdout.strip() or "unknown"


def install() -> None:
    if not (SCRIPTS / f"graphify-mcp{EXE}").exists():
        subprocess.run(["uv", "venv", str(VENV), "--python", "3.12"], check=True)
        subprocess.run(["uv", "pip", "install", "--python", str(SCRIPTS / f"python{EXE}"), f"graphifyy[mcp]=={VERSION}"], check=True)
    print(json.dumps({"venv": str(VENV), "graphifyy": version_of(), "pinned": VERSION}))


if __name__ == "__main__":
    install()
