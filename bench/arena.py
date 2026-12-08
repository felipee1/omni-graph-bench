import argparse
import hashlib
import itertools
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from dataclasses import dataclass, field
from importlib.metadata import version
from pathlib import Path
from typing import Any

import psutil

from bench.claude_stream import Stream, events, summary
from bench.dataset import CACHE, RESULTS, Gold, Instance, load, normalize_path, official_gold
from bench.drivers.codebase_memory import binary as cbm_binary
from bench.drivers.codebase_memory import isolated_env
from bench.drivers.graphify import EXE, SCRIPTS, offline_env, run_peak
from bench.metrics import acc_at, hit_at, predicted
from bench.omni_cli import cli_env
from bench.repos import checkout, git, remove
from bench.run import omni_commit

CONDITIONS = ("C0", "C1", "C2", "C3")
QUOTA = {"django/django": 8, "sympy/sympy": 5, "scikit-learn/scikit-learn": 4, "matplotlib/matplotlib": 3}
OUT_DIR = RESULTS / "arena"
IDS = OUT_DIR / "track1_ids.txt"
WORK = CACHE / "arena"
INSTRUCTIONS = Path(__file__).resolve().parent / "arena_instructions"
SOURCES = {
    "C0": "none",
    "C1": "C3's workflow template with codebase-memory-mcp v0.12.1 tool names (search_graph query, get_code_snippet, trace_path, "
          "query_graph); the verbatim upstream reminder in arena_instructions/upstream/C1.md got 0 MCP calls in smoke2_v2",
    "C2": "C3's workflow template with graphifyy 0.9.126 MCP tool names (query_graph question, get_node, get_neighbors, shortest_path); "
          "the verbatim upstream antigravity-rules.md block in arena_instructions/upstream/C2.md got 0 MCP calls in smoke2_v2",
    "C3": "task specification (OmniGraph general workflow instruction)",
    "C6": "C3's instruction rewritten for the omni-cli Bash helper (brief, read-symbol, impact, search); no MCP server",
    "C4": "none; the OmniGraph brief is prepended to the prompt (exploratory pre-hook arm, not in the preregistered family)",
}
RUN_TIMEOUT, INDEX_TIMEOUT = 600, 1800
# identical for C0-C3: editing, web, subagents and every unrelated built-in; the model keeps Bash, Glob, Grep, Read + the condition's MCP tools
DISALLOWED = ",".join([
    "Edit", "MultiEdit", "Write", "NotebookEdit", "WebFetch", "WebSearch", "Agent", "Task", "TaskCreate", "TaskGet", "TaskList", "TaskUpdate",
    "TaskOutput", "TaskStop", "TodoWrite", "CronCreate", "CronDelete", "CronList", "DesignSync", "EnterWorktree", "ExitWorktree", "EnterPlanMode",
    "ExitPlanMode", "AskUserQuestion", "ListAgents", "ListMcpResourcesTool", "ReadMcpResourceTool", "ReadMcpResourceDirTool", "McpTaskCheck",
    "Monitor", "PowerShell", "PushNotification", "RemoteTrigger", "ReportFindings", "ScheduleWakeup", "SendMessage", "Skill", "ToolSearch"])
# MCP schemas load up front instead of behind ToolSearch, so the model can call them on turn 1 and their prompt cost is measured
AGENT_ENV = {"ENABLE_TOOL_SEARCH": "false"}
# C4: brief computed before launch and prepended; MCP schemas stay deferred, so ToolSearch must stay allowed to reach omni_search
PREHOOK = "C4"
PREHOOK_HEAD = "## Pre-fetched Codebase Context (OmniGraph)"
PREHOOK_HINT = "If you need more information not listed above, use the omni_search tool (or Grep/Read) to find it."


def agent_settings(condition: str) -> tuple[dict[str, str], str]:
    if condition == PREHOOK:
        return {"ENABLE_TOOL_SEARCH": "true"}, DISALLOWED.removesuffix(",ToolSearch")
    return AGENT_ENV, DISALLOWED


SERVER_INSTRUCTIONS = {"C4": "",
    "C1": "Graph first: search_graph for symbols, trace_path for relationships, get_code_snippet for source, query_graph for multi-hop, and "
          "get_architecture for overview. Use search_code/grep for literals or coverage gaps. The session project's index auto-refreshes; "
          "re-index others. Check cited-path coverage; paginate.",
    "C2": "", "C3": "", "C0": "", "C6": ""}
