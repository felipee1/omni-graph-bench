from pathlib import Path

import pytest

from bench.drivers import tokens
from bench.drivers.codebase_memory import qualified_in_file, rows_of
from bench.drivers.graphify import offline_env, ranked


def test_codebase_memory_rows_and_qualified_names() -> None:
    payload = {"cols": ["qn", "label", "file"], "rows": [["p.pkg.mod.Cls.run", "Method", "pkg/mod.py"]]}
    assert rows_of(payload) == [{"qn": "p.pkg.mod.Cls.run", "label": "Method", "file": "pkg/mod.py"}]
    assert rows_of("results: 0") == []
    assert qualified_in_file("p.pkg.mod.Cls.run", "pkg/mod.py") == "Cls.run"
    assert qualified_in_file("p.pkg.helper", "pkg/__init__.py") == "helper"
    assert qualified_in_file("p.other.x", "pkg/mod.py") == ""


def test_tokens_split_identifiers() -> None:
    assert tokens("getHTTPResponse snake_case") == ["gethttpresponse", "get", "httpresponse", "snake_case", "snake", "case"]


def test_graphify_ranked_maps_node_lines_to_files_and_symbols(tmp_path: Path) -> None:
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "mod.py").write_text("class Cls:\n    def run(self):\n        return 1\n\n\ndef helper():\n    pass\n")
    (tmp_path / "ci.yml").write_text("on: push\n")
    text = ("Graph: x (9 nodes) | Traversal: BFS depth=3\n\n"
            "NODE .run() [src=pkg/mod.py loc=L2 community=1]\n"
            "NODE helper() [src=pkg\\mod.py loc=L6 community=1]\n"
            "NODE Cls [src=pkg/mod.py loc=L1 community=1]\n"
            "NODE builtins.len [src=<python-builtins> loc= community=2]\n"
            "NODE deleted() [src=pkg/gone.py loc=L3 community=2]\n"
            "NODE concept [src= loc= community=3]\n"
            "NODE push [src=ci.yml loc=L1 community=4]\n"
            "EDGE .run() --calls--> helper()\n")
    files, symbols = ranked(text, tmp_path)
    assert files == ["pkg/mod.py", "ci.yml"]
    assert symbols == ["pkg/mod.py:Cls.run", "pkg/mod.py:helper", "pkg/mod.py:Cls"]


def test_graphify_env_has_no_llm_credentials(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    monkeypatch.setenv("AWS_REGION", "x")
    env = offline_env(tmp_path)
    assert not {"ANTHROPIC_API_KEY", "OPENAI_API_KEY", "AWS_REGION"} & set(env)
    assert env["GRAPHIFY_BACKEND"] == "none"
