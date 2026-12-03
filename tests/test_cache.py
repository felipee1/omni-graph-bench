from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

from bench.embed_cache import EmbedCache


class FakeModel:
    def __init__(self) -> None:
        self.spec = SimpleNamespace(name="fake", onnx_sha256="abc")
        self.calls: list[tuple[int, bool, int]] = []

    def embed(self, texts: list[str], query: bool = False, batch: int = 8) -> Any:
        self.calls.append((len(texts), query, batch))
        return np.array([[len(t) + 0.123456789, -1.0 / (1 + len(t) + batch)] for t in texts], dtype=np.float32)


def test_cache_replays_exact_native_calls(tmp_path: Path) -> None:
    texts = ["alpha", "beta beta"]
    cold_model = FakeModel()
    cold = EmbedCache(cold_model, read=False, path=tmp_path / "c.db").embed(texts)
    assert cold_model.calls == [(2, False, 8)]
    warm_model = FakeModel()
    warm_cache = EmbedCache(warm_model, read=True, path=tmp_path / "c.db")
    assert np.array_equal(warm_cache.embed(texts), cold)
    assert warm_model.calls == []
    warm_cache.embed(texts, batch=1)
    warm_cache.embed(["alpha"])
    warm_cache.embed(["q"], query=True)
    assert warm_model.calls == [(2, False, 1), (1, False, 8), (1, True, 8)]
    assert warm_cache.stats()["embed_cache_hits"] == 2