STRIPPED_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")
OWN_FILES = ("CLAUDE.md", "graphify-out/")
LIMIT_WORDS = ("hit your", "usage", "rate limit")
TEMPLATE = """Find the code that must change to resolve the GitHub issue below. The repository is checked out in the current working directory. Do not edit, create or delete any files: only investigate and report locations.

<issue>
{problem_statement}
</issue>

End your final response with one fenced JSON block naming the code that must change to resolve the issue, ranked from most likely to least likely: up to 5 files and up to 10 functions. Use repository-relative paths with forward slashes, and name each function as path:function or path:Class.method.

```json
{{"files": ["repo/relative/path.py"], "functions": ["repo/relative/path.py:Class.method_or_func"]}}
```
"""
FENCE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.S)
LOCK = threading.Lock()
LIMITED = threading.Event()


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def instruction(condition: str) -> str:
    path = INSTRUCTIONS / f"{condition}.md"
    return path.read_bytes().decode("utf-8") if path.exists() else ""


def names_target(item: Instance) -> bool:
    leaves = {f.split(":")[-1].split(".")[-1] for f in official_gold(item).functions}
    return any(re.search(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])", item.problem_statement) for name in leaves)


def select(seed: int) -> list[str]:
    if IDS.exists():
        return IDS.read_text(encoding="utf-8").split()
    excluded = set((RESULTS / "swe_lite" / "dev_split.txt").read_text(encoding="utf-8").split())
    rng = random.Random(seed)
    picks = []
    for repo, count in QUOTA.items():
        members = sorted((i for i in load("swe_lite") if i.repo == repo and i.instance_id not in excluded
                          and official_gold(i).functions and not names_target(i)), key=lambda i: i.instance_id)
        rng.shuffle(members)
        # multi-function issues first (stable sort keeps the shuffle inside each group); Lite has no multi-file issues
        members.sort(key=lambda i: len(official_gold(i).functions) < 2)
        picks.append([i.instance_id for i in members[:count]])
    # round-robin over repos, so --limit 2 is one django and one sympy issue
    order = [i for group in itertools.zip_longest(*picks) for i in group if i]
    IDS.parent.mkdir(parents=True, exist_ok=True)
    IDS.write_text("\n".join(order) + "\n", encoding="utf-8")
    return order


def answer(text: str) -> dict[str, Any] | None:
    for block in reversed(FENCE.findall(text)):
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and ("files" in data or "functions" in data):
            return data
    return None


def relative(text: str, workspace: str) -> str:
    text = text.strip().replace("\\", "/")
    root = workspace.replace("\\", "/").rstrip("/") + "/"
    return text[len(root):] if text.lower().startswith(root.lower()) else text


def clean_file(entry: str, workspace: str) -> str:
    return normalize_path(relative(entry, workspace))


def clean_function(entry: str, workspace: str) -> str:
    path, sep, name = relative(entry, workspace).replace("::", ":").rpartition(":")
    name = name.strip().removesuffix("()")
    return f"{normalize_path(path)}:{name}" if sep and path and name else ""


def score(data: dict[str, Any] | None, workspace: str, gold: Gold) -> dict[str, Any]:
    raw_files = [str(f) for f in (data or {}).get("files") or [] if isinstance(f, str)][:5]
    raw_functions = [str(f) for f in (data or {}).get("functions") or [] if isinstance(f, str)][:10]
    files = [f for f in (clean_file(f, workspace) for f in raw_files) if f]
    functions = [f for f in (clean_function(f, workspace) for f in raw_functions) if f]
    pred = predicted(files, functions)

    def level(pred_items: list[str], gold_items: list[str], name: str, ks: tuple[int, ...]) -> dict[str, float | None]:
        found: dict[str, float | None] = {}
        for k in ks:
            found[f"{name}_acc@{k}"] = float(acc_at(pred_items, gold_items, k)) if gold_items else None
        found[f"{name}_hit@5"] = float(hit_at(pred_items, gold_items, 5)) if gold_items else None
        return found

    return {"answer_parsed": data is not None, "pred_files": pred.files, "pred_functions": pred.functions,
            **level(pred.files, gold.files, "file", (1, 3, 5)), **level(pred.modules, gold.modules, "module", (5,)),
            **level(pred.functions, gold.functions, "func", (1, 5))}


