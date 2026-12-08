import argparse
import json
import os
import re
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
from typing import Any

from bench import arena
from bench.arena import LIMITED, Audit, agent, append, sha256, tool_audit, usage_limited
from bench.claude_stream import events, summary
from bench.realworld_arena import (
    CASES,
    DISALLOWED,
    PROMPTS,
    RUN_TIMEOUT,
    RUNS,
    SHA,
    SLUG,
    TEMPLATE,
    Work,
    changes,
    prepare,
    read_rows,
)
from bench.repos import checkout, git, remove

HERE = Path(__file__).resolve().parent
OUT = Path(__file__).resolve().parents[1] / "results" / "realworld" / "arch_exp"
COMMITTED = OUT.parent / "realworld.jsonl"
C3_DIRECTIVE, C6_SKILL = HERE / "realworld_instructions" / "C3.md", HERE / "arch_instructions" / "C6.md"
TASK = PROMPTS["case2"]
SCOUT_TOOLS = arena.DISALLOWED  # the builders' list plus Edit, MultiEdit and Write: the scout cannot edit through tools
GENERATED = re.compile(r"genproto/|\.pb\.(go|cc|h)$|_pb2(_grpc)?\.py$|protos/demo\.ts$")
SCOUT = """Investigate the change below in the repository checked out in the current working directory. Do not edit, create or delete any files: only find what must change. Another engineer will implement it from your plan.

<task>
{task}
</task>

End your final response with one fenced JSON block of at most 500 tokens in exactly this shape, with one services entry per source file outside the schema that must change:

```json
{{"proto": {{"file": "...", "messages": ["..."], "next_field_numbers": {{"Message": 0}}}}, "services": [{{"service": "...", "file": "...", "lines": [0, 0], "action": "..."}}]}}
```
"""
PLAN = "\nA read-only scout already mapped the change:\n\n```json\n{plan}\n```\n"
PROTO_BUILDER = """Edit only `{file}` in the repository checked out in the current working directory. Do not touch any other file, do not regenerate code and do not run `git commit`. Finish with a short summary.

Apply this part of the plan:

```json
{plan}
```
"""
SERVICE_BUILDER = """Implement one part of a change in the repository checked out in the current working directory. Edit only files under `{folder}`. Do not run `git commit`. Finish with a short summary.

A teammate already changed the schema:

```diff
{diff}
```

Your part of the plan:

```json
{plan}
```
"""


def parse_plan(text: str) -> dict[str, Any]:
    blocks = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    for candidate in [*reversed(blocks), text[text.find("{"):text.rfind("}") + 1]]:
        try:
            plan = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(plan, dict):
            return plan
    return {}


