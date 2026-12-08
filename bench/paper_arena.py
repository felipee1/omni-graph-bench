import argparse
import json
import os
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path
from typing import Any

import psutil

from bench import agy_stream
from bench.arena import LIMITED, Audit, Mount, agent, append, sha256, tool_audit, usage_limited
from bench.claude_stream import events
from bench.claude_stream import summary as claude_summary
from bench.dataset import CACHE, RESULTS
from bench.realworld_arena import CASES, INSTRUCTIONS, PROMPTS, SHA, SLUG, TEMPLATE, Work, changes, prepare, read_rows
from bench.realworld_arena import DISALLOWED as REALWORLD_DISALLOWED
from bench.repos import checkout, git, remove
from bench.run import omni_commit

OUT = RESULTS / "paper_matrix"
PINNED = "382ae16f7af9c1ae89edbbc1cc11533cf986027f"  # omni-graph-v2 tag v1.4.1
RUNS = CACHE / "paper"
STRIPPED = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "GEMINI_API_KEY", "GOOGLE_API_KEY", "VERTEX_API_KEY", "CLAUDECODE",
            "CLAUDE_CODE_ENTRYPOINT")
SCRIPTS = Path(sys.executable).parent
OMNI = SCRIPTS / ("omni.exe" if os.name == "nt" else "omni")
# the realworld list minus Skill: Claude Code only offers .claude/skills/ through the Skill tool; same list in every condition
DISALLOWED = ",".join(t for t in REALWORLD_DISALLOWED.split(",") if t != "Skill")
C3_DIRECTIVE = (INSTRUCTIONS / "C3.md").read_bytes().decode("utf-8")
C6_CLAUDE_POINTER = ('Before grepping or reading files broadly, invoke the omnigraph skill (or run omni brief "<task>" --intent edit) '
                     "and follow its instructions.\n")
REPO_AGENT_FILES = ("CLAUDE.md", "AGENTS.md")
CLEAN = ("CLAUDE.md", "GEMINI.md", "AGENTS.md", ".claude/skills", ".agents/skills", ".agents/plugins", ".mcp.json", ".cursor/mcp.json")
SETUP_AGENT = {"claude": "claude", "agy": "antigravity"}
SKILL_PATH = {"claude": ".claude/skills/omnigraph/SKILL.md", "agy": ".agents/skills/omnigraph/SKILL.md"}
RULES_FILE = {"claude": "CLAUDE.md", "agy": "GEMINI.md"}
GLOBAL_AGY_SKILL = Path.home() / ".gemini" / "config" / "skills" / "omnigraph"


def clean_env(extra: dict[str, str]) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k not in STRIPPED and k != "OMNI_HOME"} | extra
    leaked = [k for k in STRIPPED if k in env]
    assert not leaked, f"credential variables leaked into the child env: {leaked}"
    return env


def omni(args: list[str], cwd: Path, env: dict[str, str], timeout: int = 300) -> str:
    done = subprocess.run([str(OMNI), *args], cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=timeout, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"omni {args[0]} exited {done.returncode}: {(done.stderr or done.stdout)[-600:]}")
    return done.stdout


def assert_clean(workspace: Path) -> None:
    found = [p for p in CLEAN if (workspace / p).exists()]
    assert not found, f"agent files present before condition setup: {found}"


