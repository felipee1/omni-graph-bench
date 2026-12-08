import json
import math
import os
import re
import statistics
import warnings
from collections import defaultdict
from collections.abc import Callable, Sequence
from importlib.metadata import version
from pathlib import Path
from typing import Any

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch
from omni.extract.dispatch import CODE, SCRIPT
from omni.extract.langs import SPECS

from bench import arena_report, code_stale, paper_report
from bench.dataset import load, official_gold
from bench.exp1 import DRIVERS
from bench.exp1 import mean as board_mean
from bench.run import efficiency
from bench.stats import analyse, holm, read_rows, scores

ROOT = Path(__file__).resolve().parents[1]

RESULTS = ROOT / "results"
FIGURES, TABLES = ROOT / "paper" / "figures", ROOT / "paper" / "tables"
SWE, TRACK1 = RESULTS / "swe_lite", RESULTS / "arena" / "swe_lite_track1.jsonl"
STALE, POLY, MATRIX = RESULTS / "code_stale", RESULTS / "polyglot" / "phase1_audit.md", RESULTS / "paper_matrix" / "runs.jsonl"
EXPECTED = {"exp1": 224, "track1": 100, "code_stale": 50, "matrix": 81}
OKABE = {"black": "#000000", "orange": "#E69F00", "sky": "#56B4E9", "green": "#009E73", "yellow": "#F0E442",
         "blue": "#0072B2", "vermillion": "#D55E00", "purple": "#CC79A7", "grey": "#999999"}
DRIVER_STYLE = {"omnigraph_search": ("OmniGraph search", OKABE["blue"]), "omnigraph_brief": ("OmniGraph brief", OKABE["sky"]),
                "dense": ("Dense RAG", OKABE["green"]), "bm25": ("BM25", OKABE["orange"]),
                "graphify": ("Graphify 0.9.126", OKABE["vermillion"]), "codebase_memory": ("codebase-memory 0.12.1", OKABE["purple"])}
CONDITION_STYLE = {"C0": ("C0 no tool", OKABE["grey"]), "C1": ("C1 codebase-memory MCP", OKABE["purple"]),
                   "C2": ("C2 Graphify MCP", OKABE["vermillion"]), "C3": ("C3 OmniGraph MCP", OKABE["sky"]),
                   "C6": ("C6 OmniGraph CLI skill", OKABE["blue"])}
ENDPOINTS = (("file", "Acc@5"), ("module", "Acc@10"), ("function", "Acc@10"))
ARM_ORDER = ("haiku", "sonnet", "gemini-4-hydrogen-medium")
FULL_WIDTH = 7.0


def style() -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.titlesize": 8, "axes.labelsize": 7,
                         "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6.5, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.5,
                         "axes.axisbelow": True, "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 300,
                         "svg.hashsalt": "omni-graph-bench", "axes.linewidth": 0.6})


def save(fig: Figure, name: str) -> list[Path]:
    FIGURES.mkdir(parents=True, exist_ok=True)
    pdf, png = FIGURES / f"{name}.pdf", FIGURES / f"{name}.png"
    fig.savefig(pdf, metadata={"CreationDate": None, "ModDate": None, "Producer": None, "Creator": None}, bbox_inches="tight")
    fig.savefig(png, dpi=300, metadata={"Software": None}, bbox_inches="tight")
    plt.close(fig)
    return [pdf, png]


def jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def pct(new: float, old: float) -> float:
    return 100.0 * (new - old) / old


def tex(text: str) -> str:
    return text.replace("\\", "\\textbackslash{}").replace("_", "\\_").replace("%", "\\%").replace("&", "\\&").replace("#", "\\#")


def num(value: float, fmt: str = ",.0f") -> str:
    return "$" + format(value, fmt).replace(",", "{,}") + "$"


def pval(value: float) -> str:
    return "$<0.0001$" if round(value, 4) == 0 else num(value, ".4f")


def write_table(name: str, columns: str, header: Sequence[str], body: Sequence[Sequence[str]], notes: Sequence[str]) -> Path:
    TABLES.mkdir(parents=True, exist_ok=True)
    width = len(header)
    lines = [f"\\begin{{tabular}}{{{columns}}}", "\\toprule", " & ".join(header) + " \\\\", "\\midrule"]
    for row in body:
        lines.append("\\midrule" if row == ["MIDRULE"] else " & ".join(row) + " \\\\")
    lines.append("\\bottomrule")
    lines += [f"\\multicolumn{{{width}}}{{p{{\\linewidth}}}}{{\\footnotesize {note}}} \\\\" for note in notes]
    lines.append("\\end{tabular}")
    path = TABLES / f"{name}.tex"
    path.write_text(re.sub(r"(?<!\\)%", r"\\%", "\n".join(lines)) + "\n", encoding="utf-8", newline="\n")
    return path


