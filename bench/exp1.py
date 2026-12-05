import json
import random
import re
from collections import defaultdict
from html import escape
from pathlib import Path
from typing import Any

import numpy as np

from bench.dataset import ROOT, Gold, Instance, load, official_gold
from bench.run import efficiency
from bench.stats import DROPPED, read_rows, scores

OUT = ROOT / "results" / "swe_lite"
REPORT = ROOT / "reports"
DRIVERS = ("omnigraph_search", "omnigraph_brief", "bm25", "dense", "codebase_memory", "graphify")
HEAD = (("file", "Acc@1"), ("file", "Acc@3"), ("file", "Acc@5"), ("module", "Acc@5"), ("module", "Acc@10"),
        ("function", "Acc@5"), ("function", "Acc@10"), ("function", "MRR"))
BLUE, GRAY = "#257de0", "#9c9c9c"
SVG_STYLE = ("<style>text{font:12px system-ui,sans-serif;fill:#191919}.muted{fill:#666666}.grid{stroke:#e5e5e5}"
             ".bg{fill:#ffffff}@media (prefers-color-scheme: dark){text{fill:#efefef}.muted{fill:#9c9c9c}"
             ".grid{stroke:#3a3a3a}.bg{fill:#191919}}</style>")

# published on all 274 LocAgent-filtered Lite instances (our blind set is 224 of them); arXiv 2503.09089 Tables 4 and 5
LOCAGENT = [("LocAgent, Claude-3.5", "77.74 | 91.97 | 94.16 | 86.50 | 87.59 | 73.36 | 77.37", "$0.66"),
            ("LocAgent, Qwen2.5-32B (fine-tuned)", "75.91 | 90.51 | 92.70 | 85.77 | 87.23 | 71.90 | 77.01", "$0.09"),
            ("LocAgent, Qwen2.5-7B (fine-tuned)", "70.80 | 84.67 | 88.32 | 81.02 | 82.85 | 64.23 | 71.53", "$0.05"),
            ("CodeRankEmbed (retrieval, as reported by LocAgent)", "52.55 | 77.74 | 84.67 | 71.90 | 78.83 | 51.82 | 58.76", "$0"),
            ("BM25 (as reported by LocAgent)", "38.69 | 51.82 | 61.68 | 45.26 | 52.92 | 31.75 | 36.86", "$0")]
# arXiv 2410.14684 Tables 2 and 3: edit-location coverage of generated patches on SWE-bench Lite (300), not Acc@k
REPOGRAPH = [("Agentless + RepoGraph, GPT-4o", "74.3", "54.0", "$0.39"), ("Agentless, GPT-4o", "68.7", "51.0", "$0.34"),
             ("SWE-agent + RepoGraph, GPT-4o", "67.3", "49.3", "$2.69")]


def mean(per: dict[str, dict[str, float]], metric: str, ids: set[str] | None = None) -> float:
    values = [s[metric] for iid, s in per.items() if metric in s and (ids is None or iid in ids)]
    return float(np.mean(values)) if values else float("nan")


def headline(board: dict[str, dict[str, dict[str, float]]], rows: dict[str, list[dict[str, Any]]]) -> str:
    lines = ["| Driver | " + " | ".join(f"{lv.title()} {m}" for lv, m in HEAD)
             + " | Index s (median) | Peak RAM MB (median) | Query ms p50 / p95 | LLM cost |", "|---" * (len(HEAD) + 5) + "|"]
    for d in DRIVERS:
        e = efficiency(rows[d])
        ram = f"{e['peak_ram_mb_median']:.0f}" if d != "codebase_memory" else "60 (wrapper only) †"
        lines.append(f"| **{d}** | " + " | ".join(f"{100 * mean(board[d], f'{lv} {m}'):.1f}" for lv, m in HEAD)
                     + f" | {e['index_s_median']:.1f} | {ram} | {e['query_ms_p50']:.0f} / {e['query_ms_p95']:.0f} | $0 |")
    return "\n".join(lines)


