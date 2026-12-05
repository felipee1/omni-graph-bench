import json
import threading
import time
from pathlib import Path

import psutil

from bench.dataset import RESULTS
from bench.drivers.codebase_memory import CodebaseMemoryDriver
from bench.repos import checkout
from bench.worker import tree_peak_mb

# the largest blind-set commits of the smallest and largest repo
TARGETS = [("psf/requests", "a0df2cbb10419037d11d04352b3175405ab52941"), ("sympy/sympy", "514579c655bf22e2af14f0743376ae1d7befe345")]


def watch(stop: threading.Event, peaks: dict[int, tuple[str, float]]) -> None:
    # codebase-memory-mcp indexes in a short-lived child process, so its peak is sampled while it is alive
    while not stop.is_set():
        for child in psutil.Process().children(recursive=True):
            try:
                mb = float(getattr(child.memory_info(), "peak_wset", child.memory_info().rss)) / 2**20
                peaks[child.pid] = (child.name(), max(mb, peaks.get(child.pid, ("", 0.0))[1]))
            except psutil.Error:
                pass
        time.sleep(0.05)


def measure(repo: str, sha: str) -> dict[str, object]:
    with checkout(repo, sha) as repo_dir:
        driver, stop, peaks = CodebaseMemoryDriver(), threading.Event(), {}
        thread = threading.Thread(target=watch, args=(stop, peaks))
        thread.start()
        stats = driver.index(Path(repo_dir), f"{repo.replace('/', '__')}@{sha[:12]}")
        harness = tree_peak_mb()
        stop.set()
        thread.join()
        driver.close()
    own = float(getattr(psutil.Process().memory_info(), "peak_wset", 0)) / 2**20
    cbm = {f"{name}:{pid}": round(mb, 1) for pid, (name, mb) in peaks.items() if name.startswith("codebase-memory-mcp")}
    return {"repo": repo, "base_commit": sha, "nodes": stats.units, "harness_peak_mb": harness, "worker_peak_mb": round(own, 1),
            "cbm_process_peaks_mb": cbm, "true_peak_upper_bound_mb": round(own + sum(cbm.values()), 1)}


if __name__ == "__main__":
    found = [measure(repo, sha) for repo, sha in TARGETS]
    (RESULTS / "swe_lite" / "cbm_ram_check.json").write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(found, indent=1))