class Audit(Stream):
    def __init__(self) -> None:
        super().__init__()
        self.init: dict[str, Any] = {}
        self.order: list[tuple[str, str, bool, dict[str, Any]]] = []
        self.errors: set[str] = set()

    def assistant(self, event: dict[str, Any]) -> None:
        super().assistant(event)
        main = event.get("parent_tool_use_id") is None
        for item in event.get("message", {}).get("content", []) or []:
            if isinstance(item, dict) and item.get("type") == "tool_use":
                raw = item.get("input")
                self.order.append((str(item.get("id")), str(item.get("name", "?")), main, raw if isinstance(raw, dict) else {}))

    def user(self, event: dict[str, Any]) -> None:
        super().user(event)
        for item in event.get("message", {}).get("content", []) or []:
            if isinstance(item, dict) and item.get("type") == "tool_result" and item.get("is_error"):
                self.errors.add(str(item.get("tool_use_id")))

    def feed(self, stdout: str) -> "Audit":
        self.init = next((e for e in events(stdout) if e.get("type") == "system" and e.get("subtype") == "init"), {})
        super().feed(stdout)
        return self


def label(name: str, main: bool, data: dict[str, Any]) -> str:
    text = name.removeprefix("mcp__")
    if name == "Read":
        text = f"Read(L{data.get('offset', 1)}+{data['limit']})" if data.get("limit") else "Read(whole)"
    return text if main else f"sub:{text}"


def tool_audit(audit: Audit) -> dict[str, Any]:
    names = [name for _, name, _, _ in audit.order]
    mcp = [key for key, name, _, _ in audit.order if name.startswith("mcp__")]
    main_turns = [audit.calls[key]["turn"] for key, _, main, _ in audit.order if main and key in audit.calls]
    first = min(main_turns, default=None)
    return {"mcp_calls": len(mcp), "mcp_errors": sum(1 for key in mcp if key in audit.errors),
            "tool_errors": len(audit.errors),
            "first_turn_used_mcp": first is not None and any(
                audit.calls[key]["turn"] == first and name.startswith("mcp__") for key, name, main, _ in audit.order if main and key in audit.calls),
            "grep_glob_calls": sum(1 for n in names if n in ("Grep", "Glob")),
            "read_calls": names.count("Read"),
            "whole_file_reads": sum(1 for _, name, _, data in audit.order if name == "Read" and not data.get("limit")),
            "bash_calls": names.count("Bash"), "subagent_calls": sum(1 for _, _, main, _ in audit.order if not main),
            "tool_sequence": [label(name, main, data) for _, name, main, data in audit.order],
            "mcp_servers": audit.init.get("mcp_servers", []), "tools_offered": audit.init.get("tools", []), "api_key_source": audit.init.get("apiKeySource"),
            "claude_code_version": audit.init.get("claude_code_version")}


def usage_limited(final_message: str, is_error: bool, stderr: str) -> bool:
    # is_error is also true when the stream has no result event at all (crash, cut-off)
    text = f"{final_message}\n{stderr[-4000:]}".lower()
    return is_error and "limit" in text and any(w in text for w in LIMIT_WORDS)


@dataclass
class Mount:
    servers: dict[str, Any] = field(default_factory=dict)
    meta: dict[str, Any] = field(default_factory=dict)
    cleanup: Callable[[], None] = lambda: None
    preamble: str = ""
    env: dict[str, str] = field(default_factory=dict)


def measured(command: list[str], env: dict[str, str], log: Path) -> tuple[float, float, str]:
    started = time.perf_counter()
    code, peak = run_peak(command, env, log)
    text = log.read_text(encoding="utf-8", errors="replace")
    if code != 0:
        raise RuntimeError(f"{Path(command[0]).name} exited {code}: {text[-800:]}")
    return round(time.perf_counter() - started, 1), round(peak, 1), text


def mount_cbm(workspace: Path, state: Path) -> Mount:
    exe = cbm_binary()
    env = isolated_env(state)
    args = json.dumps({"repo_path": str(workspace)})
    seconds, peak, log = measured([str(exe), "cli", "--quiet", "index_repository", args], env, state.parent / "C1-index.log")
    keys = ("HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME")
    return Mount({"codebase-memory-mcp": {"command": str(exe), "args": [], "env": {k: env[k] for k in keys}}},
                 {"index_seconds": seconds, "index_peak_mb": peak, "index_log_tail": log[-400:], "tool_version": "codebase-memory-mcp 0.12.1"})