def references() -> str:
    lines = ["| Published system (N = 274, includes our dev split) | File Acc@1 | File Acc@3 | File Acc@5 | Module Acc@5 "
             "| Module Acc@10 | Function Acc@5 | Function Acc@10 | Cost per instance |", "|---" * 9 + "|"]
    lines += [f"| {name} | {cells} | {cost} |" for name, cells, cost in LOCAGENT]
    lines += ["", "| RepoGraph (different metric: patch edits a superset of gold locations; N = 300) | File % | Function % | Avg cost |",
              "|---|---|---|---|"]
    lines += [f"| {name} | {f} | {fn} | {cost} |" for name, f, fn, cost in REPOGRAPH]
    return "\n".join(lines)


def holm_table(found: list[dict[str, Any]], posthoc: bool) -> str:
    lines = ["| OmniGraph mode | Baseline | Endpoint | OmniGraph | Baseline | Diff [95% CI] | Exact McNemar p | "
             + ("Holm p | Significant |" if not posthoc else "Note |"), "|---" * 9 + "|"]
    for r in found:
        tail = (f"{r['p_holm']:.4f} | {'yes' if r['p_holm'] < 0.05 else '**no**'} |" if not posthoc else "post-hoc, no Holm |")
        lines.append(f"| {r['treatment']} | {r['baseline']} | {r['metric']} | {r['a']:.3f} | {r['b']:.3f} | "
                     f"{r['diff']:+.3f} [{r['ci_low']:+.3f}, {r['ci_high']:+.3f}] | {r['p']:.4f} | {tail}")
    return "\n".join(lines)


def slice_table(board: dict[str, dict[str, dict[str, float]]], groups: dict[str, set[str]]) -> str:
    lines = ["| Slice | n | " + " | ".join(DRIVERS) + " |", "|---" * (len(DRIVERS) + 2) + "|"]
    for name, ids in groups.items():
        cells = [f"{mean(board[d], 'file Acc@5', ids):.2f} / {mean(board[d], 'function Acc@10', ids):.2f}" for d in DRIVERS]
        lines.append(f"| {name} | {len(ids)} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def anchored(item: Instance, gold: Gold) -> bool:
    text = item.problem_statement
    for path in gold.files:
        parts = path.removesuffix(".py").split("/")
        if Path(path).name in text or "/".join(parts[-2:]) in text or ".".join(parts[-2:]) in text:
            return True
    names = {f.split(":")[-1].split(".")[-1] for f in gold.functions} | {f.split(":")[-1].split(".")[0] for f in gold.functions}
    return any(len(n) >= 4 and re.search(rf"\b{re.escape(n)}\b", text) for n in names)


def taxonomy(items: dict[str, Instance], golds: dict[str, Gold], board: dict[str, dict[str, dict[str, float]]],
             search: dict[str, dict[str, Any]]) -> tuple[str, dict[str, int], int]:
    misses = sorted(i for i in golds if board["omnigraph_search"][i].get("file Acc@5") == 0.0)
    counts: dict[str, int] = defaultdict(int)
    lines = ["| Instance | Gold files | First gold file rank | Issue names file/symbol | Baselines with File Acc@5 | Category |", "|---" * 6 + "|"]
    chosen = set(random.Random(42).sample(misses, min(20, len(misses))))
    for iid in misses:
        files, gold = search[iid]["files"], golds[iid]
        ranks = [files.index(f) + 1 for f in gold.files if f in files]
        lead = min(ranks, default=None)
        if lead is not None:
            category = "near miss (rank 6-20)"
        elif anchored(items[iid], gold):
            category = "not retrieved, issue names the location"
        else:
            category = "not retrieved, no lexical anchor"
        counts[category] += 1
        if iid in chosen:
            winners = [d for d in DRIVERS[2:] if board[d][iid].get("file Acc@5") == 1.0]
            lines.append(f"| {iid} | {len(gold.files)} | {lead or '>20'} | {'yes' if anchored(items[iid], gold) else 'no'} | "
                         f"{', '.join(winners) or '-'} | {category} |")
    return "\n".join(lines), dict(counts), len(misses)


def bars_svg(board: dict[str, dict[str, dict[str, float]]]) -> str:
    panels = (("file Acc@5", "File Acc@5"), ("module Acc@10", "Module Acc@10"), ("function Acc@10", "Function Acc@10"))
    width, row, label_w, bar_w = 300, 26, 130, 140
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width * 3}" height="{60 + row * len(DRIVERS)}" '
           f'role="img" aria-label="Primary endpoints by driver">{SVG_STYLE}<rect class="bg" width="100%" height="100%"/>']
    for p, (metric, title) in enumerate(panels):
        x0 = p * width
        out.append(f'<text x="{x0 + label_w}" y="22" font-weight="600">{title}</text>')
        for j, d in enumerate(DRIVERS):
            value, y = mean(board[d], metric), 40 + j * row
            color = BLUE if d.startswith("omnigraph") else GRAY
            out.append(f'<text x="{x0 + label_w - 6}" y="{y + 13}" text-anchor="end" class="muted">{d}</text>'
                       f'<rect x="{x0 + label_w}" y="{y + 2}" width="{bar_w * value:.1f}" height="14" rx="4" fill="{color}">'
                       f"<title>{d} {title}: {value:.3f}</title></rect>"
                       f'<text x="{x0 + label_w + bar_w * value + 4:.1f}" y="{y + 13}">{value:.2f}</text>')
    return "\n".join(out) + "\n</svg>\n"


