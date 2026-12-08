import argparse
import json
from pathlib import Path
from typing import Any

from bench.arena import CONDITIONS, OUT_DIR, SERVER_INSTRUCTIONS, SOURCES, instruction, sha256
from bench.stats import bootstrap_ci, holm, mcnemar, signed_rank

COLUMNS = [("issue", "instance_id"), ("gold fns", "gold_functions"), ("cond", "condition"), ("auth", "auth"), ("model", "model"),
           ("servers", "servers"),
           ("1st MCP", "first_turn_used_mcp"), ("mcp", "mcp_calls"), ("mcp err", "mcp_errors"), ("grep/glob", "grep_glob_calls"),
           ("read", "read_calls"), ("whole reads", "whole_file_reads"), ("bash", "bash_calls"), ("total tok", "total_tokens"),
           ("non-cached tok", "non_cached_tokens"), ("1st-turn prompt", "first_turn_prompt_tokens"), ("turns", "turns"),
           ("wall s", "wall_seconds"), ("File@1", "file_acc@1"), ("File@5", "file_acc@5"), ("Func@5", "func_acc@5"),
           ("parsed", "answer_parsed"), ("ws clean", "ws_clean")]
MEANS = ["total_tokens", "non_cached_tokens", "first_turn_prompt_tokens", "peak_prompt_tokens", "turns", "wall_seconds", "mcp_calls",
         "grep_glob_calls", "read_calls", "whole_file_reads", "file_acc@1", "file_acc@3", "file_acc@5", "module_acc@5", "func_acc@1",
         "func_acc@5", "file_hit@5", "func_hit@5"]


