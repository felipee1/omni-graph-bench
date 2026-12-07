import json

from bench.arena import TEMPLATE, Audit, answer, clean_function, score, tool_audit, usage_limited
from bench.claude_stream import summary
from bench.dataset import Gold

WS = "C:\\work\\django"


def line(event: dict[str, object]) -> str:
    return json.dumps(event)


def stream() -> str:
    def assistant(msg_id: str, calls: list[tuple[str, str, dict[str, object]]], usage: dict[str, int]) -> str:
        content = [{"type": "tool_use", "id": i, "name": n, "input": data} for i, n, data in calls]
        return line({"type": "assistant", "parent_tool_use_id": None, "message": {"id": msg_id, "content": content, "usage": usage}})

    def result(tool_id: str, text: str, error: bool = False) -> str:
        return line({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": tool_id, "content": text,
                                                              "is_error": error}]}})

    final = 'Done.\n```json\n{"files": ["django/db/x.py"], "functions": ["django/db/x.py:A.f"]}\n```'
    return "\n".join([
        line({"type": "system", "subtype": "init", "model": "claude-test-1", "apiKeySource": "none", "session_id": "s",
              "mcp_servers": [{"name": "omni", "status": "connected"}]}),
        assistant("m1", [("t1", "mcp__omni__omni_brief", {"query": "q"})],
                  {"input_tokens": 100, "cache_read_input_tokens": 900, "output_tokens": 10}),
        result("t1", "brief", error=True),
        assistant("m2", [("t2", "Read", {"file_path": "a.py"}), ("t3", "Read", {"file_path": "b.py", "offset": 10, "limit": 20}),
                         ("t4", "Grep", {"pattern": "x"})],
                  {"input_tokens": 50, "cache_read_input_tokens": 1500, "output_tokens": 20}),
        result("t2", "x" * 40), result("t3", "y"), result("t4", "z"),
        "not json at all",
        line({"type": "result", "is_error": False, "result": final, "num_turns": 3, "duration_ms": 5,
              "usage": {"input_tokens": 150, "output_tokens": 30, "cache_creation_input_tokens": 5, "cache_read_input_tokens": 2400}}),
    ])


def test_stream_parsing_tokens_and_tool_audit() -> None:
    out = stream()
    base = summary(out)
    audit = tool_audit(Audit().feed(out))
    assert base["model_reported"] == "claude-test-1"
    assert base["total_tokens"] == 2585 and base["non_cached_tokens"] == 185
    assert base["initial_context_tokens"] == 1000 and base["peak_context_tokens"] == 1550
    assert audit["mcp_calls"] == 1 and audit["mcp_errors"] == 1 and audit["first_turn_used_mcp"]
    assert audit["read_calls"] == 2 and audit["whole_file_reads"] == 1 and audit["grep_glob_calls"] == 1
    assert audit["tool_sequence"] == ["omni__omni_brief", "Read(whole)", "Read(L10+20)", "Grep"]
    assert audit["api_key_source"] == "none" and audit["mcp_servers"][0]["status"] == "connected"
    assert answer(base["final_message"]) == {"files": ["django/db/x.py"], "functions": ["django/db/x.py:A.f"]}


def test_answer_takes_last_valid_json_block() -> None:
    text = ('first ```json\n{"files": ["a.py"]}\n``` then a broken one ```json\n{"files": [}\n```'
            ' and the final ```\n{"files": ["b.py"], "functions": []}\n```')
    assert answer(text) == {"files": ["b.py"], "functions": []}
    assert answer("no block here {\"files\": [\"a.py\"]}") is None
    assert answer('```json\n{"other": 1}\n```') is None


def test_normalization_and_scoring() -> None:
    assert clean_function("C:/work/django/django/db/x.py::A.f()", WS) == "django/db/x.py:A.f"
    assert clean_function("django.db.x.A.f", WS) == ""
    gold = Gold(files=["django/db/x.py"], modules=["django/db/x.py:A"], functions=["django/db/x.py:A.f"])
    data = {"files": ["C:\\work\\django\\django\\db\\x.py", "./b.py"], "functions": ["b.py:g", "django/db/x.py:A.f.__init__"]}
    scores = score(data, WS, gold)
    assert scores["pred_files"] == ["django/db/x.py", "b.py"]
    assert scores["file_acc@1"] == 1.0 and scores["module_acc@5"] == 1.0
    assert scores["pred_functions"] == ["b.py:g", "django/db/x.py:A.f"]
    assert scores["func_acc@1"] == 0.0 and scores["func_acc@5"] == 1.0
    missing = score(None, WS, gold)
    assert not missing["answer_parsed"] and missing["file_acc@5"] == 0.0


def test_usage_limit_detection() -> None:
    assert usage_limited("Claude AI usage limit reached|1765000000", True, "")
    assert usage_limited("", True, "Error: You've hit your limit · resets 5pm")
    assert not usage_limited("The rate limit bug is in usage.py", False, "")
    assert not usage_limited("", True, "MCP server failed to start")


def test_template_is_fixed() -> None:
    prompt = TEMPLATE.format(problem_statement="Bug {x}")
    assert "Bug {x}" in prompt and '{"files": ["repo/relative/path.py"]' in prompt


def test_names_target_matches_whole_function_names_only() -> None:
    from bench.arena import names_target
    from bench.dataset import Instance

    item = Instance("x", "r/r", "sha", "Calling QuerySet.filter_by breaks", "", ["a.py:QuerySet.filter", "a.py:helper"])
    assert not names_target(item)
    assert names_target(Instance("x", "r/r", "sha", "helper() crashes", "", ["a.py:QuerySet.filter", "a.py:helper"]))


def test_prehook_arm_defers_mcp_and_keeps_tool_search() -> None:
    from bench.arena import DISALLOWED, agent_settings

    env, disallowed = agent_settings("C4")
    assert env == {"ENABLE_TOOL_SEARCH": "true"} and "ToolSearch" not in disallowed.split(",")
    assert disallowed.split(",") == [t for t in DISALLOWED.split(",") if t != "ToolSearch"]
    assert agent_settings("C3") == ({"ENABLE_TOOL_SEARCH": "false"}, DISALLOWED)