def mount_graphify(workspace: Path, state: Path) -> Mount:
    env = offline_env(state)
    python = str(SCRIPTS / f"python{EXE}")
    seconds, peak, log = measured([python, "-m", "graphify", "extract", str(workspace), "--code-only", "--out", str(workspace)],
                                  env, state.parent / "C2-index.log")
    graph = workspace / "graphify-out" / "graph.json"
    if not graph.exists():
        raise RuntimeError(f"graphify wrote no graph.json: {log[-800:]}")
    overrides = {k: v for k, v in env.items() if os.environ.get(k) != v}
    return Mount({"graphify": {"command": python, "args": ["-m", "graphify.serve", str(graph)], "env": overrides}},
                 {"index_seconds": seconds, "index_peak_mb": peak, "graph_bytes": graph.stat().st_size, "tool_version": "graphifyy 0.9.126"})


def mount_omni(workspace: Path, state: Path, prehook: bool = False) -> Mount:
    brief_args = ["--brief", str(state / "problem.txt")] if prehook else []
    seconds, peak, log = measured([sys.executable, "-m", "bench.arena", "--index-omni", str(workspace), *brief_args], dict(os.environ),
                                  state.parent / f"{state.name}-index.log")
    info = json.loads(log.strip().splitlines()[-1])
    home = Path(info.pop("home"))
    preamble = info.pop("brief", "")
    env = dict(os.environ, OMNI_HOME=str(home))

    def cleanup() -> None:
        with suppress(subprocess.SubprocessError, OSError):
            subprocess.run([sys.executable, "-m", "omni.cli", "stop"], env=env, capture_output=True, timeout=90, check=False)
        shutil.rmtree(home, ignore_errors=True)

    return Mount({"omni": {"command": sys.executable, "args": ["-m", "omni.cli", "mcp"], "env": {"OMNI_HOME": str(home)}}},
                 {"index_seconds": seconds, "index_peak_mb": peak, **info, "tool_version": f"omni-graph {version('omni-graph')}"}, cleanup,
                 preamble)


def mount_omni_cli(workspace: Path, state: Path) -> Mount:
    # C6: the same OmniGraph index and daemon as C3, reached through the omni-cli Bash helper instead of an MCP server
    mount = mount_omni(workspace, state)
    env = cli_env(state, mount.servers["omni"]["env"]["OMNI_HOME"])
    warm = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "omni_cli.py"), "search", "main"], cwd=workspace,
                          env=dict(os.environ) | env, capture_output=True, text=True, timeout=300, check=False)
    if warm.returncode != 0:
        mount.cleanup()
        raise RuntimeError(f"omni-cli warm-up failed: {warm.stderr[-400:]}")
    return Mount({}, {**mount.meta, "interface": "omni-cli via Bash, no MCP server"}, mount.cleanup, env=env)


def index_omni(workspace: Path, brief_from: Path | None = None) -> None:
    from omni.tools import dispatch

    from bench.drivers.omnigraph import QUERY_MAX_CHARS, OmniGraphDriver

    driver = OmniGraphDriver()
    stats = driver.index(workspace, workspace.name, use_cache=True)
    extra: dict[str, Any] = {}
    if brief_from:
        start = time.perf_counter()
        found = dispatch(driver.service, "omni_brief", {"query": brief_from.read_text(encoding="utf-8")[:QUERY_MAX_CHARS],
                                                        "workspace_path": str(workspace), "intent": "debug"})
        if not isinstance(found.get("brief"), str):
            raise RuntimeError(f"omni_brief returned no brief: {str(found)[:500]}")
        extra = {"brief": found["brief"], "prehook_ms": round((time.perf_counter() - start) * 1000, 1),
                 "prehook_brief_tokens": found.get("tokens")}
    driver.service.close()
    print(json.dumps({"home": str(driver.home), "symbols": stats.units, **{k: v for k, v in stats.extra.items() if k != "report"},
                      **extra}))


MOUNTS: dict[str, Callable[[Path, Path], Mount]] = {"C1": mount_cbm, "C2": mount_graphify, "C3": mount_omni,
                                                    "C4": lambda w, s: mount_omni(w, s, prehook=True), "C6": mount_omni_cli}


def kill(pids: set[int]) -> None:
    for pid in pids:
        with suppress(psutil.Error):
            psutil.Process(pid).kill()