def latest(path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    good = {(r["instance_id"], r["condition"]): r for r in rows if not r.get("infrastructure_failure")}
    failed = [r for r in rows if r.get("infrastructure_failure") and (r["instance_id"], r["condition"]) not in good]
    return sorted(good.values(), key=lambda r: (r["instance_id"], r["condition"])), failed


def cell(row: dict[str, Any], key: str) -> str:
    if key == "auth":
        return "subscription" if row.get("subscription_auth") else f"NOT ({row.get('api_key_source')})"
    if key == "servers":
        return ", ".join(f"{s.get('name')}:{s.get('status')}" for s in row.get("mcp_servers") or []) or "-"
    if key == "ws_clean":
        return "yes" if not row.get("workspace_changes") else f"NO ({len(row['workspace_changes'])})"
    value = row.get(key)
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        return f"{value:g}"
    return "-" if value is None else str(value)


def table(rows: list[dict[str, Any]]) -> str:
    lines = ["| " + " | ".join(name for name, _ in COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    lines += ["| " + " | ".join(cell(r, key) for _, key in COLUMNS) + " |" for r in rows]
    return "\n".join(lines)


def present(rows: list[dict[str, Any]]) -> list[str]:
    return [*CONDITIONS, *sorted({r["condition"] for r in rows} - set(CONDITIONS))]


def means(rows: list[dict[str, Any]]) -> str:
    conditions = present(rows)
    lines = ["| metric | " + " | ".join(conditions) + " |", "|" + "---|" * (len(conditions) + 1)]
    for metric in MEANS:
        cells = []
        for condition in conditions:
            values = [float(r[metric]) for r in rows if r["condition"] == condition and r.get(metric) is not None]
            cells.append(f"{sum(values) / len(values):.3g} (n={len(values)})" if values else "-")
        lines.append(f"| {metric} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


PREREGISTERED = ["total_tokens", "turns", "file_acc@5", "func_acc@5"]
ADDENDUM = ["total_tokens", "non_cached_tokens"]
ADDENDUM_SECONDARY = ["file_acc@5", "func_acc@5", "turns", "first_turn_prompt_tokens"]
SECONDARY = ["non_cached_tokens", "first_turn_prompt_tokens", "wall_seconds", "file_acc@1", "func_acc@1"]


def paired(rows: list[dict[str, Any]], treatment: str, baseline: str, metric: str) -> dict[str, Any]:
    by = {(r["instance_id"], r["condition"]): float(r[metric]) for r in rows if r.get(metric) is not None}
    ids = sorted({i for i, c in by if c == treatment} & {i for i, c in by if c == baseline})
    xs, ys = [by[i, treatment] for i in ids], [by[i, baseline] for i in ids]
    diffs = [x - y for x, y in zip(xs, ys, strict=True)]
    binary = "acc@" in metric
    low, high = bootstrap_ci(diffs)
    return {"treatment": treatment, "baseline": baseline, "metric": metric, "n": len(ids),
            "a": sum(xs) / len(xs), "b": sum(ys) / len(ys), "diff": sum(diffs) / len(diffs), "low": low, "high": high,
            "test": "mcnemar_exact" if binary else "wilcoxon",
            "p": mcnemar(xs, ys) if binary else signed_rank(diffs)}


def tests(rows: list[dict[str, Any]]) -> str:
    primary = [paired(rows, t, "C0", m) for t in ("C1", "C2", "C3") for m in PREREGISTERED]
    for row, adjusted in zip(primary, holm([r["p"] for r in primary]), strict=True):
        row["holm"] = f"{adjusted:.4f}"
    secondary = [paired(rows, "C3", b, m) for b in ("C1", "C2") for m in PREREGISTERED]
    secondary += [paired(rows, t, "C0", m) for t in ("C1", "C2", "C3") for m in SECONDARY]
    return rendered(primary + secondary)


def addendum(rows: list[dict[str, Any]]) -> str:
    family = [paired(rows, "C6", b, m) for b in ("C3", "C0") for m in ADDENDUM]
    for row, adjusted in zip(family, holm([r["p"] for r in family]), strict=True):
        row["holm"] = f"{adjusted:.4f}"
    return rendered(family + [paired(rows, "C6", b, m) for b in ("C3", "C0") for m in ADDENDUM_SECONDARY])


def rendered(results: list[dict[str, Any]]) -> str:
    lines = ["| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |", "|" + "---|" * 10]
    for r in results:
        lines.append(f"| {r['treatment']} | {r['baseline']} | {r['metric']} | {r['n']} | {r['a']:.4g} | {r['b']:.4g} | "
                     f"{r['diff']:+.4g} [{r['low']:+.4g}, {r['high']:+.4g}] | {r['test']} | {r['p']:.4f} | "
                     f"{r.get('holm', 'secondary')} |")
    return "\n".join(lines)


def render(path: Path) -> str:
    rows, failed = latest(path)
    parts = [f"# Track 1 arena audit: `{path.name}`", "", f"{len(rows)} runs, {len(failed)} unresolved infrastructure failures.", "",
             "## Per-run audit", "", table(rows), "", "## Condition means", "", means(rows), "",
             "## Preregistered tests (PREREGISTRATION_ARENA.md section 6)", "", tests(rows) if rows else "-", "",
             *(["## Addendum: C6 (PREREGISTRATION_ARENA.md section 9)", "", addendum(rows), ""]
               if any(r["condition"] == "C6" for r in rows) else []),
             "## Tool sequences", ""]
    for r in rows:
        calls = " -> ".join(r["tool_sequence"])
        parts.append(f"- **{r['instance_id']} {r['condition']}** ({len(r['tool_sequence'])} calls): {calls}")
    if any(r.get("workspace_changes") for r in rows):
        parts += ["", "## Workspace changes", ""] + [f"- {r['instance_id']} {r['condition']}: {r['workspace_changes'][:10]}"
                                                    for r in rows if r.get("workspace_changes")]
    if failed:
        parts += ["", "## Infrastructure failures", ""]
        parts += [f"- {r['instance_id']} {r['condition']}: {r['error'][:400]}" for r in failed]
    models = sorted({str(r.get("model")) for r in rows})
    instructions = sorted({(r["condition"], str(r.get("instruction_sha256")), r.get("instruction_tokens")) for r in rows})
    commits = sorted({str(r.get("omni_graph_commit")) for r in rows})
    parts += ["", "## Provenance", "", f"- models: {models}", f"- omni_graph_commit: {commits}"]
    parts += [f"- {c} instruction sha256 {s} (~{t} tokens)" for c, s, t in instructions]
    tools = sorted({(r["condition"], ", ".join(r.get("tools_offered") or [])) for r in rows})
    parts += ["", "## Tools offered to the model (from the CLI init event)", ""] + [f"- {c}: {t}" for c, t in tools]
    if rows:
        parts += ["", f"Disallowed for every condition: `{rows[0].get('disallowed_tools')}`", f"Agent env: {rows[0].get('agent_env')}"]
    return "\n".join(parts) + "\n" + instruction_texts()


def instruction_texts() -> str:
    parts = ["", "## Instruction texts (CLAUDE.md written into the workspace, verbatim)", ""]
    for condition in (*CONDITIONS, "C6"):
        text = instruction(condition)
        parts += [f"### {condition}", "", f"Source: {SOURCES[condition]}", ""]
        parts += [f"sha256 `{sha256(text)}`", "", "````markdown", text.rstrip("\n"), "````", ""] if text else ["(no CLAUDE.md)", ""]
        if SERVER_INSTRUCTIONS[condition]:
            parts += ["The server also returns MCP `instructions` at initialize; Claude Code adds them to the system prompt:", "",
                      f"> {SERVER_INSTRUCTIONS[condition]}", ""]
    return "\n".join(parts) + "\n"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m bench.arena_report")
    parser.add_argument("--out", type=Path, default=OUT_DIR / "swe_lite_track1.jsonl")
    args = parser.parse_args(argv)
    text = render(args.out)
    (args.out.parent / f"{args.out.stem}_audit.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