def study1() -> dict[str, Any]:
    dev = set((SWE / "dev_split.txt").read_text(encoding="utf-8").split())
    golds = {i.instance_id: official_gold(i) for i in load("swe_lite") if i.instance_id not in dev}
    rows = {d: read_rows(SWE / f"{d}.jsonl") for d in DRIVERS}
    assert len(golds) == EXPECTED["exp1"], len(golds)
    assert all(len(r) == EXPECTED["exp1"] and {x["instance_id"] for x in r} == set(golds) for r in rows.values())
    _, found = analyse(rows, golds)
    committed = {(r["treatment"], r["baseline"], r["metric"]): r for r in jsonl_or_list(SWE / "stats_official.json")}
    for r in found:
        twin = committed[(r["treatment"], r["baseline"], r["metric"])]
        assert all(math.isclose(r[k], twin[k], rel_tol=1e-9, abs_tol=1e-12) for k in ("a", "b", "diff", "p")), r
        assert ("p_holm" in r) == ("p_holm" in twin) and math.isclose(r.get("p_holm", 0), twin.get("p_holm", 0), rel_tol=1e-9)
    board = {d: scores(rows[d], golds) for d in DRIVERS}
    return {"board": board, "eff": {d: efficiency(rows[d]) for d in DRIVERS}, "found": found,
            "cbm": json.loads((SWE / "cbm_ram_check.json").read_text(encoding="utf-8"))}


def jsonl_or_list(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, list)
    return data


