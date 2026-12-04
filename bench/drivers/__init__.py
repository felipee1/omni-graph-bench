import os
import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from bench.symbols import Definition, definitions

MAX_FILE_BYTES = 1_000_000
SKIP_DIRS = {".git", "node_modules", ".tox", ".venv", "venv", "__pycache__", "build", "dist"}
DRIVERS = ("bm25", "dense", "codebase_memory", "graphify", "omnigraph_brief", "omnigraph_search")


@dataclass
class IndexStats:
    seconds: float
    files: int
    units: int
    peak_rss_mb: float = 0.0
    llm_tokens: int = 0
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class QueryResult:
    files: list[str]
    symbols: list[str]
    latency_ms: float
    llm_tokens: int = 0
    extra: dict[str, Any] = field(default_factory=dict)


class Driver(Protocol):
    def index(self, repo_dir: Path, cache_key: str, use_cache: bool = True) -> IndexStats: ...

    def query(self, problem_statement: str, top_k: int = 20, variant: str = "") -> QueryResult: ...

    def close(self) -> None: ...


@dataclass
class SourceFile:
    path: str
    text: str
    defs: list[Definition]


def source_files(repo_dir: Path) -> Iterator[SourceFile]:
    for root, dirs, names in os.walk(repo_dir):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            full = Path(root) / name
            if full.suffix != ".py" or full.stat().st_size > MAX_FILE_BYTES:
                continue
            data = full.read_bytes()
            yield SourceFile(full.relative_to(repo_dir).as_posix(), data.decode("utf-8", "replace"), definitions(data))


def tokens(text: str) -> list[str]:
    found: list[str] = []
    for word in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text):
        parts = [p for p in re.split(r"_+|(?<=[a-z0-9])(?=[A-Z])", word) if p]
        found.append(word.lower())
        if len(parts) > 1:
            found += [p.lower() for p in parts]
    return found


def make(name: str) -> Driver:
    if name == "bm25":
        from bench.drivers.bm25 import Bm25Driver

        return Bm25Driver()
    if name == "dense":
        from bench.drivers.dense import DenseDriver

        return DenseDriver()
    if name == "codebase_memory":
        from bench.drivers.codebase_memory import CodebaseMemoryDriver

        return CodebaseMemoryDriver()
    if name == "graphify":
        from bench.drivers.graphify import GraphifyDriver

        return GraphifyDriver()
    if name in ("omnigraph", "omnigraph_brief", "omnigraph_search"):
        from bench.drivers.omnigraph import OmniGraphDriver

        return OmniGraphDriver()
    raise ValueError(f"unknown driver {name!r}; choose from {', '.join(DRIVERS)}")