def setup(harness: str, condition: str, case: str, workspace: Path, state: Path,
          run_id: str) -> tuple[Mount, str, dict[str, Any], dict[str, str]]:
    for name in REPO_AGENT_FILES:
        (workspace / name).unlink(missing_ok=True)
    # C3 and C6 share one indexing path (the realworld C3 mount, incl. the case 3 stale claim); C0 gets no index
    mount, base, extra = prepare(case, "C0" if condition == "C0" else "C3", workspace, state)
    os.environ.pop("OMNI_HOME", None)
    with (workspace / ".git" / "info" / "exclude").open("a", encoding="utf-8") as handle:
        handle.write("GEMINI.md\nAGENTS.md\n.claude/\n.agents/\n")
    assert_clean(workspace)
    env: dict[str, str] = {}
    if condition != "C0":
        # warm the daemon for C3 and C6 alike, so neither pays model loading inside the timed run
        home = mount.servers["omni"]["env"]["OMNI_HOME"]
        omni(["search", "shipping"], workspace, clean_env({"OMNI_HOME": home, "OMNI_SESSION": f"{run_id}-warm"}))
    if condition == "C6":
        env = {"OMNI_HOME": home, "OMNI_SESSION": run_id, "PATH": f"{SCRIPTS}{os.pathsep}{os.environ['PATH']}"}
        report = json.loads(omni(["setup", "--agent", SETUP_AGENT[harness], "--scope", "project", "--path", str(workspace)], workspace,
                                 clean_env(env)))
        extra["omni_setup"] = report
        assert (workspace / SKILL_PATH[harness]).is_file(), f"omni setup did not install {SKILL_PATH[harness]}"
        extra["skill_sha256"] = sha256((workspace / SKILL_PATH[harness]).read_bytes().decode("utf-8"))
        wrote = [p for p in (".mcp.json", ".cursor/mcp.json") if (workspace / p).exists()]
        assert not wrote, f"omni setup wrote MCP files: {wrote}"
        if harness == "claude":
            # addendum 2026-12-08: haiku ignored the passive skill (SMOKE.md); a 1-line pointer, as C3 has its always-loaded CLAUDE.md
            (workspace / "CLAUDE.md").write_bytes(C6_CLAUDE_POINTER.encode("utf-8"))
        extra["rules_file_sha256"] = sha256(C6_CLAUDE_POINTER) if harness == "claude" else None
    if condition == "C3":
        extra["rules_file_sha256"] = sha256(C3_DIRECTIVE)
        (workspace / RULES_FILE[harness]).write_bytes(C3_DIRECTIVE.encode("utf-8"))
        if harness == "agy":
            plugin = workspace / ".agents" / "plugins" / "omni-mcp"
            plugin.mkdir(parents=True)
            (plugin / "plugin.json").write_text(json.dumps({"name": "omni-mcp", "version": version("omni-graph"),
                                                            "description": "OmniGraph MCP server"}), encoding="utf-8")
            (plugin / "mcp_config.json").write_text(json.dumps({"mcpServers": mount.servers}), encoding="utf-8")
    return mount, base, extra, env


def bash_commands(stdout: str) -> list[tuple[int, str]]:
    found, turn, last = [], -1, None
    for e in events(stdout):
        message = e.get("message") or {}
        if e.get("type") != "assistant" or e.get("parent_tool_use_id") is not None:
            continue
        if message.get("id") != last:
            turn, last = turn + 1, message.get("id")
        for block in message.get("content") or []:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                found.append((turn, f"{block.get('name')}\t{json.dumps(block.get('input', {}))}"))
    return found


TOKEN_PARTS = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")


def result_totals(out: str, base: dict[str, Any]) -> dict[str, Any]:
    # a backgrounded Bash task makes Claude Code emit one result event per resumed turn; each covers only its own segment
    results = [e for e in events(out) if e.get("type") == "result"]
    parts = {k: sum(int((e.get("usage") or {}).get(k, 0) or 0) for e in results) for k in TOKEN_PARTS}
    return parts | {"total_tokens": sum(parts.values()),
                    "non_cached_tokens": parts["input_tokens"] + parts["output_tokens"] + parts["cache_creation_input_tokens"],
                    "turns": sum(int(e.get("num_turns") or 0) for e in results) or base["iterations"],
                    "result_events": len(results)}


