import os
import shutil
import tempfile
import time
from pathlib import Path
from typing import Any

from bench.drivers import IndexStats, QueryResult
from bench.drivers.dense import models_dir
from bench.embed_cache import install

QUERY_MAX_CHARS = 8000
ENV = "bench"


class OmniGraphDriver:
    def __init__(self) -> None:
        self.home = Path(tempfile.mkdtemp(prefix="omni-home-"))
        os.environ["OMNI_HOME"] = str(self.home)
        self.workspace = ""
        self.project = ""
        self.service: Any = None

    def index(self, repo_dir: Path, cache_key: str, use_cache: bool = True) -> IndexStats:
        from omni.envs import Service

        (self.home / "config.toml").write_text(f'profile = "en"\nmodels_dir = "{models_dir().as_posix()}"\n',
                                               encoding="utf-8")
        start = time.perf_counter()
        self.service = Service(self.home)
        cache = install(self.service.embedder, read=use_cache)
        report = self.service.add([repo_dir], ENV)
        seconds = time.perf_counter() - start
        self.workspace, self.project = str(repo_dir), repo_dir.name
        from omni.autosync import pending_embed

        db = self.service.db(ENV)
        missing, queued = pending_embed(db, self.service.model_id)
        symbols = db.execute("SELECT COUNT(*) FROM nodes WHERE kind = 'symbol'").fetchone()[0]
        return IndexStats(seconds, int(getattr(report, "changed", 0) or 0), int(symbols),
                          extra={"report": repr(report)[:500], "chunks_missing_vectors": missing, "embed_job_queued": queued,
                                 **cache.stats()})

    def query(self, problem_statement: str, top_k: int = 20, variant: str = "") -> QueryResult:
        from omni.tools import dispatch

        text = problem_statement[:QUERY_MAX_CHARS]
        start = time.perf_counter()
        if variant == "omnigraph_brief":
            found = dispatch(self.service, "omni_brief", {"query": text, "workspace_path": self.workspace,
                                                          "intent": "debug"})
        else:
            found = dispatch(self.service, "omni_search", {"query": text, "workspace_path": self.workspace,
                                                           "limit": top_k})
        latency = (time.perf_counter() - start) * 1000
        files, symbols = self.locations(found.get("items", []))
        extra = {"query_truncated": len(problem_statement) > QUERY_MAX_CHARS, "items": len(found.get("items", [])),
                 "brief_tokens": found.get("tokens")}
        return QueryResult(files[:top_k], symbols[:top_k], latency, extra=extra)

    def relative(self, path: str) -> str:
        prefix = self.project + "/"
        return path[len(prefix):] if path.startswith(prefix) else path

    def locations(self, items: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
        files: list[str] = []
        symbols: list[str] = []
        for item in items:
            if not item.get("path"):
                continue
            path = self.relative(str(item["path"]))
            if path not in files:
                files.append(path)
            if item.get("kind") == "symbol" and item.get("title"):
                key = f"{path}:{item['title']}"
                if key not in symbols:
                    symbols.append(key)
        return files, symbols

    def close(self) -> None:
        if self.service is not None:
            self.service.close()
        shutil.rmtree(self.home, ignore_errors=True)
