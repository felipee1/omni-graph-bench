"""Experiment 4, Code-STALE: AST-anchored knowledge staleness on 50 real commits (PREREGISTRATION_CODE_STALE.md)."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import shutil
import statistics
import subprocess
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from bench.dataset import CACHE, RESULTS
from bench.repos import REPOS

OUT = RESULTS / "code_stale"
WORK = CACHE / "code_stale"
REPO_ORDER = ["django/django", "psf/requests", "pallets/flask", "pytest-dev/pytest", "sphinx-doc/sphinx"]
QUOTAS = {"logic_change": 25, "format_only": 13, "other_symbol": 12}
MAX_COMMITS, MAX_BYTES, GIT_TIMEOUT = 4000, 200_000, 300


def git(mirror: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(mirror), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=GIT_TIMEOUT, check=False)
    return done.stdout if done.returncode == 0 else ""


def mirror_of(repo: str) -> Path:
    return REPOS / f"{repo.replace('/', '__')}.git"


def symbols(source: str) -> dict[str, tuple[str, str]] | None:
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return None
    found: dict[str, tuple[str, str]] = {}

    def record(node: ast.FunctionDef | ast.AsyncFunctionDef, name: str) -> None:
        body = node.body[1:] if node.body and isinstance(node.body[0], ast.Expr) and isinstance(
            getattr(node.body[0], "value", None), ast.Constant) and isinstance(node.body[0].value.value, str) else node.body
        clone = type(node)(**{**{f: getattr(node, f) for f in node._fields}, "body": body or [ast.Pass()]})
        found[name] = (ast.dump(clone, annotate_fields=False), ast.get_source_segment(source, node) or "")

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            record(node, node.name)
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    record(item, f"{node.name}.{item.name}")
    return found


def eligible_path(path: str) -> bool:
    parts = path.lower().split("/")
    return path.endswith(".py") and not any("test" in p or p == "migrations" for p in parts)


def candidates(repo: str) -> Iterator[dict[str, Any]]:
    mirror = mirror_of(repo)
    shas = git(mirror, "log", "--first-parent", "--no-merges", "--since=2019-01-01", f"-n{MAX_COMMITS}", "--format=%H %P",
               "HEAD").split("\n")
    for line in filter(None, shas):
        head, base = line.split()[:2]
        found: dict[str, dict[str, Any]] = {}
        for path in sorted(filter(eligible_path, git(mirror, "diff", "--name-only", "--diff-filter=M", base, head).split("\n"))):
            old, new = git(mirror, "show", f"{base}:{path}"), git(mirror, "show", f"{head}:{path}")
            if not old or not new or max(len(old), len(new)) > MAX_BYTES:
                continue
            before, after = symbols(old), symbols(new)
            if before is None or after is None:
                continue
            shared = sorted(set(before) & set(after))
            logic = [s for s in shared if before[s][0] != after[s][0]]
            fmt = [s for s in shared if before[s][0] == after[s][0] and before[s][1] != after[s][1]]
            same = [s for s in shared if before[s][1] == after[s][1]]
            base_case = {"repo": repo, "base_sha": base, "head_sha": head, "file": path}
            if len(logic) == 1 and "logic_change" not in found:
                found["logic_change"] = {**base_case, "symbol": logic[0], "label": 1, "category": "logic_change"}
            if fmt and "format_only" not in found:
                found["format_only"] = {**base_case, "symbol": fmt[0], "label": 0, "category": "format_only"}
            if logic and same and "other_symbol" not in found:
                found["other_symbol"] = {**base_case, "symbol": same[0], "label": 0, "category": "other_symbol",
                                         "changed_symbol": logic[0]}
        yield from found.values()


def sample(check: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    streams = {repo: candidates(repo) for repo in REPO_ORDER}
    pools: dict[str, dict[str, list[dict[str, Any]]]] = {repo: {c: [] for c in QUOTAS} for repo in REPO_ORDER}
    chosen: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for category, quota in QUOTAS.items():
        live = list(REPO_ORDER)
        while sum(c["category"] == category for c in chosen) < quota and live:
            for repo in list(live):
                if sum(c["category"] == category for c in chosen) >= quota:
                    break
                case = next_case(streams, pools, repo, category)
                if case is None:
                    live.remove(repo)
                    continue
                case["case"] = f"c{len(chosen) + len(rejected) + 1:03d}"
                (chosen if check(case) else rejected).append(case)
    return chosen, rejected


def next_case(streams: dict[str, Iterator[dict[str, Any]]], pools: dict[str, dict[str, list[dict[str, Any]]]],
              repo: str, category: str) -> dict[str, Any] | None:
    while not pools[repo][category]:
        case = next(streams[repo], None)
        if case is None:
            return None
        pools[repo][case["category"]].append(case)
    return pools[repo][category].pop(0)


class Omni:
    def __init__(self, base: Path) -> None:
        from omni.envs import Service

        shutil.rmtree(base, ignore_errors=True)
        self.base, self.home = base, base / "home"
        self.home.mkdir(parents=True)
        models = (Path.home() / ".omni-graph" / "models").as_posix()
        (self.home / "config.toml").write_text(f'profile = "en"\nmodels_dir = "{models}"\n', encoding="utf-8")
        self.service = Service(self.home)

    def project(self, case: dict[str, Any]) -> Path:
        return self.base / "repos" / case["case"]

    def place(self, case: dict[str, Any], sha: str) -> None:
        target = self.project(case) / case["file"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(git(mirror_of(case["repo"]), "show", f"{sha}:{case['file']}"), encoding="utf-8", newline="")

    def call(self, case: dict[str, Any], name: str, **arguments: Any) -> dict[str, Any]:
        from omni.tools import dispatch

        return dispatch(self.service, name, {"workspace_path": str(self.project(case)), **arguments})

    def key(self, case: dict[str, Any]) -> str:
        return f"{case['case']}:{case['file']}#{case['symbol']}"

    def indexed(self, case: dict[str, Any]) -> bool:
        self.place(case, case["base_sha"])
        self.service.add([self.project(case)], case["case"])
        found = self.call(case, "omni_get", id=self.key(case))
        return "error" not in found and found.get("key", found.get("canonical_key")) == self.key(case)

    def learn(self, case: dict[str, Any]) -> str:
        draft = {"statement": f"{case['symbol']} in {case['file']} is relied on by the billing team as documented.",
                 "anchors": [self.key(case)]}
        proposal = self.call(case, "omni_propose_knowledge", draft=draft, session_id=f"s-{case['case']}")
        result = self.call(case, "omni_commit_knowledge", proposal_id=proposal["proposal_id"], session_id=f"s-{case['case']}",
                           ops=[{"op": "CREATE", "confirmed": True}])
        return str(result["results"][0]["id"])

    def apply(self, case: dict[str, Any], claim: str) -> tuple[str, float]:
        self.place(case, case["head_sha"])
        start = time.perf_counter()
        self.service.sync(case["case"])
        seconds = time.perf_counter() - start
        return str(self.call(case, "omni_get", id=claim)["state"]), seconds


def file_changed(case: dict[str, Any]) -> bool:
    mirror = mirror_of(case["repo"])
    digest = [hashlib.sha256(git(mirror, "show", f"{sha}:{case['file']}").encode("utf-8")).hexdigest()
              for sha in (case["base_sha"], case["head_sha"])]
    return digest[0] != digest[1]


def wilson(hits: int, n: int) -> str:
    if n == 0:
        return "n/a"
    p, z = hits / n, 1.96
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f"{p:.2f} [{max(0.0, centre - half):.2f}, {min(1.0, centre + half):.2f}]"


def scores(rows: list[dict[str, Any]], system: str) -> dict[str, str]:
    pos = [r for r in rows if r["label"] == 1]
    neg = [r for r in rows if r["label"] == 0]
    tp = sum(r[system] for r in pos)
    fp = sum(r[system] for r in neg)
    precision = tp / (tp + fp) if tp + fp else float("nan")
    recall = tp / len(pos)
    f1 = 2 * precision * recall / (precision + recall) if tp else 0.0
    out = {"TP/FN/FP/TN": f"{tp}/{len(pos) - tp}/{fp}/{len(neg) - fp}",
           "precision": "n/a (no invalidations)" if math.isnan(precision) else f"{precision:.2f}",
           "recall": wilson(tp, len(pos)), "F1": f"{f1:.2f}", "FIR overall": wilson(fp, len(neg))}
    for category in ("format_only", "other_symbol"):
        subset = [r for r in neg if r["category"] == category]
        out[f"FIR {category}"] = wilson(sum(r[system] for r in subset), len(subset))
    return out


def report(rows: list[dict[str, Any]], rejected: int, meta: dict[str, Any]) -> str:
    systems = {"static": "Static memory (CLAUDE.md)", "file_hash": "File SHA-256", "omnigraph": "OmniGraph v1.4.0 AST anchor"}
    table = {s: scores(rows, s) for s in systems}
    columns = list(table["static"])
    lines = ["# Experiment 4: Code-STALE report", "",
             f"{len(rows)} real commits ({sum(r['label'] for r in rows)} logic changes, "
             f"{sum(r['category'] == 'format_only' for r in rows)} format-only, {sum(r['category'] == 'other_symbol' for r in rows)} "
             f"other-symbol); {rejected} candidates replaced because OmniGraph did not index the anchor at base. "
             "Preregistration: `PREREGISTRATION_CODE_STALE.md`. Raw rows: `results/code_stale/results.jsonl`. "
             "Rates with Wilson 95% intervals; positive = invalidated.", "",
             "| system | " + " | ".join(columns) + " |", "|---" * (len(columns) + 1) + "|"]
    lines += [f"| {systems[s]} | " + " | ".join(table[s][c] for c in columns) + " |" for s in systems]
    times = sorted(r["sync_seconds"] for r in rows)
    lines += ["", f"OmniGraph per-case sync (one-file project): median {statistics.median(times):.3f} s, "
                  f"P95 {times[min(len(times) - 1, math.ceil(0.95 * len(times)) - 1)]:.3f} s.", "",
              "## Disagreements with the ground truth (OmniGraph)", "",
              "| case | repo | category | file#symbol | state | head |", "|---|---|---|---|---|---|"]
    lines += [f"| {r['case']} | {r['repo']} | {r['category']} | `{r['file']}#{r['symbol']}` | {r['omnigraph_state']} | "
              f"{r['head_sha'][:10]} |" for r in rows if r["omnigraph"] != r["label"]] or ["| none | | | | | |"]
    lines += ["", "## Provenance", ""] + [f"- {k}: {v}" for k, v in meta.items()]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    from importlib.metadata import version

    omni = Omni(WORK)
    try:
        chosen, rejected = sample(omni.indexed)
        (args.out / "manifest.jsonl").write_text("".join(json.dumps(c) + "\n" for c in chosen), encoding="utf-8")
        (args.out / "rejected.jsonl").write_text("".join(json.dumps(c) + "\n" for c in rejected), encoding="utf-8")
        claims = {c["case"]: omni.learn(c) for c in chosen}
        rows = []
        for case in chosen:
            state, seconds = omni.apply(case, claims[case["case"]])
            rows.append({**case, "static": 0, "file_hash": int(file_changed(case)), "omnigraph": int(state == "stale"),
                         "omnigraph_state": state, "sync_seconds": round(seconds, 4)})
            print(case["case"], case["category"], state, f"{seconds:.2f}s", flush=True)
    finally:
        omni.service.close()
    (args.out / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    meta = {"deviation": "one OmniGraph environment per case instead of one shared environment: in the first attempt the "
                         "write-time contradiction check (NLI) flagged the 50 near-identical template claims against each other "
                         "and refused the commit before any outcome was measured; the manifest is unchanged",
            "omni_graph_version": version("omni-graph"),
            "mirror_heads": {repo: git(mirror_of(repo), "rev-parse", "HEAD").strip() for repo in REPO_ORDER}}
    (args.out / "report.md").write_text(report(rows, len(rejected), meta), encoding="utf-8")
    print((args.out / "report.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
