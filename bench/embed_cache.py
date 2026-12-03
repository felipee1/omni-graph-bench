import hashlib
import sqlite3
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from bench.dataset import CACHE

Matrix = NDArray[np.float32]
PATH = CACHE / "embed_cache.db"


def call_key(model_id: str, batch: int, texts: list[str]) -> bytes:
    digest = hashlib.sha256(f"{model_id}\x00{batch}\x00{len(texts)}".encode())
    for text in texts:
        encoded = text.encode("utf-8")
        digest.update(len(encoded).to_bytes(8, "little") + encoded)
    return digest.digest()


class EmbedCache:
    # keyed by the whole embed() call: a hit replays the exact float32 output that the same native call produces
    def __init__(self, model: Any, read: bool, path: Path = PATH) -> None:
        self.original: Callable[..., Matrix] = model.embed
        self.model_id = f"{model.spec.name}:{model.spec.onnx_sha256}"
        self.read = read
        self.hits = self.misses = 0
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("CREATE TABLE IF NOT EXISTS calls (key BLOB PRIMARY KEY, rows INTEGER, dims INTEGER, matrix BLOB)"
                        " WITHOUT ROWID")

    def embed(self, texts: list[str], query: bool = False, batch: int = 8) -> Matrix:
        if query or not texts:
            return self.original(texts, query=query, batch=batch)
        key = call_key(self.model_id, batch, texts)
        if self.read:
            row = self.db.execute("SELECT rows, dims, matrix FROM calls WHERE key = ?", (key,)).fetchone()
            if row is not None:
                self.hits += len(texts)
                return np.frombuffer(row[2], dtype=np.float32).reshape(row[0], row[1]).copy()
        matrix = np.ascontiguousarray(self.original(texts, query=False, batch=batch), dtype=np.float32)
        self.misses += len(texts)
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO calls VALUES (?, ?, ?, ?)", (key, *matrix.shape, matrix.tobytes()))
        return matrix

    def stats(self) -> dict[str, Any]:
        return {"embed_cache_read": self.read, "embed_cache_hits": self.hits, "embed_cache_misses": self.misses}


def install(model: Any, read: bool) -> EmbedCache:
    cache = EmbedCache(model, read)
    model.embed = cache.embed
    return cache