def track1() -> dict[str, Any]:
    rows, failed = arena_report.latest(TRACK1)
    assert len(rows) == EXPECTED["track1"] and not failed, (len(rows), len(failed))
    by: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by[r["condition"]].append(r)
    assert {c: len(v) for c, v in by.items()} == {c: EXPECTED["track1"] // 5 for c in CONDITION_STYLE}
    assert arena_report.render(TRACK1) == (TRACK1.parent / f"{TRACK1.stem}_audit.md").read_text(encoding="utf-8")
    primary = [arena_report.paired(rows, t, "C0", m) for t in ("C1", "C2", "C3") for m in arena_report.PREREGISTERED]
    addendum = [arena_report.paired(rows, "C6", b, m) for b in ("C3", "C0") for m in arena_report.ADDENDUM]
    for family in (primary, addendum):
        for row, adjusted in zip(family, holm([r["p"] for r in family]), strict=True):
            row["holm"] = adjusted
    return {"rows": rows, "by": by, "primary": primary, "addendum": addendum}


def wilson_interval(hits: int, n: int) -> tuple[float, float, float]:
    p, z = hits / n, 1.96
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    low, high = max(0.0, centre - half), min(1.0, centre + half)
    assert code_stale.wilson(hits, n) == f"{p:.2f} [{low:.2f}, {high:.2f}]"
    return p, low, high


def staleness() -> dict[str, Any]:
    rows = jsonl(STALE / "results.jsonl")
    assert len(rows) == EXPECTED["code_stale"], len(rows)
    report = (STALE / "report.md").read_text(encoding="utf-8")
    omni_version = re.search(r"omni_graph_version: (\S+)", report)
    assert omni_version
    names = {"static": "Static memory (CLAUDE.md)", "file_hash": "File SHA-256",
             "omnigraph": f"OmniGraph v{omni_version.group(1)} AST anchor"}
    out: dict[str, Any] = {"names": names, "strings": {}, "numbers": {}}
    for system, name in names.items():
        cells = code_stale.scores(rows, system)
        assert f"| {name} | " + " | ".join(cells.values()) + " |" in report, system
        pos, neg = [r for r in rows if r["label"] == 1], [r for r in rows if r["label"] == 0]
        tp, fp = sum(r[system] for r in pos), sum(r[system] for r in neg)
        precision = tp / (tp + fp) if tp + fp else float("nan")
        recall, fir = wilson_interval(tp, len(pos)), wilson_interval(fp, len(neg))
        f1 = 2 * precision * recall[0] / (precision + recall[0]) if tp else 0.0
        out["strings"][system] = cells
        out["numbers"][system] = {"precision": precision, "recall": recall, "f1": f1, "fir": fir}
    out["counts"] = {"pos": sum(r["label"] for r in rows), "neg": sum(1 - r["label"] for r in rows)}
    return out


def polyglot() -> dict[str, Any]:
    text = POLY.read_text(encoding="utf-8")
    tools = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and re.match(r"(OmniGraph|codebase-memory|Graphify) ", cells[0]):
            tools.append({"tool": cells[0], "wall": float(cells[1]), "mb": float(cells[2]), "symbols": int(cells[3]),
                          "src": int(cells[4]), "languages": len(cells[5].split(", "))})
    families = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.fullmatch(r"(grpc|http|kafka):", cells[0]):
            families[cells[0].rstrip(":")] = (int(cells[3]), int(cells[4]))
    assert len(tools) == 3 and set(families) == {"grpc", "http", "kafka"}, (tools, families)
    return {"tools": tools, "families": families}


def arm_label(harness: str, reported: str) -> str:
    words = reported.split("-")
    if harness == "claude":
        return f"Claude Code: {words[1].title()} {'.'.join(words[2:])}"
    return f"Antigravity: {words[0].title()} {words[1]} {words[2].title()} ({words[3]})"


def matrix() -> dict[str, Any]:
    rows = [r for r in read_rows(MATRIX) if not r.get("infrastructure_failure")]
    assert len(rows) == EXPECTED["matrix"], len(rows)
    assert paper_report.report(MATRIX.relative_to(ROOT)) == (MATRIX.parent / "report.md").read_text(encoding="utf-8")
    arms: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        arms[r["model_requested"]].append(r)
    assert sorted(arms) == sorted(ARM_ORDER) and all(len(v) == EXPECTED["matrix"] // 3 for v in arms.values())
    for group in arms.values():
        cells: dict[tuple[str, str], int] = defaultdict(int)
        for r in group:
            cells[(r["case"], r["condition"])] += 1
        assert set(cells.values()) == {3} and len(cells) == 9, cells
    labels = {m: arm_label(g[0]["harness"], g[0]["model_reported"]) for m, g in arms.items()}
    return {"arms": arms, "labels": labels, "corrected": [r for r in rows if r.get("superseded")]}


def select(rows: Sequence[dict[str, Any]], **where: Any) -> list[dict[str, Any]]:
    return [r for r in rows if all(r[k] == v for k, v in where.items())]


def values(rows: Sequence[dict[str, Any]], key: str) -> list[float]:
    return [float(r[key]) for r in rows]


def paired(rows: Sequence[dict[str, Any]], a: str, b: str, metric: str) -> tuple[float, float, float, int]:
    cells = {(r["condition"], r["case"], r["repeat"]): r for r in rows}
    keys = sorted({(c, k) for (cond, c, k) in cells if cond == a} & {(c, k) for (cond, c, k) in cells if cond == b})
    diffs = [float(cells[(a, *k)][metric]) - float(cells[(b, *k)][metric]) for k in keys]
    mid, low, high = paper_report.paired_ci(diffs)
    return mid, low, high, len(keys)


def box(ax: Axes, x: float, y: float, w: float, h: float, title: str, body: str, color: str, dashed: bool = False) -> None:
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.02", linewidth=0.9,
                                edgecolor=color, facecolor=color + "22", linestyle="--" if dashed else "-"))
    ax.text(x + w / 2, y + h - 0.06, title, ha="center", va="top", fontsize=6.0, fontweight="bold")
    ax.text(x + w / 2, y + h - 0.24, body, ha="center", va="top", fontsize=5.0, linespacing=1.35)


def arrow(ax: Axes, start: tuple[float, float], end: tuple[float, float], dashed: bool = False) -> None:
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=7, linewidth=0.8, color="#333333",
                                 linestyle="--" if dashed else "-"))


