from bench.drivers import tokens
from bench.drivers.codebase_memory import qualified_in_file, rows_of


def test_codebase_memory_rows_and_qualified_names() -> None:
    payload = {"cols": ["qn", "label", "file"], "rows": [["p.pkg.mod.Cls.run", "Method", "pkg/mod.py"]]}
    assert rows_of(payload) == [{"qn": "p.pkg.mod.Cls.run", "label": "Method", "file": "pkg/mod.py"}]
    assert rows_of("results: 0") == []
    assert qualified_in_file("p.pkg.mod.Cls.run", "pkg/mod.py") == "Cls.run"
    assert qualified_in_file("p.pkg.helper", "pkg/__init__.py") == "helper"
    assert qualified_in_file("p.other.x", "pkg/mod.py") == ""


def test_tokens_split_identifiers() -> None:
    assert tokens("getHTTPResponse snake_case") == ["gethttpresponse", "get", "httpresponse", "snake_case", "snake", "case"]
