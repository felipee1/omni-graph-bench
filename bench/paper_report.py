import argparse
import random
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

from bench.paper_arena import OUT
from bench.realworld_arena import read_rows

COMPARISONS = (("C6", "C0"), ("C6", "C3"))
METRICS = ("total_tokens", "non_cached_tokens", "score")
RESAMPLES, SEED = 10_000, 42


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else float("nan")


def paired_ci(diffs: list[float]) -> tuple[float, float, float]:
    rng = random.Random(SEED)
    means = sorted(mean([rng.choice(diffs) for _ in diffs]) for _ in range(RESAMPLES))
    return mean(diffs), means[int(0.025 * RESAMPLES)], means[int(0.975 * RESAMPLES) - 1]


def condition_rows(rows: list[dict[str, Any]]) -> list[str]:
    out = ["| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls "
           "| MCP calls | skill triggered | wall s |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    by: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by[r["condition"]].append(r)
    for condition in sorted(by):
        group = by[condition]

        def avg(key: str, group: list[dict[str, Any]] = group) -> float:
            return mean([float(r[key]) for r in group])

        tokens = [float(r["total_tokens"]) for r in group]
        sd = statistics.stdev(tokens) if len(tokens) > 1 else 0.0
        cells = [condition, str(len(group)), f"{sum(r['strict_pass'] for r in group)}/{len(group)}", f"{avg('score'):.2f}",
                 f"{mean(tokens):,.0f} ± {sd:,.0f}", f"{statistics.median(tokens):,.0f}", f"{avg('non_cached_tokens'):,.0f}",
                 f"{avg('turns'):.1f}", f"{avg('omni_cli_calls'):.1f}", f"{avg('mcp_calls'):.1f}",
                 f"{sum(bool(r.get('skill_triggered')) for r in group)}/{len(group)}", f"{avg('wall_seconds'):.0f}"]
        out.append("| " + " | ".join(cells) + " |")
    return out


def paired_rows(rows: list[dict[str, Any]]) -> list[str]:
    cells = {(r["condition"], r["case"], r["repeat"]): r for r in rows}
    out = ["| comparison | metric | pairs | mean difference | 95% bootstrap CI |", "|---|---|---|---|---|"]
    for a, b in COMPARISONS:
        keys = sorted({(c, k) for (cond, c, k) in cells if cond == a} & {(c, k) for (cond, c, k) in cells if cond == b})
        if not keys:
            continue
        for metric in METRICS:
            diffs = [float(cells[(a, *k)][metric]) - float(cells[(b, *k)][metric]) for k in keys]
            mid, low, high = paired_ci(diffs)
            out.append(f"| {a} - {b} | {metric} | {len(keys)} | {mid:+,.2f} | [{low:+,.2f}, {high:+,.2f}] |")
    return out


def case_rows(rows: list[dict[str, Any]]) -> list[str]:
    out = ["| case | cond | n | strict 5/5 | total tokens mean | median | non-cached mean | turns |",
           "|---|---|---|---|---|---|---|---|"]
    by: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by[(r["case"], r["condition"])].append(r)
    for (case, condition), group in sorted(by.items()):
        tokens = [float(r["total_tokens"]) for r in group]
        cells = [case, condition, str(len(group)), f"{sum(r['strict_pass'] for r in group)}/{len(group)}", f"{mean(tokens):,.0f}",
                 f"{statistics.median(tokens):,.0f}", f"{mean([float(r['non_cached_tokens']) for r in group]):,.0f}",
                 f"{mean([float(r['turns']) for r in group]):.1f}"]
        out.append("| " + " | ".join(cells) + " |")
    return out


def report(path: Path) -> str:
    rows = read_rows(path)
    failures = [r for r in rows if r.get("infrastructure_failure")]
    ok = [r for r in rows if not r.get("infrastructure_failure")]
    arms: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in ok:
        arms[(r["harness"], r["model_requested"])].append(r)
    out = [f"# Paper matrix report: `{path.as_posix()}`", "",
           f"{len(ok)} graded runs, {len(failures)} infrastructure failures (not graded, retried on resume). "
           f"Bootstrap pairs are (case, repeat); {RESAMPLES:,} resamples, seed {SEED}. "
           "Total tokens = input + cache reads + output (+ cache writes for Claude); "
           "non-cached = input + output (+ cache writes for Claude)."]
    for (harness, model), group in sorted(arms.items()):
        reported = sorted({str(r.get("model_reported")) for r in group})
        versions = sorted({str(r.get("omni_graph_version")) for r in group})
        out += ["", f"## {harness} / {model} (reported model: {', '.join(reported)}; omni-graph {', '.join(versions)})", "",
                *condition_rows(group), "", *paired_rows(group), "", "Per case:", "", *case_rows(group)]
    corrected = [r["run_id"] for r in ok if r.get("superseded")]
    if corrected:
        out += ["", "## Corrected rows", "", *[f"- {r}: token fields re-derived from its stream (Addendum 3); original values kept "
                                             "under `superseded` in the row." for r in corrected]]
    if failures:
        out += ["", "## Infrastructure failures", "", *[f"- {r['run_id']}: {r['error'][:300]}" for r in failures]]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m bench.paper_report")
    parser.add_argument("--out", type=Path, default=OUT / "runs.jsonl")
    parser.add_argument("--md", type=Path, help="default: <out stem>_report.md")
    args = parser.parse_args(argv)
    text = report(args.out)
    (args.md or args.out.with_name(f"{args.out.stem}_report.md")).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
