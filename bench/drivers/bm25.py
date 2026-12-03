import time
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

from bench.drivers import IndexStats, QueryResult, source_files, tokens


class Bm25Driver:
    def __init__(self) -> None:
        self.paths: list[str] = []
        self.symbols: list[str] = []
        self.files_index: BM25Okapi | None = None
        self.symbols_index: BM25Okapi | None = None

    def index(self, repo_dir: Path, cache_key: str, use_cache: bool = True) -> IndexStats:
        start = time.perf_counter()
        file_docs: list[list[str]] = []
        symbol_docs: list[list[str]] = []
        for source in source_files(repo_dir):
            self.paths.append(source.path)
            file_docs.append(tokens(source.path) + tokens(source.text))
            lines = source.text.splitlines()
            for d in source.defs:
                self.symbols.append(f"{source.path}:{d.name}")
                symbol_docs.append(tokens(source.path) + tokens(d.name) + tokens("\n".join(lines[d.start - 1 : d.end])))
        self.files_index = BM25Okapi(file_docs or [[""]])
        self.symbols_index = BM25Okapi(symbol_docs or [[""]])
        return IndexStats(time.perf_counter() - start, len(self.paths), len(self.symbols))

    def query(self, problem_statement: str, top_k: int = 20, variant: str = "") -> QueryResult:
        assert self.files_index is not None and self.symbols_index is not None
        start = time.perf_counter()
        words = tokens(problem_statement)
        files = top(self.files_index.get_scores(words), self.paths, top_k)
        symbols = top(self.symbols_index.get_scores(words), self.symbols, top_k)
        return QueryResult(files, symbols, (time.perf_counter() - start) * 1000)

    def close(self) -> None:
        pass


def top(scores: np.ndarray, names: list[str], k: int) -> list[str]:
    if not names:
        return []
    order = np.argsort(-scores, kind="stable")[:k]
    return [names[i] for i in order]
