import argparse
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import binomtest, wilcoxon

from bench.dataset import Gold, is_test_path, load, official_gold, sample
from bench.metrics import level_scores, predicted

PRIMARY = (("file", "Acc@5"), ("module", "Acc@10"), ("function", "Acc@10"))
SECONDARY = (("file", "Acc@1"), ("file", "Acc@3"), ("function", "Acc@5"), ("function", "Recall@10"), ("function", "MRR"))
BOARD = (("file", "Acc@1"), ("file", "Acc@3"), ("file", "Acc@5"), ("module", "Acc@10"), ("function", "Acc@5"),
         ("function", "Acc@10"), ("function", "Recall@10"), ("function", "MRR"))
RESAMPLES, SEED = 10_000, 42
DROPPED = " (tests-dropped)"

Scores = dict[str, dict[str, float]]


def drop_tests(row: dict[str, Any]) -> dict[str, Any]:
    return {**row, "files": [f for f in row["files"] if not is_test_path(f)],
            "symbols": [s for s in row["symbols"] if not is_test_path(s.split(":")[0])]}


def scores(rows: Sequence[dict[str, Any]], golds: dict[str, Gold]) -> Scores:
    # intent-to-treat: an instance with no row scores as an empty prediction
    by_id = {r["instance_id"]: r for r in rows}
    out: Scores = {}
    for iid, gold in golds.items():
        row = by_id.get(iid, {"files": [], "symbols": []})
        pred = predicted(row["files"], row["symbols"])
        out[iid] = {f"{level} {name}": value for level in ("file", "module", "function") if getattr(gold, level + "s")
                    for name, value in level_scores(level, getattr(pred, level + "s"), getattr(gold, level + "s")).items()}
    return out


def bootstrap_ci(diffs: Sequence[float]) -> tuple[float, float]:
    values = np.asarray(diffs, dtype=float)
    if not len(values):
        return (float("nan"), float("nan"))
    # the same seed and instance count give the same resampled instances for every comparison (joint resampling)
    picks = np.random.default_rng(SEED).integers(0, len(values), size=(RESAMPLES, len(values)))
    means = values[picks].mean(axis=1)
    return (float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5)))


def mcnemar(a: Sequence[float], b: Sequence[float]) -> float:
    only_a = sum(1 for x, y in zip(a, b, strict=True) if x > y)
    only_b = sum(1 for x, y in zip(a, b, strict=True) if y > x)
    return float(binomtest(only_a, only_a + only_b, 0.5).pvalue) if only_a + only_b else 1.0


def signed_rank(diffs: Sequence[float]) -> float:
    # zero differences are dropped first (zero_method="wilcox"), so scipy picks exact or normal on the nonzero diffs alone
    nonzero = [d for d in diffs if d]
    return float(wilcoxon(nonzero, zero_method="wilcox").pvalue) if nonzero else 1.0


def holm(pvalues: Sequence[float]) -> list[float]:
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted, running = [0.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def compare(a: Scores, b: Scores, metric: str) -> dict[str, Any]:
    shared = [iid for iid in a if metric in a[iid] and metric in b.get(iid, {})]
    xs, ys = [a[i][metric] for i in shared], [b[i][metric] for i in shared]
    diffs = [x - y for x, y in zip(xs, ys, strict=True)]
    binary = metric.split()[1].startswith(("Acc@", "Hit@"))
    low, high = bootstrap_ci(diffs)
    return {"n": len(shared), "a": float(np.mean(xs)) if xs else float("nan"), "b": float(np.mean(ys)) if ys else float("nan"),
            "diff": float(np.mean(diffs)) if diffs else float("nan"), "ci_low": low, "ci_high": high,
            "test": "mcnemar_exact" if binary else "wilcoxon", "p": mcnemar(xs, ys) if binary else signed_rank(diffs)}


def comparisons(board: dict[str, Scores], treatments: list[str], baselines: list[str]) -> list[dict[str, Any]]:
    found = [{"treatment": t, "baseline": b, "metric": f"{level} {name}", "primary": (level, name) in PRIMARY,
              "posthoc": b.endswith(DROPPED), **compare(board[t], board[b], f"{level} {name}")}
             for t in treatments for b in baselines for level, name in PRIMARY + SECONDARY]
    family = [r for r in found if r["primary"] and not r["posthoc"]]
    for row, adjusted in zip(family, holm([r["p"] for r in family]), strict=True):
        row["p_holm"] = adjusted
    return found


def scoreboard(board: dict[str, Scores]) -> str:
    head = "| driver | n | " + " | ".join(f"{level[:4]} {name}" for level, name in BOARD) + " |"
    lines = [head, "|" + "---|" * (len(BOARD) + 2)]
    for label, per in board.items():
        cells = []
        for level, name in BOARD:
            values = [s[f"{level} {name}"] for s in per.values() if f"{level} {name}" in s]
            cells.append(f"{np.mean(values):.3f}" if values else "-")
        lines.append(f"| {label} | {len(per)} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def table(rows: list[dict[str, Any]]) -> str:
    lines = ["| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |", "|" + "---|" * 10]
    for r in rows:
        holm_p = f"{r['p_holm']:.4f}" if "p_holm" in r else ("post-hoc" if r["posthoc"] else "secondary")
        lines.append(f"| {r['treatment']} | {r['baseline']} | {r['metric']} | {r['n']} | {r['a']:.3f} | {r['b']:.3f} | "
                     f"{r['diff']:+.3f} [{r['ci_low']:+.3f}, {r['ci_high']:+.3f}] | {r['test']} | {r['p']:.4f} | {holm_p} |")
    return "\n".join(lines)


def analyse(rows_by_label: dict[str, list[dict[str, Any]]], golds: dict[str, Gold]) -> tuple[str, list[dict[str, Any]]]:
    board = {label: scores(rows, golds) for label, rows in rows_by_label.items()}
    treatments = [label for label in board if label.startswith("omnigraph")]
    baselines = [label for label in board if label not in treatments]
    for label in baselines:
        board[label + DROPPED] = scores([drop_tests(r) for r in rows_by_label[label]], golds)
    found = comparisons(board, treatments, baselines + [b + DROPPED for b in baselines])
    text = ("## Scoreboard\n\n" + scoreboard(board) + "\n\n## Primary family (Holm across these rows)\n\n"
            + table([r for r in found if "p_holm" in r]) + "\n\n## Secondary and post-hoc tests-dropped reference\n\n"
            + table([r for r in found if "p_holm" not in r]) + "\n")
    return text, found


def read_rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m bench.stats")
    parser.add_argument("--dataset", choices=["swe_lite", "loc_bench"], required=True)
    parser.add_argument("--rows", nargs="+", required=True, help="label=path/to/driver.jsonl; omnigraph* labels are treatments")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--exclude", type=Path)
    parser.add_argument("--max-chars", type=int, help="only problem statements up to this length (PREREGISTRATION 5)")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    excluded = set(args.exclude.read_text(encoding="utf-8").split()) if args.exclude else set()
    instances = sample([i for i in load(args.dataset) if i.instance_id not in excluded], args.limit, args.seed)
    instances = [i for i in instances if args.max_chars is None or len(i.problem_statement) <= args.max_chars]
    golds = {i.instance_id: official_gold(i) for i in instances}
    pairs = [spec.split("=", 1) for spec in args.rows]
    text, found = analyse({label: read_rows(Path(path)) for label, path in pairs}, golds)
    print(text)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        args.out.with_suffix(".json").write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
