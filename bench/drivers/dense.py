import os
import time
from pathlib import Path

import numpy as np
from omni.models import Embedder, embedder

from bench.drivers import IndexStats, QueryResult, source_files
from bench.embed_cache import install

# 20-line windows average ~200 BGE tokens; 40-line windows (~385 tokens) cost 2x per line on CPU attention
CHUNK_LINES = 20
OVERLAP = 0


def models_dir() -> Path:
    return Path(os.environ.get("OMNI_MODELS_DIR", Path.home() / ".omni-graph" / "models"))


class DenseDriver:
    def __init__(self) -> None:
        self.model: Embedder | None = None
        self.chunks: list[tuple[str, int, int]] = []
        self.symbols_by_file: dict[str, list[tuple[str, int, int]]] = {}
        self.matrix = np.zeros((0, 384), dtype=np.float32)

    def index(self, repo_dir: Path, cache_key: str, use_cache: bool = True) -> IndexStats:
        start = time.perf_counter()
        self.model = embedder("en", models_dir())
        # same quantized model as OmniGraph; arena shrinkage only in this worker process to bound RAM
        self.model.run_options.add_run_config_entry("memory.enable_memory_arena_shrinkage", "cpu:0")
        cache = install(self.model, read=use_cache)
        parts = [np.zeros((0, 384), dtype=np.float32)]
        for source in source_files(repo_dir):
            lines = source.text.splitlines()
            self.symbols_by_file[source.path] = [(d.name, d.start, d.end) for d in source.defs]
            texts: list[str] = []
            for first in range(0, max(len(lines), 1), CHUNK_LINES - OVERLAP):
                last = min(first + CHUNK_LINES, len(lines))
                self.chunks.append((source.path, first + 1, last))
                texts.append(source.path + "\n" + "\n".join(lines[first:last]))
                if last >= len(lines):
                    break
            # one call per file so unchanged files hit the cache; batch=1 ran 111 chunks/s vs 55 at batch=8 on 6 cores
            parts.append(self.model.embed(texts, batch=1))
        self.matrix = np.vstack(parts)
        return IndexStats(time.perf_counter() - start, len(self.symbols_by_file), len(self.chunks),
                          extra={"embedder": self.model.spec.name, "onnx": self.model.spec.onnx, **cache.stats()})

    def query(self, problem_statement: str, top_k: int = 20, variant: str = "") -> QueryResult:
        assert self.model is not None
        start = time.perf_counter()
        scores = self.matrix @ self.model.embed([problem_statement], query=True)[0]
        files: list[str] = []
        symbols: list[str] = []
        for i in np.argsort(-scores, kind="stable"):
            path, first, last = self.chunks[i]
            if path not in files:
                files.append(path)
            for name, start_line, end_line in self.symbols_by_file[path]:
                key = f"{path}:{name}"
                if start_line <= last and first <= end_line and key not in symbols:
                    symbols.append(key)
            if len(files) >= top_k and len(symbols) >= top_k:
                break
        return QueryResult(files[:top_k], symbols[:top_k], (time.perf_counter() - start) * 1000)

    def close(self) -> None:
        pass