def run_claude(workspace: Path, condition: str, mount: Mount, state: Path, env: dict[str, str], prompt: str, model: str, timeout: int,
               run_id: str) -> tuple[dict[str, Any], str, str] | None:
    config = workspace.parent.parent / f"{run_id}-mcp.json"
    config.write_text(json.dumps({"mcpServers": mount.servers if condition == "C3" else {}}), encoding="utf-8")
    clean_env(env)
    out, err, code, timed_out, seconds = agent(workspace, config, prompt, model, condition, DISALLOWED, timeout, env)
    base, audit = claude_summary(out), tool_audit(Audit().feed(out))
    if usage_limited(str(base["final_message"]), bool(base["is_error"]), err) or audit["api_key_source"] not in (None, "none"):
        print(f"  {run_id}: usage limit or apiKeySource={audit['api_key_source']}; nothing recorded", flush=True)
        return None
    calls = bash_commands(out)
    commands = [c.split("\t", 1)[1] for _, c in calls if c.startswith("Bash\t")]
    skill = [t for t, c in calls if (c.startswith("Skill\t") and "omnigraph" in c) or agy_stream.SKILL_FILE.search(c)]
    init = next((e for e in events(out) if e.get("type") == "system" and e.get("subtype") == "init"), {})
    raw = next((e.get("usage") for e in events(out) if e.get("type") == "result"), None)
    row = {k: base[k] for k in ("model_reported", "turn_context_tokens", "initial_context_tokens", "is_error")}
    return {**row, **result_totals(out, base), "usage_raw": raw, "api_turns": base["api_turns"], "wall_seconds": seconds,
            "timed_out": timed_out, "exit_code": code, "subscription_auth": audit["api_key_source"] == "none",
            "omni_cli_calls": sum(len(agy_stream.OMNI_CMD.findall(json.loads(c).get("command", ""))) for c in commands),
            "mcp_calls": audit["mcp_calls"], "mcp_errors": audit["mcp_errors"], "skill_triggered": bool(skill),
            "skill_first_turn": min(skill, default=None), "tool_sequence": audit["tool_sequence"],
            "skills_offered": init.get("skills"), "plugins_offered": init.get("plugins"), "mcp_servers": audit["mcp_servers"],
            "tools_offered": audit["tools_offered"], "claude_code_version": audit["claude_code_version"],
            "final_message": str(base["final_message"])[-4000:]}, out, err


def run_agy(workspace: Path, condition: str, mount: Mount, state: Path, env: dict[str, str], prompt: str, model: str, timeout: int,
            run_id: str) -> tuple[dict[str, Any], str, str] | None:
    assert not GLOBAL_AGY_SKILL.exists(), f"global skill {GLOBAL_AGY_SKILL} would leak into every agy run"
    # a fresh profile per run: agy then loads no global GEMINI.md, skills, plugins or mcp_config.json (subscription OAuth still works)
    home = state / "agy-home"
    home.mkdir(parents=True, exist_ok=True)
    out, err, code, timed_out, seconds = agy_stream.run_agy(workspace, prompt, model, timeout,
                                                            clean_env(env | {"USERPROFILE": str(home), "HOME": str(home)}))
    row = agy_stream.summary(out)
    if agy_stream.limited(row, err):
        print(f"  {run_id}: usage/quota limit; nothing recorded: {(row['final_message'] or err)[-300:]}", flush=True)
        return None
    skill = [i for i, c in enumerate(row["tool_calls"]) if c["step"] in row["skill_reads"]]
    first = next((i for i, c in enumerate(row["tool_calls"]) if c["tool"] == "run_command" and agy_stream.OMNI_CMD.search(
        str(c["parameters"].get("CommandLine", "")))), None)
    return {**row, "wall_seconds": seconds, "timed_out": timed_out, "exit_code": code, "subscription_auth": True,
            "auth": "OAuth subscription; no key variables in the child env", "skill_triggered": bool(skill) or first is not None,
            "skill_md_read": bool(skill), "first_omni_tool_index": first, "final_message": row["final_message"][-4000:]}, out, err


def cleanup(root: Path) -> None:
    # agents may run npm install: node_modules paths exceed MAX_PATH, so delete through the extended-length prefix
    try:
        remove(Path("\\\\?\\" + str(root.resolve())) if os.name == "nt" else root)
    except OSError as error:
        print(f"  cleanup of {root} failed: {error}", flush=True)


def run_one(args: argparse.Namespace, case: str, condition: str, repeat: int, run_id: str) -> dict[str, Any] | None:
    root = RUNS / sha256(run_id)[:10]
    started = time.strftime("%Y-%m-%dT%H:%M:%S")
    key = {"run_id": run_id, "harness": args.harness, "model_requested": args.model, "case": case, "condition": condition,
           "repeat": repeat}
    try:
        with checkout(SLUG, SHA, root / "ws") as workspace:
            state = root / "state"
            state.mkdir(parents=True, exist_ok=True)
            mount, base, extra, env = setup(args.harness, condition, case, workspace, state, run_id)
            prompt = TEMPLATE.format(task=PROMPTS[case])
            try:
                runner = run_claude if args.harness == "claude" else run_agy
                done = runner(workspace, condition, mount, state, env, prompt, args.model, args.timeout, run_id)
            finally:
                mount.cleanup()
            if done is None:
                LIMITED.set()
                return None
            return key | graded(case, workspace, base, run_id, *done) | {"setup_commit": base, **extra, "index": mount.meta,
                                                                       "prompt_sha256": sha256(prompt), "timestamp": started}
    except (RuntimeError, OSError, ValueError, KeyError, AssertionError, subprocess.SubprocessError, psutil.Error) as error:
        return key | {"infrastructure_failure": True, "error": f"{type(error).__name__}: {error}"[:2000], "timestamp": started}
    finally:
        cleanup(root)