def agent(workspace: Path, config: Path, prompt: str, model: str, condition: str = "", disallowed_override: str = "",
          timeout: int = 0, extra_env: dict[str, str] | None = None) -> tuple[str, str, int | None, bool, float]:
    agent_env, disallowed = agent_settings(condition)
    disallowed = disallowed_override or disallowed
    env = {k: v for k, v in os.environ.items() if k not in STRIPPED_ENV} | agent_env | (extra_env or {})
    command = [shutil.which("claude") or "claude", "-p", "--output-format", "stream-json", "--verbose", "--dangerously-skip-permissions",
               "--strict-mcp-config", "--mcp-config", str(config), "--setting-sources", "project,local",
               "--disallowedTools", disallowed, *(["--model", model] if model else [])]
    started = time.perf_counter()
    proc = psutil.Popen(command, cwd=workspace, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                        text=True, encoding="utf-8", errors="replace")
    seen: set[int] = set()
    done = threading.Event()

    def watch() -> None:
        while not done.wait(1.0):
            with suppress(psutil.Error):
                seen.update(c.pid for c in proc.children(recursive=True))

    threading.Thread(target=watch, daemon=True).start()
    timed_out = False
    try:
        out, err = proc.communicate(prompt, timeout=timeout or RUN_TIMEOUT)
    except subprocess.TimeoutExpired:
        timed_out = True
        with suppress(psutil.Error):
            seen.update(c.pid for c in proc.children(recursive=True))
        kill(seen | {proc.pid})
        out, err = proc.communicate()
    finally:
        done.set()
        # MCP servers and daemons the CLI started: nothing may outlive the run
        kill(seen)
    return out or "", err or "", proc.returncode, timed_out, round(time.perf_counter() - started, 1)


def workspace_changes(workspace: Path) -> list[str]:
    lines = git("-C", str(workspace), "status", "--porcelain").splitlines()
    return [line for line in lines if not any(line[3:].startswith(own) for own in OWN_FILES)]


@dataclass
class Context:
    args: argparse.Namespace
    out: Path
    meta: dict[str, Any]


def append(path: Path, row: dict[str, Any]) -> None:
    with LOCK, path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row) + "\n")


def run_condition(item: Instance, condition: str, workspace: Path, mount: Mount, ctx: Context) -> dict[str, Any] | None:
    text = instruction(condition)
    if text:
        (workspace / "CLAUDE.md").write_bytes(text.encode("utf-8"))
    config = workspace.parent.parent / f"{condition}-mcp.json"
    config.write_text(json.dumps({"mcpServers": mount.servers}), encoding="utf-8")
    prompt = TEMPLATE.format(problem_statement=item.problem_statement)
    if mount.preamble:
        prompt = f"{PREHOOK_HEAD}\n\n{mount.preamble.strip()}\n\n{PREHOOK_HINT}\n\n{prompt}"
    agent_env, disallowed = agent_settings(condition)
    try:
        out, err, code, timed_out, seconds = agent(workspace, config, prompt, ctx.args.model, condition, extra_env=mount.env)
    finally:
        mount.cleanup()
    base = summary(out)
    audit = tool_audit(Audit().feed(out))
    final = str(base["final_message"])
    if usage_limited(final, bool(base["is_error"]), err):
        LIMITED.set()
        print(f"  {condition}: usage limit reached, nothing recorded: {(final or err)[:200]}", flush=True)
        return None
    if audit["api_key_source"] not in (None, "none"):
        LIMITED.set()
        print(f"  {condition}: apiKeySource={audit['api_key_source']}, not subscription auth; stopping", flush=True)
        return None
    return {**ctx.meta, "instance_id": item.instance_id, "repo": item.repo, "base_commit": item.base_commit, "condition": condition,
            "model": base["model_reported"], "subscription_auth": audit["api_key_source"] == "none",
            "instruction_sha256": sha256(text) if text else None, "instruction_tokens": math.ceil(len(text.encode("utf-8")) / 4),
            "instruction_tokens_method": "utf-8 bytes / 4 (estimate)", "instruction_source": SOURCES[condition],
            "prompt_sha256": sha256(prompt), "template_sha256": sha256(TEMPLATE), "disallowed_tools": disallowed, "agent_env": agent_env,
            "prehook_ms": mount.meta.get("prehook_ms"), "prehook_brief_tokens": mount.meta.get("prehook_brief_tokens"),
            "gold_functions": len(official_gold(item).functions),
            "total_tokens": base["total_tokens"], "non_cached_tokens": base["non_cached_tokens"],
            "cache_read_tokens": base["cache_read_input_tokens"], "cache_creation_tokens": base["cache_creation_input_tokens"],
            "input_tokens": base["input_tokens"], "output_tokens": base["output_tokens"],
            "peak_prompt_tokens": base["peak_context_tokens"], "first_turn_prompt_tokens": base["initial_context_tokens"],
            "turns": base["iterations"], "api_turns": base["api_turns"], "turn_context_tokens": base["turn_context_tokens"],
            "wall_seconds": seconds, "timed_out": timed_out, "exit_code": code, "is_error": base["is_error"],
            "cost_usd_equivalent": base["cost_usd"], "session_id": base["session_id"], **audit,
            **score(answer(final), str(workspace), official_gold(item)), "index": mount.meta,
            "workspace_changes": workspace_changes(workspace), "final_message": final[-6000:], "stderr_tail": err[-1000:],
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}