def fig1() -> list[Path]:
    languages = len(SPECS) + len({frozenset(CODE - SCRIPT), frozenset(SCRIPT)})
    fig, ax = plt.subplots(figsize=(FULL_WIDTH, 1.95))
    ax.set_xlim(0, 7.2)
    ax.set_ylim(0, 1.5)
    ax.axis("off")
    stages = [("Sources", "repositories\ndocs, runbooks\nteam rules, skills", OKABE["grey"]),
              ("Extraction", f"tree-sitter,\n{languages} languages\n({len(SPECS)} via LangSpec)\n"
               "OpenAPI, gRPC, Kafka\nlocal ONNX models", OKABE["orange"]),
              ("Graph store", "one SQLite file\nper environment\nAST-anchored\nclaims", OKABE["green"]),
              ("Retrieval", "BM25 + dense (RRF)\ncross-encoder\npersonalised\nPageRank", OKABE["purple"]),
              ("Warm daemon", "127.0.0.1 + token\nmodels kept\nloaded", OKABE["vermillion"])]
    width, gap, top, height = 1.08, 0.12, 1.42, 1.15
    for i, (title, body, color) in enumerate(stages):
        x = 0.05 + i * (width + gap)
        box(ax, x, top - height, width, height, title, body, color)
        if i:
            arrow(ax, (x - gap, top - height / 2), (x, top - height / 2))
    x = 0.05 + len(stages) * (width + gap)
    box(ax, x, top - 0.52, 1.12, 0.52, "CLI + Agent Skill", "default", OKABE["blue"])
    box(ax, x, top - height, 1.12, 0.52, "MCP server", "optional extra", OKABE["sky"], dashed=True)
    arrow(ax, (x - gap, top - height / 2), (x, top - 0.26))
    arrow(ax, (x - gap, top - height / 2), (x, top - height + 0.26), dashed=True)
    ax.text(3.6, 0.05, f"OmniGraph v{version('omni-graph')}: everything runs locally; no LLM call is made while indexing.",
            ha="center", va="bottom", fontsize=6.2, color="#444444")
    return save(fig, "fig1_architecture")


def fig2(s1: dict[str, Any]) -> list[Path]:
    fig, (left, right) = plt.subplots(1, 2, figsize=(FULL_WIDTH, 2.5), gridspec_kw={"width_ratios": [1.35, 1]})
    width = 0.8 / len(DRIVERS)
    for j, driver in enumerate(DRIVERS):
        label, color = DRIVER_STYLE[driver]
        heights = [100 * board_mean(s1["board"][driver], f"{lv} {m}") for lv, m in ENDPOINTS]
        left.bar([i - 0.4 + width * (j + 0.5) for i in range(len(ENDPOINTS))], heights, width, color=color, label=label,
                 edgecolor="white", linewidth=0.3)
    left.set_xticks(range(len(ENDPOINTS)), [f"{lv.title()} {m}" for lv, m in ENDPOINTS])
    left.set_ylabel("instances localized (%)")
    left.set_ylim(0, 100)
    left.set_title(f"A. Localization, SWE-bench Lite (n = {EXPECTED['exp1']})", loc="left")
    left.legend(ncol=2, frameon=False, loc="upper right")
    for driver in DRIVERS:
        if driver == "codebase_memory":
            continue
        label, color = DRIVER_STYLE[driver]
        eff, acc = s1["eff"][driver], 100 * board_mean(s1["board"][driver], "file Acc@5")
        median, peak = eff["peak_ram_mb_median"] / 1000, eff["peak_ram_mb_max"] / 1000
        right.plot([median, peak], [acc, acc], color=color, linewidth=1.2)
        right.scatter([median], [acc], color=color, s=22, zorder=3)
        right.scatter([peak], [acc], color=color, marker="|", s=60, zorder=3)
        right.annotate(f"{label}\n{median:.2f} / {peak:.2f} GB", (peak, acc), xytext=(4, -2), textcoords="offset points",
                       fontsize=5.8, va="center")
    label, color = DRIVER_STYLE["codebase_memory"]
    bounds = sorted(c["true_peak_upper_bound_mb"] / 1000 for c in s1["cbm"])
    acc = 100 * board_mean(s1["board"]["codebase_memory"], "file Acc@5")
    right.plot(bounds, [acc] * len(bounds), color=color, linestyle=":", linewidth=1.0)
    right.scatter(bounds, [acc] * len(bounds), facecolors="white", edgecolors=color, s=22, zorder=3)
    right.annotate(f"{label}\nupper bound, {len(bounds)} repos only", (bounds[-1], acc), xytext=(4, 0), textcoords="offset points",
                   fontsize=5.8, va="center")
    right.set_xscale("log")
    right.set_xlim(0.1, 40)
    right.margins(y=0.12)
    right.set_xlabel("indexing peak RAM, GB (dot: median, bar: max over repo groups)")
    right.set_ylabel("File Acc@5 (%)")
    right.set_title("B. Memory vs. file localization", loc="left")
    fig.tight_layout()
    return save(fig, "fig2_retrieval_efficiency")


