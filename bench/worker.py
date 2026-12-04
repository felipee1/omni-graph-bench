import contextlib
import json
import queue
import subprocess
import sys
import threading
import time
import traceback
from dataclasses import asdict
from pathlib import Path
from typing import Any, TextIO

import psutil

from bench.drivers import Driver, make


def peak_mb(process: psutil.Process) -> float:
    info = process.memory_info()
    # shortcut: peak working set is Windows-only; elsewhere this is current RSS, so sample right after indexing
    return float(getattr(info, "peak_wset", info.rss)) / 2**20


def tree_peak_mb() -> float:
    me = psutil.Process()
    total = peak_mb(me)
    for child in me.children(recursive=True):
        with contextlib.suppress(psutil.Error):
            total += peak_mb(child)
    return round(total, 1)


def handle(driver: Driver, request: dict[str, Any]) -> dict[str, Any]:
    if request["op"] == "index":
        stats = driver.index(Path(request["repo_dir"]), request["cache_key"], bool(request.get("use_cache", True)))
        # a driver that ran a finished subprocess (graphify extract) reports that peak itself
        stats.peak_rss_mb = max(stats.peak_rss_mb, tree_peak_mb())
        return asdict(stats)
    if request["op"] == "query":
        return asdict(driver.query(request["text"], int(request["top_k"]), str(request.get("variant", ""))))
    raise ValueError(f"unknown op {request['op']}")


def serve(name: str) -> None:
    protocol: TextIO = sys.stdout
    sys.stdout = sys.stderr
    driver = make(name)
    try:
        for line in sys.stdin:
            request = json.loads(line)
            if request["op"] == "close":
                break
            try:
                reply = {"ok": True, "result": handle(driver, request)}
            except Exception as error:
                traceback.print_exc()
                reply = {"ok": False, "error": f"{type(error).__name__}: {error}"[:1000]}
            protocol.write(json.dumps(reply) + "\n")
            protocol.flush()
    finally:
        driver.close()


def kill_tree(process: subprocess.Popen[str]) -> None:
    try:
        parent = psutil.Process(process.pid)
        for child in parent.children(recursive=True):
            child.kill()
        parent.kill()
    except psutil.Error:
        pass
    process.wait(timeout=30)


class Worker:
    def __init__(self, driver: str, log: Path) -> None:
        log.parent.mkdir(parents=True, exist_ok=True)
        self.log = log.open("a", encoding="utf-8")
        self.proc = subprocess.Popen([sys.executable, "-m", "bench.worker", driver], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=self.log, text=True, encoding="utf-8",
                                     cwd=Path(__file__).resolve().parent.parent)
        self.replies: queue.Queue[str] = queue.Queue()
        threading.Thread(target=self.pump, daemon=True).start()

    def pump(self) -> None:
        assert self.proc.stdout is not None
        for line in self.proc.stdout:
            self.replies.put(line)

    def call(self, request: dict[str, Any], timeout: float) -> dict[str, Any]:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(request) + "\n")
        self.proc.stdin.flush()
        deadline = time.monotonic() + timeout
        while True:
            try:
                line = self.replies.get(timeout=1.0)
            except queue.Empty:
                if self.proc.poll() is not None:
                    raise RuntimeError(f"worker exited with code {self.proc.returncode}; see {self.log.name}") from None
                if time.monotonic() > deadline:
                    self.kill()
                    raise TimeoutError(f"{request['op']} exceeded {timeout:.0f}s") from None
                continue
            try:
                reply: dict[str, Any] = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not reply.get("ok"):
                raise RuntimeError(reply.get("error", "worker error"))
            result: dict[str, Any] = reply["result"]
            return result

    def kill(self) -> None:
        kill_tree(self.proc)
        self.log.close()

    def close(self) -> None:
        if self.proc.poll() is None:
            try:
                assert self.proc.stdin is not None
                self.proc.stdin.write(json.dumps({"op": "close"}) + "\n")
                self.proc.stdin.flush()
                self.proc.wait(timeout=60)
            except (OSError, subprocess.TimeoutExpired):
                pass
            kill_tree(self.proc)
        self.log.close()


if __name__ == "__main__":
    serve(sys.argv[1])
