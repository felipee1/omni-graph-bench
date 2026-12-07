import json

from bench.arch_arena import bash_commands, hand_lines, parse_plan, shards

PLAN = {"proto": {"file": "pb/demo.proto", "messages": ["OrderResult"], "next_field_numbers": {"OrderResult": 6}},
        "services": [{"service": "checkout", "file": "src/checkout/main.go", "lines": [1, 2], "action": "set"},
                     {"service": "accounting", "file": "src\\accounting\\Consumer.cs", "lines": [3, 4], "action": "log"},
                     {"service": "accounting", "file": "src/accounting/Log.cs", "lines": [5, 6], "action": "log"},
                     {"service": "schema", "file": "pb/demo.proto", "lines": [7, 8], "action": "field"}]}


def test_arch_plan_is_read_from_the_last_fenced_block_or_bare_json() -> None:
    assert parse_plan("Plan:\n```json\n{\"old\": 1}\n```\nfinal\n```json\n" + json.dumps(PLAN) + "\n```") == PLAN
    assert parse_plan("here it is " + json.dumps(PLAN)) == PLAN
    assert parse_plan("no plan") == {}


def test_arch_shards_group_files_by_service_folder_and_skip_the_schema() -> None:
    assert {k: len(v) for k, v in shards(PLAN).items()} == {"src/checkout/": 1, "src/accounting/": 2}


def test_arch_hand_written_lines_skip_generated_protobuf() -> None:
    patch = ("diff --git a/pb/demo.proto b/pb/demo.proto\n+++ b/pb/demo.proto\n+  string promo_code = 6;\n"
             "diff --git a/src/checkout/genproto/oteldemo/demo.pb.go b/src/checkout/genproto/oteldemo/demo.pb.go\n+++ b/x\n+gen\n+gen\n"
             "diff --git a/src/recommendation/demo_pb2.py b/src/recommendation/demo_pb2.py\n-old\n+new\n")
    assert hand_lines(patch) == 1


def test_arch_bash_commands_are_read_from_the_stream() -> None:
    event = {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "omni-cli brief x"}},
                                                          {"type": "tool_use", "name": "Read", "input": {"file_path": "a"}}]}}
    assert bash_commands(json.dumps(event) + "\n") == ["omni-cli brief x"]
