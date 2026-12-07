import os
import sys
from pathlib import Path

from omni.mcp import call_daemon, tool_text

# same daemon route and output formatting as the MCP proxy (omni.mcp.call_tool), so C6 sees exactly what C3 sees
COMMANDS = {"brief": ("omni_brief", "query"), "search": ("omni_search", "query"), "impact": ("omni_impact", "target"),
            "read-symbol": ("omni_read_symbol", "id")}


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in COMMANDS:
        print("usage: omni-cli brief|search <text> | impact|read-symbol <node id>", file=sys.stderr)
        return 2
    tool, field = COMMANDS[argv[0]]
    payload = {"tool": tool, "arguments": {field: " ".join(argv[1:]), "workspace_path": os.getcwd()},
               "session": os.environ.get("OMNI_CLI_SESSION", "cli")}
    body = call_daemon(Path(os.environ["OMNI_HOME"]), "/call", payload)
    print(tool_text(tool, body))
    return 1 if "error" in body else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
