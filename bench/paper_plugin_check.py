import json
import os

from bench import agy_stream
from bench.paper_arena import OUT, RUNS, STRIPPED, clean_env, cleanup, setup
from bench.realworld_arena import SHA, SLUG
from bench.repos import checkout

PROMPT = "Without calling any tool, list the names of every MCP server and MCP tool you can reach through call_mcp_tool, or say NONE."
TOOLS = ("omni_brief", "omni_impact", "omni_read_symbol", "omni_search", "omni_trace", "omni_get")


def main() -> None:
    for name in STRIPPED:
        os.environ.pop(name, None)
    root = RUNS / "plugin-check"
    try:
        with checkout(SLUG, SHA, root / "ws") as workspace:
            state = root / "state"
            state.mkdir(parents=True, exist_ok=True)
            mount, _, _, _ = setup("agy", "C3", "case1", workspace, state, "plugin-check")
            try:
                home = state / "agy-home"
                home.mkdir()
                out, err, code, timed_out, seconds = agy_stream.run_agy(workspace, PROMPT, "gemini-4-carbon-medium", 300,
                                                                        clean_env({"USERPROFILE": str(home), "HOME": str(home)}))
            finally:
                mount.cleanup()
        row = agy_stream.summary(out)
        listed = [t for t in TOOLS if t in row["final_message"]]
        result = {"plugin_loaded": len(listed) == len(TOOLS), "tools_listed": listed, "response": row["final_message"],
                  "exit_code": code, "timed_out": timed_out, "wall_seconds": seconds, "stderr_tail": err[-500:]}
        (OUT / "plugin_check.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
        print(json.dumps(result, indent=1))
    finally:
        cleanup(root)


if __name__ == "__main__":
    main()