def fig3(t1: dict[str, Any], stale: dict[str, Any]) -> list[Path]:
    fig, (left, right) = plt.subplots(1, 2, figsize=(FULL_WIDTH, 2.6), gridspec_kw={"width_ratios": [1.2, 1]})
    order = ["C0", "C6", "C3", "C2", "C1"]
    means = {c: statistics.fmean(values(t1["by"][c], "total_tokens")) / 1000 for c in order}
    prompts = {c: statistics.fmean(values(t1["by"][c], "first_turn_prompt_tokens")) / 1000 for c in order}
    for i, c in enumerate(order):
        color = CONDITION_STYLE[c][1]
        left.bar(i, means[c], 0.62, color=color, edgecolor="white", linewidth=0.3)
        left.bar(i, prompts[c], 0.62, color="none", edgecolor="#333333", hatch="////", linewidth=0.4)
        points = values(t1["by"][c], "total_tokens")
        left.scatter([i + (k - (len(points) - 1) / 2) * 0.022 for k in range(len(points))], [p / 1000 for p in points],
                     s=3, color="#222222", alpha=0.55, zorder=3, linewidths=0)
    left.axhline(means["C0"], color="#555555", linestyle="--", linewidth=0.7)
    six = next(r for r in t1["addendum"] if r["baseline"] == "C3" and r["metric"] == "total_tokens")
    top = max(max(values(t1["by"][c], "total_tokens")) for c in ("C6", "C3")) / 1000 + 8
    left.plot([1, 1, 2, 2], [top - 4, top, top, top - 4], color="#333333", linewidth=0.6)
    left.text(1.5, top + 3, f"C6 vs C3: {pct(six['a'], six['b']):+.0f}%\n"
              f"Holm p = {six['holm']:.4f}", ha="center", va="bottom", fontsize=6)
    short = {"C0": "no tool", "C1": "codebase-\nmemory MCP", "C2": "Graphify\nMCP", "C3": "OmniGraph\nMCP",
             "C6": "OmniGraph\nCLI skill"}
    left.set_xticks(range(len(order)), [f"{c}\n{short[c]}" for c in order])
    left.set_ylabel("total tokens per task (thousands)")
    left.set_title(f"A. Track 1 agent cost (n = {EXPECTED['track1']}, 20 per condition)", loc="left")
    left.legend(handles=[Patch(facecolor="white", edgecolor="#333333", hatch="////", label="1st-turn prompt"),
                         Line2D([], [], color="#555555", linestyle="--", label="C0 mean")], frameon=False, loc="upper left")
    metrics = [("precision", "Precision"), ("recall", "Recall"), ("f1", "F1"), ("fir", "False invalidation")]
    systems = list(stale["names"])
    colors = {"static": OKABE["orange"], "file_hash": OKABE["purple"], "omnigraph": OKABE["blue"]}
    width = 0.8 / len(systems)
    for j, system in enumerate(systems):
        nums = stale["numbers"][system]
        for i, (key, _) in enumerate(metrics):
            x = i - 0.4 + width * (j + 0.5)
            value = nums[key]
            point = value[0] if isinstance(value, tuple) else value
            if math.isnan(point):
                right.text(x, 0.02, "n/a", ha="center", va="bottom", fontsize=5.5, rotation=90)
                continue
            right.bar(x, point, width, color=colors[system], edgecolor="white", linewidth=0.3,
                      label=stale["names"][system] if i == 1 else None)
            if point == 0:
                right.plot([x - width * 0.45, x + width * 0.45], [0.006, 0.006], color=colors[system], linewidth=2.2,
                           solid_capstyle="butt")
            if isinstance(value, tuple):
                right.errorbar(x, point, yerr=[[point - value[1]], [value[2] - point]], color="#222222", linewidth=0.6, capsize=1.5)
    right.set_xticks(range(len(metrics)), [m for _, m in metrics])
    right.set_ylim(0, 1.12)
    right.set_ylabel("rate (Wilson 95% CI)")
    right.set_title(f"B. Code-STALE ({stale['counts']['pos']} logic / {stale['counts']['neg']} other commits)", loc="left")
    right.legend(frameon=False, loc="upper center", ncol=1, bbox_to_anchor=(0.5, -0.12))
    fig.tight_layout()
    return save(fig, "fig3_interface_and_staleness")


def arm_callouts(rows: list[dict[str, Any]]) -> str:
    case2 = {c: values(select(rows, case="case2", condition=c), "total_tokens") for c in ("C0", "C3", "C6")}
    mean2, median2 = pct(statistics.fmean(case2["C6"]), statistics.fmean(case2["C0"])), pct(
        statistics.median(case2["C6"]), statistics.median(case2["C0"]))
    c6, c3, c0 = (select(rows, condition=c) for c in ("C6", "C3", "C0"))
    mcp = pct(statistics.fmean(values(c6, "total_tokens")), statistics.fmean(values(c3, "total_tokens")))
    _, low, high, _ = paired(rows, "C6", "C3", "total_tokens")
    turns = pct(statistics.fmean(values(c6, "turns")), statistics.fmean(values(c0, "turns")))
    excludes = "excludes 0" if low > 0 or high < 0 else "includes 0"
    return (f"Case 2, C6 vs C0 tokens:\n  mean {mean2:+.0f}%, median {median2:+.0f}%\n"
            f"All cases, C6 vs C3 tokens:\n  {mcp:+.0f}% (paired 95% CI {excludes})\n"
            f"All cases, C6 vs C0 turns: {turns:+.0f}%")