def forest_svg(found: list[dict[str, Any]]) -> str:
    rows = [r for r in found if r["primary"] and (not r["posthoc"] or r["baseline"].split(" ")[0] in ("bm25", "dense"))]
    rows.sort(key=lambda r: (r["posthoc"], r["metric"], r["treatment"], r["baseline"]))
    left, scale, row = 380, 600, 18
    def x(v: float) -> float:
        return left + (v + 0.2) * scale

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{left + 0.8 * scale + 20:.0f}" height="{60 + row * len(rows)}" '
           f'role="img" aria-label="Paired differences with 95% bootstrap CIs">{SVG_STYLE}<rect class="bg" width="100%" height="100%"/>'
           f'<text x="{left}" y="11" class="muted">Paired difference, OmniGraph minus baseline, with 95% bootstrap CI</text>']
    for tick in (-0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5):
        out.append(f'<line class="grid" x1="{x(tick):.1f}" x2="{x(tick):.1f}" y1="30" y2="{40 + row * len(rows)}"'
                   f'{" stroke-width=\"2\"" if tick == 0 else ""}/><text x="{x(tick):.1f}" y="24" text-anchor="middle" class="muted">{tick:+.1f}</text>')
    for i, r in enumerate(rows):
        y, color = 44 + i * row, GRAY if r["posthoc"] else BLUE
        name = f"{r['treatment'].removeprefix('omnigraph_')} vs {r['baseline']} | {r['metric']}"
        out.append(f'<text x="{left - 10}" y="{y + 4}" text-anchor="end" class="{"muted" if r["posthoc"] else ""}">{escape(name)}</text>'
                   f'<line x1="{x(r["ci_low"]):.1f}" x2="{x(r["ci_high"]):.1f}" y1="{y}" y2="{y}" stroke="{color}" stroke-width="2"/>'
                   f'<circle cx="{x(r["diff"]):.1f}" cy="{y}" r="4.5" fill="{color if not r["posthoc"] else "none"}" stroke="{color}" stroke-width="2">'
                   f'<title>{escape(name)}: {r["diff"]:+.3f} [{r["ci_low"]:+.3f}, {r["ci_high"]:+.3f}]</title></circle>')
    return "\n".join(out) + "\n</svg>\n"