def graded(case: str, workspace: Path, base: str, run_id: str, row: dict[str, Any], out: str, err: str) -> dict[str, Any]:
    (OUT / "streams").mkdir(parents=True, exist_ok=True)
    (OUT / "patches").mkdir(parents=True, exist_ok=True)
    (OUT / "streams" / f"{run_id}.jsonl").write_text(out, encoding="utf-8")
    added, diff_lines, patch = changes(workspace, base)
    (OUT / "patches" / f"{run_id}.diff").write_text(patch, encoding="utf-8")
    checks = CASES[case].grader(Work(workspace, added, lambda p: git("-C", str(workspace), "show", f"{base}:{p}")))
    return {"score": sum(checks), "strict_pass": all(checks), "checks": dict(zip(CASES[case].checks, checks, strict=True)),
            "files_changed": sorted(added), "diff_lines": diff_lines, **row, "stderr_tail": err[-1000:]}


def jobs(args: argparse.Namespace) -> list[tuple[str, str, int]]:
    cases = [c for c in args.cases.split(",") if c]
    conditions = [c for c in args.conditions.split(",") if c]
    order = []
    for case in cases:
        for repeat in range(1, args.repeats + 1):
            salt = f"{args.seed}:{args.harness}:{args.model}:{case}:{repeat}"
            order += [(case, c, repeat) for c in sorted(conditions, key=lambda c: sha256(f"{salt}:{c}"))]
    return order


def run(args: argparse.Namespace) -> None:
    cases, conditions = {c for c in args.cases.split(",") if c}, {c for c in args.conditions.split(",") if c}
    unknown = (cases - set(CASES)) | (conditions - {"C0", "C3", "C6"})
    assert not unknown, f"unknown cases or conditions: {sorted(unknown)}"
    for name in STRIPPED:
        os.environ.pop(name, None)
    done = {(r["harness"], r["model_requested"], r["case"], r["condition"], r["repeat"]) for r in read_rows(args.out)
            if not r.get("infrastructure_failure")}
    meta = {"omni_graph_version": version("omni-graph"), "omni_graph_commit": omni_commit(), "repo_sha": SHA, "seed": args.seed,
            "timeout_s": args.timeout, "disallowed_tools": DISALLOWED, "matrix": args.out.stem}
    assert meta["omni_graph_version"] == "1.4.1", f"bench venv has omni-graph {meta['omni_graph_version']}, not 1.4.1"
    assert meta["omni_graph_commit"] == PINNED, f"omni-graph source is at {meta['omni_graph_commit']}, not v1.4.1 {PINNED}"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    pending = [j for j in jobs(args) if (args.harness, args.model, *j) not in done]
    print(f"{len(pending)} runs pending -> {args.out}", flush=True)
    for case, condition, repeat in pending:
        run_id = f"{args.out.stem}-{args.harness}-{args.model}-{case}-{condition}-r{repeat}"
        row = run_one(args, case, condition, repeat, run_id)
        if row is None:
            break
        append(args.out, meta | row)
        shown = ("score", "total_tokens", "non_cached_tokens", "turns", "omni_cli_calls", "mcp_calls", "skill_triggered",
                 "wall_seconds", "error")
        print(f"  {run_id}: " + " ".join(f"{k}={row[k]}" for k in shown if k in row), flush=True)
    print("stopped: usage limit or non-subscription auth; rerun to resume" if LIMITED.is_set() else "done", flush=True)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m bench.paper_arena")
    parser.add_argument("--harness", choices=["claude", "agy"], required=True)
    parser.add_argument("--model", required=True, help="claude: sonnet or haiku; agy: gemini-4-hydrogen-medium")
    parser.add_argument("--conditions", default="C0,C3,C6")
    parser.add_argument("--cases", default="case1,case2,case3")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=1500, help="seconds per agent run; the process tree is killed after it")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=OUT / "runs.jsonl")
    run(parser.parse_args(argv))


if __name__ == "__main__":
    main()