def fig4(m: dict[str, Any]) -> list[Path]:
    fig, axes = plt.subplots(1, 3, figsize=(FULL_WIDTH, 3.0), sharey=True)
    conditions, cases = ("C0", "C3", "C6"), ("case1", "case2", "case3")
    width = 0.26
    wins = 0
    for ax, model in zip(axes, ARM_ORDER, strict=True):
        rows = m["arms"][model]
        case2_means = {c: statistics.fmean(values(select(rows, case="case2", condition=c), "total_tokens")) for c in conditions}
        wins += min(case2_means, key=lambda c: case2_means[c]) == "C6"
        for j, condition in enumerate(conditions):
            label, color = CONDITION_STYLE[condition]
            for i, case in enumerate(cases):
                cell = sorted(select(rows, case=case, condition=condition), key=lambda r: r["repeat"])
                x = i + (j - 1) * width
                ax.bar(x, statistics.fmean(values(cell, "total_tokens")) / 1000, width * 0.92, color=color,
                       label=label if i == 0 else None, edgecolor="white", linewidth=0.3)
                ax.scatter([x + (k - 1) * width * 0.22 for k in range(len(cell))], [v / 1000 for v in values(cell, "total_tokens")],
                           s=7, color="#111111", zorder=3, linewidths=0)
        ax.set_yscale("log")
        ax.set_xticks(range(len(cases)), [c.replace("case", "Case ") for c in cases])
        ax.set_title(m["labels"][model], fontsize=7.2)
        ax.text(0.0, -0.16, arm_callouts(rows), transform=ax.transAxes, va="top", ha="left", fontsize=5.9, linespacing=1.35)
    axes[0].set_ylabel("total tokens per run (thousands, log)")
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.93))
    fig.suptitle(f"Study 5: {EXPECTED['matrix']} confirmatory runs, 3 repeats per cell (dots); C6 has the lowest Case 2 mean "
                 f"in {wins} of {len(ARM_ORDER)} arms", fontsize=7.5, y=0.99)
    return save(fig, "fig4_paper_matrix_per_case")


def tab1(s1: dict[str, Any]) -> Path:
    body = []
    for driver in DRIVERS:
        eff = s1["eff"][driver]
        scores = [num(100 * board_mean(s1["board"][driver], f"{lv} {m}"), ".1f") for lv, m in ENDPOINTS]
        mrr = num(board_mean(s1["board"][driver], "function MRR"), ".3f")
        ram = num(eff["peak_ram_mb_median"]) + (r"$^\dagger$" if driver == "codebase_memory" else "")
        body.append([tex(DRIVER_STYLE[driver][0]), *scores, mrr, num(eff["index_s_median"], ".1f"), ram,
                     num(eff["peak_ram_mb_max"]), f"{num(eff['query_ms_p50'])} / {num(eff['query_ms_p95'])}"])
    body.append(["MIDRULE"])
    primary = [r for r in s1["found"] if "p_holm" in r]
    for treatment in ("omnigraph_search", "omnigraph_brief"):
        for baseline in (d for d in DRIVERS if not d.startswith("omnigraph")):
            cells = []
            for lv, metric in ENDPOINTS:
                key = (treatment, baseline, f"{lv} {metric}")
                r = next(x for x in primary if (x["treatment"], x["baseline"], x["metric"]) == key)
                cells.append(f"{num(100 * r['diff'], '+.1f')} ({pval(r['p_holm'])})")
            body.append([tex(f"{DRIVER_STYLE[treatment][0]} vs {DRIVER_STYLE[baseline][0]}"), *cells, "", "", "", "", ""])
    bounds = ", ".join(f"{tex(c['repo'])} {c['true_peak_upper_bound_mb']:,.0f}" for c in s1["cbm"])
    notes = [f"Top: means over n = {EXPECTED['exp1']} confirmatory instances (LocAgent metrics, official gold). Bottom: paired "
             "difference in percentage points (Holm-adjusted exact McNemar p over the primary family of "
             f"{len(primary)} tests). Peak RAM is per (repo, commit) group.",
             f"$^\\dagger$ codebase-memory indexes in a short-lived child process the harness did not sample; direct "
             f"measurement on {len(s1['cbm'])} repos gives upper bounds of {bounds} MB."]
    header = ["System", "File Acc@5", "Module Acc@10", "Func. Acc@10", "Func. MRR", "Index s (med.)", "Peak RAM MB (med.)",
              "Peak RAM MB (max)", "Query ms p50 / p95"]
    return write_table("tab1_retrieval", "l" + "r" * 8, header, body, notes)