def repo_svg(board: dict[str, dict[str, dict[str, float]]], repos: dict[str, set[str]]) -> str:
    left, scale, row = 200, 420, 24
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{left + scale + 60}" height="{86 + row * len(repos)}" '
           f'role="img" aria-label="File Acc@5 per repo">{SVG_STYLE}<rect class="bg" width="100%" height="100%"/>'
           f'<circle cx="{left}" cy="16" r="5" fill="{BLUE}"/><text x="{left + 10}" y="20">omnigraph_search</text>'
           f'<circle cx="{left + 150}" cy="16" r="5" fill="none" stroke="{GRAY}" stroke-width="2"/><text x="{left + 160}" y="20">bm25</text>']
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0):
        out.append(f'<line class="grid" x1="{left + tick * scale}" x2="{left + tick * scale}" y1="34" y2="{44 + row * len(repos)}"/>'
                   f'<text x="{left + tick * scale}" y="{58 + row * len(repos)}" text-anchor="middle" class="muted">{tick:.2f}</text>')
    out.append(f'<text x="{left + scale / 2}" y="{78 + row * len(repos)}" text-anchor="middle" class="muted">File Acc@5</text>')
    for i, (repo, ids) in enumerate(repos.items()):
        y = 48 + i * row
        ours, base = mean(board["omnigraph_search"], "file Acc@5", ids), mean(board["bm25"], "file Acc@5", ids)
        out.append(f'<text x="{left - 10}" y="{y + 4}" text-anchor="end">{repo} (n={len(ids)})</text>'
                   f'<line class="grid" x1="{left + base * scale:.1f}" x2="{left + ours * scale:.1f}" y1="{y}" y2="{y}" stroke-width="2"/>'
                   f'<circle cx="{left + ours * scale:.1f}" cy="{y}" r="4" fill="{BLUE}"><title>omnigraph_search {ours:.2f}</title></circle>'
                   f'<circle cx="{left + base * scale:.1f}" cy="{y}" r="5" fill="none" stroke="{GRAY}" stroke-width="2"><title>bm25 {base:.2f}</title></circle>')
    return "\n".join(out) + "\n</svg>\n"


def main() -> None:
    dev = set((OUT / "dev_split.txt").read_text(encoding="utf-8").split())
    items = {i.instance_id: i for i in load("swe_lite") if i.instance_id not in dev}
    golds = {iid: official_gold(i) for iid, i in items.items()}
    rows = {d: read_rows(OUT / f"{d}.jsonl") for d in DRIVERS}
    board = {d: scores(rows[d], golds) for d in DRIVERS}
    found = json.loads((OUT / "stats_official.json").read_text(encoding="utf-8"))
    primary = [r for r in found if "p_holm" in r]
    posthoc = [r for r in found if r["primary"] and r["posthoc"] and r["baseline"].split(" ")[0] in ("bm25", "dense")]
    cbm = json.loads((OUT / "cbm_ram_check.json").read_text(encoding="utf-8"))
    repos: dict[str, set[str]] = defaultdict(set)
    for iid, item in items.items():
        repos[item.repo].add(iid)
    repos = dict(sorted(repos.items(), key=lambda kv: -len(kv[1])))
    patch = {"1 gold function": {i for i, g in golds.items() if len(g.functions) == 1},
             "2+ gold functions": {i for i, g in golds.items() if len(g.functions) > 1}}
    failures, counts, n_miss = taxonomy(items, golds, board, {r["instance_id"]: r for r in rows["omnigraph_search"]})
    (REPORT / "charts").mkdir(parents=True, exist_ok=True)
    (REPORT / "charts" / "primary_endpoints.svg").write_text(bars_svg(board), encoding="utf-8")
    (REPORT / "charts" / "paired_differences.svg").write_text(forest_svg(found), encoding="utf-8")
    (REPORT / "charts" / "per_repo_file_acc5.svg").write_text(repo_svg(board, repos), encoding="utf-8")
    template = (Path(__file__).parent / "exp1_template.md").read_text(encoding="utf-8")
    text = template.format(
        headline=headline(board, rows), references=references(), holm=holm_table(primary, False),
        significant=sum(r["p_holm"] < 0.05 for r in primary), total=len(primary), posthoc=holm_table(posthoc, True),
        repos=slice_table(board, repos), patch=slice_table(board, patch), failures=failures, n_miss=n_miss,
        counts="\n".join(f"| {k} | {v} | {v / n_miss:.0%} |" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])),
        cbm="\n".join(f"| {c['repo']} | {c['harness_peak_mb']} | {max(c['cbm_process_peaks_mb'].values())} | {c['true_peak_upper_bound_mb']} |" for c in cbm),
        dropped=DROPPED.strip())
    (REPORT / "EXP1_SWE_LITE_REPORT.md").write_text(text, encoding="utf-8")
    print(f"wrote {REPORT / 'EXP1_SWE_LITE_REPORT.md'}; {len(primary)} primary tests, {n_miss} File@5 misses")


if __name__ == "__main__":
    main()