def shards(plan: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {}
    for entry in plan.get("services") or []:
        parts = PurePosixPath(str(entry.get("file", "")).replace("\\", "/")).parts
        if len(parts) >= 2 and parts[0] == "src":
            out.setdefault(f"src/{parts[1]}/", []).append(entry)
    return out


def bash_commands(stdout: str) -> list[str]:
    return [str(block["input"].get("command", "")) for e in events(stdout) if e.get("type") == "assistant"
            for block in (e.get("message") or {}).get("content") or [] if isinstance(block, dict)
            and block.get("type") == "tool_use" and block.get("name") == "Bash"]


def dirty(workspace: Path) -> set[str]:
    return {line[3:].strip().strip('"') for line in git("-C", str(workspace), "status", "--porcelain", "-uall").splitlines() if line.strip()}


@contextmanager
def environ(extra: dict[str, str]) -> Iterator[None]:
    saved = {k: os.environ.get(k) for k in extra}
    os.environ.update(extra)
    try:
        yield
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def stage(condition: str, name: str, workspace: Path, servers: dict[str, Any], prompt: str, tools: str,
          instructions: str = "", extra_env: dict[str, str] | None = None) -> dict[str, Any] | None:
    (workspace / "CLAUDE.md").unlink(missing_ok=True)
    if instructions:
        (workspace / "CLAUDE.md").write_bytes(instructions.encode("utf-8"))
    config = workspace.parent.parent / f"{condition}-{name}-mcp.json"
    config.write_text(json.dumps({"mcpServers": servers}), encoding="utf-8")
    before = dirty(workspace)
    with environ(extra_env or {}):
        out, err, code, timed_out, seconds = agent(workspace, config, prompt, "sonnet", "C3", tools, RUN_TIMEOUT)
    (OUT / "streams").mkdir(parents=True, exist_ok=True)
    (OUT / "streams" / f"{condition}-{name}.jsonl").write_text(out, encoding="utf-8")
    base, audit = summary(out), tool_audit(Audit().feed(out))
    if usage_limited(str(base["final_message"]), bool(base["is_error"]), err) or audit["api_key_source"] not in (None, "none"):
        LIMITED.set()
        return None
    bash = bash_commands(out)
    return {"stage": name, "first_turn_prompt_tokens": base["initial_context_tokens"], "total_tokens": base["total_tokens"],
            "non_cached_tokens": base["non_cached_tokens"], "turns": base["iterations"], "wall_seconds": seconds, "timed_out": timed_out,
            "exit_code": code, "is_error": base["is_error"], "mcp_calls": audit["mcp_calls"], "mcp_errors": audit["mcp_errors"],
            "omni_cli_calls": sum(1 for c in bash if "omni-cli" in c), "bash_calls": len(bash), "tool_sequence": audit["tool_sequence"],
            "subscription_auth": audit["api_key_source"] == "none", "model": base["model_reported"], "prompt_sha256": sha256(prompt),
            "instruction_sha256": sha256(instructions) if instructions else None, "files_touched": sorted(dirty(workspace) - before),
            "final_message": str(base["final_message"])[-3000:], "stderr_tail": err[-600:]}


def cli_env(state: Path, home: str) -> dict[str, str]:
    bin_dir = state / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    script = f'#!/bin/sh\nexec "{Path(sys.executable).as_posix()}" "{(HERE / "omni_cli.py").as_posix()}" "$@"\n'
    (bin_dir / "omni-cli").write_bytes(script.encode("utf-8"))
    return {"OMNI_HOME": home, "OMNI_CLI_SESSION": f"cli-{int(time.time())}", "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}


def run_c6(case: str, workspace: Path, state: Path) -> list[dict[str, Any]] | None:
    mount, _, _ = prepare(case, "C3", workspace, state)
    try:
        env = cli_env(state, mount.servers["omni"]["env"]["OMNI_HOME"])
        with environ(env):
            warm = subprocess.run([sys.executable, str(HERE / "omni_cli.py"), "search", "order"], cwd=workspace, capture_output=True, text=True,
                                  timeout=300)
        if warm.returncode != 0:
            raise RuntimeError(f"omni-cli warm-up failed: {warm.stderr[-400:]}")
        label = "C6" if case == "case2" else f"{case}-C6"
        row = stage(label, "agent", workspace, {}, TEMPLATE.format(task=PROMPTS[case]), DISALLOWED, C6_SKILL.read_bytes().decode("utf-8"), env)
    finally:
        mount.cleanup()
    return [row] if row else None


def scout(condition: str, workspace: Path, state: Path) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    mount, _, _ = prepare("case2", "C3", workspace, state)
    try:
        row = stage(condition, "scout", workspace, mount.servers, SCOUT.format(task=TASK), SCOUT_TOOLS, C3_DIRECTIVE.read_bytes().decode("utf-8"))
    finally:
        mount.cleanup()
    (workspace / "CLAUDE.md").unlink(missing_ok=True)
    plan = parse_plan(row["final_message"]) if row else {}
    if row:
        row["plan"] = plan
    return row, plan


def run_c5a(workspace: Path, state: Path) -> list[dict[str, Any]] | None:
    first, plan = scout("C5a", workspace, state)
    if first is None:
        return None
    second = stage("C5a", "builder", workspace, {}, TEMPLATE.format(task=TASK) + PLAN.format(plan=json.dumps(plan, indent=1)), DISALLOWED)
    return [first, second] if second else None


def run_c5b(workspace: Path, state: Path, base: str) -> list[dict[str, Any]] | None:
    first, plan = scout("C5b", workspace, state)
    if first is None:
        return None
    proto = plan.get("proto") or {}
    rows = [first]
    built = stage("C5b", "proto", workspace, {}, PROTO_BUILDER.format(file=proto.get("file", "pb/demo.proto"), plan=json.dumps(proto, indent=1)),
                  DISALLOWED)
    if built is None:
        return None
    rows.append(built)
    diff = git("-C", str(workspace), "diff", base, "--", str(proto.get("file", "pb/demo.proto")))
    for folder, entries in shards(plan).items():
        prompt = SERVICE_BUILDER.format(folder=folder, diff=diff.strip(), plan=json.dumps(entries, indent=1))
        built = stage("C5b", f"service-{folder.split('/')[1]}", workspace, {}, prompt, DISALLOWED)
        if built is None:
            return None
        rows.append(built)
    return rows


def run_one(case: str, condition: str) -> dict[str, Any] | None:
    root = RUNS / "arch" / f"{case}-{condition}"
    try:
        with checkout(SLUG, SHA, root / "ws") as workspace:
            state = root / "state"
            state.mkdir(parents=True, exist_ok=True)
            base = git("-C", str(workspace), "rev-parse", "HEAD").strip()
            started = time.perf_counter()
            rows = {"C6": lambda: run_c6(case, workspace, state), "C5a": lambda: run_c5a(workspace, state),
                    "C5b": lambda: run_c5b(workspace, state, base)}[condition]()
            if rows is None:
                return None
            (workspace / "CLAUDE.md").unlink(missing_ok=True)
            setup = git("-C", str(workspace), "log", "--format=%H", "-1", "--grep=Workspace setup").strip() or base
            return graded(case, condition, workspace, setup, rows, time.perf_counter() - started)
    finally:
        remove(root)


def graded(case: str, condition: str, workspace: Path, base: str, rows: list[dict[str, Any]], elapsed: float) -> dict[str, Any]:
    added, diff_lines, patch = changes(workspace, base)
    checks = CASES[case].grader(Work(workspace, added, lambda p: git("-C", str(workspace), "show", f"{base}:{p}")))
    (OUT / "patches").mkdir(parents=True, exist_ok=True)
    (OUT / "patches" / f"{case}-{condition}.diff").write_text(patch, encoding="utf-8")
    keys = ("total_tokens", "non_cached_tokens", "turns", "wall_seconds", "mcp_calls", "omni_cli_calls")
    return {"case": case, "condition": condition, "score": sum(checks), "strict_pass": all(checks),
            "checks": dict(zip(CASES[case].checks, checks, strict=True)),
            **{k: sum(r[k] for r in rows) for k in keys}, "first_turn_prompt_tokens": [r["first_turn_prompt_tokens"] for r in rows],
            "agents": len(rows), "elapsed_seconds": elapsed, "files_changed": sorted(added), "diff_lines": diff_lines,
            "regenerated_protobuf": any(GENERATED.search(p) for p in added), "handwritten_diff_lines": hand_lines(patch),
            "setup_commit": base, "stages": rows, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}


def hand_lines(patch: str) -> int:
    count, generated = 0, False
    for line in patch.splitlines():
        if line.startswith("diff --git"):
            generated = bool(GENERATED.search(line.split(" b/")[-1]))
        elif not generated and line[:1] in "+-" and not line.startswith(("+++", "---")):
            count += 1
    return count


def run(args: argparse.Namespace) -> None:
    done = {(r["case"], r["condition"]) for r in read_rows(args.out)}
    jobs = [("case2", "C6"), ("case2", "C5a"), ("case2", "C5b"), ("case1", "C6"), ("case3", "C6")]
    for case, condition in [j for j in jobs if j not in done and (not args.conditions or j[1] in args.conditions.split(","))
                            and (not args.cases or j[0] in args.cases.split(","))]:
        print(f"{case} {condition}: running", flush=True)
        row = run_one(case, condition)
        if row is None:
            print(f"{condition}: usage limit or non-subscription auth; nothing recorded", flush=True)
            break
        append(args.out, row)
        print(f"{case} {condition}: score={row['score']} tokens={row['total_tokens']:,} nc={row['non_cached_tokens']:,} turns={row['turns']} "
              f"agents={row['agents']} diff={row['diff_lines']} hand={row['handwritten_diff_lines']} regen={row['regenerated_protobuf']} "
              f"cli={row['omni_cli_calls']}", flush=True)
    print("done", flush=True)


def first_turn(condition: str) -> int | None:
    folder = Path.home() / ".claude" / "projects" / f"C--Users-felipe-omni-graph-bench--cache-realworld-case2-{condition}-opentelemetry-demo"
    for file in sorted(folder.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True):
        for line in file.read_text(encoding="utf-8").splitlines():
            event = json.loads(line)
            usage = (event.get("message") or {}).get("usage") if event.get("type") == "assistant" else None
            if usage:
                return sum(int(usage.get(k, 0) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    return None


def report(path: Path) -> str:
    committed = [r for r in read_rows(COMMITTED) if r["case"] == "case2"]
    rows = sorted(committed, key=lambda r: r["condition"]) + [r for r in read_rows(path) if r["case"] == "case2"]
    c0, c3 = (next(r["total_tokens"] for r in committed if r["condition"] == c) for c in ("C0", "C3"))
    out = ["| cond | 1st-turn prompt | score | strict | total tokens | non-cached | turns | wall s | diff lines | hand-written | regenerated | vs C0 | vs C3 |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        first = r.get("first_turn_prompt_tokens", first_turn(r["condition"]))
        patch = OUT.parent / "patches" / f"case2-{r['condition']}.diff"
        hand = r.get("handwritten_diff_lines", hand_lines(patch.read_text(encoding="utf-8")) if patch.exists() else "-")
        regen = r.get("regenerated_protobuf", any(GENERATED.search(p) for p in r["files_changed"]))
        out.append(f"| {r['condition']} | {first} | {r['score']}/5 | {r['strict_pass']} | {r['total_tokens']:,} | {r['non_cached_tokens']:,} | {r['turns']} "
                   f"| {r['wall_seconds']:.0f} | {r['diff_lines']} | {hand} | {regen} | {100 * (r['total_tokens'] / c0 - 1):+.0f}% "
                   f"| {100 * (r['total_tokens'] / c3 - 1):+.0f}% |")
    out += ["", "Per-agent breakdown:", "", "| cond | agent | 1st-turn | total | non-cached | turns | wall s | MCP | omni-cli | files touched | tools |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in read_rows(path):
        for s in r["stages"]:
            out.append(f"| {r['case']} {r['condition']} | {s['stage']} | {s['first_turn_prompt_tokens']:,} | {s['total_tokens']:,} | {s['non_cached_tokens']:,} | "
                       f"{s['turns']} | {s['wall_seconds']:.0f} | {s['mcp_calls']} | {s['omni_cli_calls']} | {len(s['files_touched'])} | "
                       f"{' > '.join(s['tool_sequence'])} |")
    return "\n".join([*three_cases(path), "", "## Case 2 architectures", "", *out]) + "\n"


def three_cases(path: Path) -> list[str]:
    rows = {(r["case"], r["condition"]): r for r in read_rows(COMMITTED)} | {(r["case"], r["condition"]): r for r in read_rows(path)}
    out = ["## Three real-world cases", "", "| case | cond | score | total tokens | non-cached | turns | omni-cli | vs C0 | vs C3 |",
           "|---|---|---|---|---|---|---|---|---|"]
    totals: dict[str, list[int]] = {}
    for case in ("case1", "case2", "case3"):
        c0, c3 = rows[(case, "C0")]["total_tokens"], rows[(case, "C3")]["total_tokens"]
        for condition in ("C0", "C1", "C2", "C3", "C6"):
            r = rows.get((case, condition))
            if r is None:
                continue
            sums = totals.setdefault(condition, [0, 0, 0])
            sums[0] += r["total_tokens"]
            sums[1] += r["non_cached_tokens"]
            sums[2] += r["score"]
            out.append(f"| {case} | {condition} | {r['score']}/5 | {r['total_tokens']:,} | {r['non_cached_tokens']:,} | {r['turns']} | "
                       f"{r.get('omni_cli_calls', '-')} | {100 * (r['total_tokens'] / c0 - 1):+.0f}% | {100 * (r['total_tokens'] / c3 - 1):+.0f}% |")
    out += ["", "| cond | score | total tokens, 3 cases | non-cached, 3 cases | vs C0 | vs C3 |", "|---|---|---|---|---|---|"]
    for condition, (total, uncached, score) in totals.items():
        out.append(f"| {condition} | {score} | {total:,} | {uncached:,} | {100 * (total / totals['C0'][0] - 1):+.0f}% | "
                   f"{100 * (total / totals['C3'][0] - 1):+.0f}% |")
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m bench.arch_arena")
    parser.add_argument("phase", choices=["run", "report"])
    parser.add_argument("--conditions", default="")
    parser.add_argument("--cases", default="")
    parser.add_argument("--out", type=Path, default=OUT / "arch.jsonl")
    args = parser.parse_args(argv)
    if args.phase == "run":
        run(args)
    text = report(args.out)
    (OUT / "report.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