def tab2(t1: dict[str, Any]) -> Path:
    order = ["C0", "C1", "C2", "C3", "C6"]
    metrics = [("total_tokens", "Total tokens", ",.0f"), ("non_cached_tokens", "Non-cached tokens", ",.0f"),
               ("first_turn_prompt_tokens", "1st-turn prompt", ",.0f"), ("turns", "Turns", ".2f"),
               ("file_acc@5", "File@5", ".2f"), ("func_acc@5", "Fn@5", ".2f")]
    body = [[tex(CONDITION_STYLE[c][0]), *[num(statistics.fmean(values(t1["by"][c], key)), fmt) for key, _, fmt in metrics]]
            for c in order]
    body.append(["MIDRULE"])
    for r in [x for x in t1["primary"] if x["metric"] == "total_tokens"] + t1["addendum"]:
        body.append([f"{r['treatment']} vs {r['baseline']}, {tex(r['metric'])}",
                     f"{num(r['diff'], '+,.0f')} [{num(r['low'], '+,.0f')}, {num(r['high'], '+,.0f')}]",
                     f"{num(pct(r['a'], r['b']), '+.1f')}\\%", f"Holm {pval(r['holm'])}", "", "", ""])
    notes = [f"Means over {EXPECTED['track1'] // 5} SWE-bench Lite instances per condition (n = {EXPECTED['track1']} runs, "
             "Claude Sonnet, one attempt per cell). Bottom: paired difference with bootstrap 95% CI, relative change and "
             "Holm-adjusted Wilcoxon p; C1--C3 vs C0 is the preregistered family (total tokens shown), C6 vs C3 and C0 the "
             "addendum family."]
    return write_table("tab2_track1", "l" + "r" * 6, ["Condition", *[name for _, name, _ in metrics]], body, notes)


def tab3(poly: dict[str, Any], stale: dict[str, Any]) -> Path:
    body = [[tex(t["tool"]), num(t["wall"], ".1f"), num(t["mb"], ".0f"), num(t["symbols"]), num(t["src"]), str(t["languages"])]
            for t in poly["tools"]]
    family = poly["families"]
    body.append(["MIDRULE"])
    body.append(["OmniGraph v1.3.1 cross-service links", *[f"{k}: {v[1]}" for k, v in family.items()],
                 f"total {sum(v[1] for v in family.values())}", f"(v1.3: {sum(v[0] for v in family.values())})"])
    body.append(["MIDRULE"])
    body.append(["Code-STALE system", "TP/FN/FP/TN", "Precision", "Recall [95% CI]", "F1", "FIR [95% CI]"])
    body.append(["MIDRULE"])
    for system, name in stale["names"].items():
        s = stale["strings"][system]
        body.append([tex(name), s["TP/FN/FP/TN"], tex(s["precision"]), s["recall"], s["F1"], s["FIR overall"]])
    notes = ["Top: Study 3a, opentelemetry-demo 3.1.0, one shared index per tool. Cross-service links are provider-to-consumer "
             "edges on OmniGraph contract nodes. codebase-memory and Graphify have no contract nodes, and the committed audit "
             "records no contract-level count for them, so none is reported here (results/polyglot/phase1\\_audit.md).",
             f"Bottom: Study 4, {EXPECTED['code_stale']} real Python commits ({stale['counts']['pos']} logic changes); "
             "FIR = false invalidation rate; Wilson 95% intervals."]
    return write_table("tab3_polyglot_codestale", "lrrrrr",
                       ["Tool (Study 3a)", "Index s", "Peak MB", "Symbols", "In services", "Languages"], body, notes)