def attempt(item: Instance, condition: str, root: Path, ctx: Context) -> dict[str, Any] | None:
    try:
        with checkout(item.repo, item.base_commit, root / condition) as workspace:
            state = root / f"{condition}-state"
            state.mkdir(parents=True, exist_ok=True)
            (state / "problem.txt").write_text(item.problem_statement, encoding="utf-8")
            maker = MOUNTS.get(condition)
            return run_condition(item, condition, workspace, maker(workspace, state) if maker else Mount(), ctx)
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError, psutil.Error) as error:
        return {**ctx.meta, "instance_id": item.instance_id, "repo": item.repo, "condition": condition,
                "infrastructure_failure": True, "error": f"{type(error).__name__}: {error}"[:2000],
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}


def run_instance(item: Instance, conditions: list[str], ctx: Context) -> None:
    root = WORK / item.instance_id
    print(f"{item.instance_id}: {', '.join(conditions)}", flush=True)
    # per-issue shuffled condition order, so prompt-cache warmth does not favour one condition
    order = sorted(conditions, key=lambda c: sha256(f"{ctx.args.seed}:{item.instance_id}:{c}"))
    try:
        for condition in order:
            row = None if LIMITED.is_set() else attempt(item, condition, root, ctx)
            if row is None:
                return
            append(ctx.out, row)
            print(f"  {condition}: tokens={row.get('total_tokens')} turns={row.get('turns')} mcp={row.get('mcp_calls')} "
                  f"file@1={row.get('file_acc@1')} func@5={row.get('func_acc@5')} {row.get('error', '')}", flush=True)
    finally:
        remove(root)


def completed(out: Path) -> set[tuple[str, str]]:
    if not out.exists():
        return set()
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {(r["instance_id"], r["condition"]) for r in rows if not r.get("infrastructure_failure")}


def main(argv: list[str] | None = None) -> None:
    global INSTRUCTIONS
    parser = argparse.ArgumentParser(prog="python -m bench.arena")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--conditions", default=",".join(CONDITIONS))
    parser.add_argument("--model", default="sonnet", help="CLI model alias, billed to the subscription; empty: the CLI default")
    parser.add_argument("--out", type=Path, default=OUT_DIR / "swe_lite_track1.jsonl")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--instances", default="", help="comma-separated instance ids from the Track 1 list; default: all")
    parser.add_argument("--index-omni", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--brief", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--instructions", type=Path, default=INSTRUCTIONS, help="folder holding C1.md-C3.md")
    args = parser.parse_args(argv)
    INSTRUCTIONS = args.instructions
    if args.index_omni:
        index_omni(args.index_omni, args.brief)
        return
    ids = [i for i in select(args.seed) if not args.instances or i in args.instances.split(",")][: args.limit]
    by_id = {i.instance_id: i for i in load("swe_lite")}
    done = completed(args.out)
    conditions = [c for c in args.conditions.split(",") if c]
    work = [(by_id[i], [c for c in conditions if (i, c) not in done]) for i in ids]
    work = [(item, pending) for item, pending in work if pending]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    meta = {"omni_graph_commit": omni_commit(), "omni_graph_version": version("omni-graph"), "seed": args.seed,
            "instructions_dir": args.instructions.name}
    ctx = Context(args, args.out, meta)
    print(f"{sum(len(p) for _, p in work)} runs pending over {len(work)} issues -> {args.out}", flush=True)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for future in [pool.submit(run_instance, item, pending, ctx) for item, pending in work]:
            future.result()
    print("stopped: usage limit or non-subscription auth; rerun to resume" if LIMITED.is_set() else "done", flush=True)


if __name__ == "__main__":
    main()