def tab4(m: dict[str, Any]) -> Path:
    body = []
    for model in ARM_ORDER:
        rows = m["arms"][model]
        body.append([f"\\multicolumn{{9}}{{l}}{{\\textit{{{tex(m['labels'][model])}}}}}"])
        for condition in ("C0", "C3", "C6"):
            g = select(rows, condition=condition)
            tokens = values(g, "total_tokens")
            body.append([condition, f"{sum(r['strict_pass'] for r in g)}/{len(g)}", num(paper_report.mean(values(g, "score")), ".2f"),
                         f"{num(paper_report.mean(tokens))} $\\pm$ {num(statistics.stdev(tokens))}", num(statistics.median(tokens)),
                         num(paper_report.mean(values(g, "non_cached_tokens"))), num(paper_report.mean(values(g, "turns")), ".1f"),
                         f"{num(paper_report.mean(values(g, 'omni_cli_calls')), '.1f')} / "
                         f"{num(paper_report.mean(values(g, 'mcp_calls')), '.1f')}",
                         f"{sum(bool(r.get('skill_triggered')) for r in g)}/{len(g)}"])
        for a, b in paper_report.COMPARISONS:
            cells = []
            for metric in ("total_tokens", "non_cached_tokens"):
                mid, low, high, _ = paired(rows, a, b, metric)
                cells.append(f"{num(mid, '+,.0f')} [{num(low, '+,.0f')}, {num(high, '+,.0f')}]")
            body.append([f"{a}$-${b}", f"\\multicolumn{{4}}{{l}}{{total {cells[0]}}}",
                         f"\\multicolumn{{4}}{{l}}{{non-cached {cells[1]}}}"])
        body.append(["MIDRULE"])
    body.pop()
    notes = [f"n = {EXPECTED['matrix'] // 9} runs per condition per arm (3 cases x 3 repeats); paired 95% bootstrap CIs over "
             f"(case, repeat) pairs, {paper_report.RESAMPLES:,} resamples, seed {paper_report.SEED}. Token totals use different "
             "formulas per harness (agy has no cache writes): compare within an arm only."]
    for r in m["corrected"]:
        sup = r["superseded"]
        notes.append(f"{tex(r['run_id'])}: token and turn counts re-derived from its committed stream (Addendum 3); "
                     f"as first recorded: {sup['total_tokens']:,} total, {sup['non_cached_tokens']:,} non-cached, "
                     f"{sup['turns']} turn(s); "
                     f"corrected: {r['total_tokens']:,}, {r['non_cached_tokens']:,}, {r['turns']}.")
    header = ["Cond.", "Strict 5/5", "Score", "Total tokens mean $\\pm$ sd", "Median", "Non-cached", "Turns", "CLI / MCP calls",
              "Skill"]
    return write_table("tab4_study5_arms", "l" + "r" * 8, header, body, notes)


def tab5(m: dict[str, Any]) -> Path:
    body = []
    for model in ARM_ORDER:
        rows = m["arms"][model]
        body.append([f"\\multicolumn{{8}}{{l}}{{\\textit{{{tex(m['labels'][model])}}}}}"])
        for case in ("case1", "case2", "case3"):
            base = statistics.fmean(values(select(rows, case=case, condition="C0"), "total_tokens"))
            for condition in ("C0", "C3", "C6"):
                g = select(rows, case=case, condition=condition)
                tokens = values(g, "total_tokens")
                body.append([case.replace("case", "Case ") if condition == "C0" else "", condition,
                             f"{sum(r['strict_pass'] for r in g)}/{len(g)}", num(statistics.fmean(tokens)),
                             num(statistics.median(tokens)), num(statistics.fmean(values(g, "non_cached_tokens"))),
                             num(statistics.fmean(values(g, "turns")), ".1f"),
                             f"{num(pct(statistics.fmean(tokens), base), '+.0f')}\\%"])
        body.append(["MIDRULE"])
    body.pop()
    notes = ["Three repeats per cell. The last column is the change in mean total tokens against C0 in the same case."]
    header = ["Case", "Cond.", "Strict 5/5", "Total tokens mean", "Median", "Non-cached mean", "Turns", "vs C0"]
    return write_table("tab5_study5_per_case", "llrrrrrr", header, body, notes)


def main() -> None:
    os.chdir(ROOT)
    matplotlib.use("Agg")
    style()
    warnings.simplefilter("error")
    s1, t1, stale, poly, m = study1(), track1(), staleness(), polyglot(), matrix()
    print(f"row checks passed: Exp 1 {EXPECTED['exp1']}, Track 1 {EXPECTED['track1']}, Code-STALE {EXPECTED['code_stale']}, "
          f"Study 5 {EXPECTED['matrix']}; committed reports regenerate identically")
    jobs: list[Callable[[], Any]] = [fig1, lambda: fig2(s1), lambda: fig3(t1, stale), lambda: fig4(m), lambda: tab1(s1),
                                     lambda: tab2(t1), lambda: tab3(poly, stale), lambda: tab4(m), lambda: tab5(m)]
    for job in jobs:
        made = job()
        for path in made if isinstance(made, list) else [made]:
            print(path.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
