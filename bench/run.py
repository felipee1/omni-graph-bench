import argparse
import json
import os
import platform
import subprocess
import sys
import time
from collections import defaultdict
from importlib.metadata import version
from pathlib import Path
from typing import Any

from bench.dataset import RESULTS, ROOT, Gold, Instance, gold_from_patch, load, official_gold, read_gold, sample, write_gold
from bench.drivers import DRIVERS
from bench.metrics import evaluate, percentile, predicted
from bench.repos import blob_reader, checkout, git, mirror, slug
from bench.stats import analyse
from bench.worker import Worker

OMNI_SOURCE = ROOT.parent / "omni-graph-v2"


def arguments(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="python -m bench.run")
    parser.add_argument("--dataset", choices=["swe_lite", "loc_bench"], required=True)
    parser.add_argument("--drivers", default=",".join(DRIVERS))
    parser.add_argument("--limit", type=int)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--instances", default="", help="comma-separated instance_ids to run instead of sampling")
    parser.add_argument("--exclude", type=Path, help="file of instance_ids (one per line) left out before sampling (the dev split)")
    parser.add_argument("--timeout-index", type=float, default=600)
    parser.add_argument("--timeout-query", type=float, default=60)
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--report", action="store_true", help="score existing results instead of running")
    parser.add_argument("--gold", choices=["official", "patch"], default="official",
                        help="official: dataset edit_functions as LocAgent scores them; patch: our Tree-sitter diff gold")
    args = parser.parse_args(argv)
    args.drivers = [d.strip() for d in args.drivers.split(",") if d.strip()]
    unknown = set(args.drivers) - set(DRIVERS)
    if unknown:
        parser.error(f"unknown drivers: {', '.join(sorted(unknown))}")
    return args


def omni_commit() -> str:
    done = subprocess.run(["git", "-C", str(OMNI_SOURCE), "rev-parse", "HEAD"], capture_output=True, text=True,
                          timeout=30, check=False)
    return done.stdout.strip() or "unknown"


def read_rows(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def completed(path: Path) -> set[str]:
    return {r["instance_id"] for r in read_rows(path)}


def append(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as out:
        out.write(json.dumps(row) + "\n")


class Runner:
    def __init__(self, args: argparse.Namespace, revision: str) -> None:
        self.args = args
        self.out = RESULTS / args.dataset
        self.meta = {"dataset_revision": revision, "omni_graph_commit": omni_commit(),
                     "omni_graph_version": version("omni-graph")}
        self.checkout: dict[str, Any] = {}
        self.indexed: set[tuple[str, str]] = set()

    def start(self, name: str, repo_dir: Path, key: str, use_cache: bool) -> tuple[Worker, dict[str, Any] | None, str | None]:
        worker = Worker(name, self.out / "logs" / f"{name}.log")
        request = {"op": "index", "repo_dir": str(repo_dir), "cache_key": key, "use_cache": use_cache}
        try:
            return worker, worker.call(request, self.args.timeout_index), None
        except (TimeoutError, RuntimeError) as error:
            worker.kill()
            return worker, None, f"index: {error}"

    def query(self, worker: Worker, item: Instance, variant: str) -> tuple[dict[str, Any] | None, str | None]:
        request = {"op": "query", "text": item.problem_statement, "top_k": self.args.top_k, "variant": variant}
        try:
            return worker.call(request, self.args.timeout_query), None
        except (TimeoutError, RuntimeError) as error:
            return None, f"query: {error}"

    def row(self, driver: str, item: Instance, stats: dict[str, Any] | None, result: dict[str, Any] | None,
            error: str | None, use_cache: bool) -> dict[str, Any]:
        return {"instance_id": item.instance_id, "driver": driver, "repo": item.repo, "base_commit": item.base_commit,
                "files": (result or {}).get("files", []), "symbols": (result or {}).get("symbols", []),
                "latency_ms": (result or {}).get("latency_ms"), "query_llm_tokens": (result or {}).get("llm_tokens", 0),
                "query_extra": (result or {}).get("extra", {}), "index": stats, "error": error, "cold_uncached": not use_cache,
                **self.meta, **self.checkout, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}

    def use_cache(self, drivers: list[str], repo: str) -> bool:
        # the first indexed commit of each repo (per driver, per results folder) is a true uncached cold build
        return os.environ.get("BENCH_EMBED_CACHE") != "off" and all((d, repo) in self.indexed for d in drivers)

    def drive(self, name: str, pending: dict[str, list[Instance]], repo_dir: Path) -> None:
        first = next(iter(pending.values()))[0]
        key, use_cache = f"{slug(first.repo)}@{first.base_commit[:12]}", self.use_cache(list(pending), first.repo)
        worker, stats, error = self.start(name, repo_dir, key, use_cache)
        for driver, items in pending.items():
            for item in items:
                result, query_error = self.query(worker, item, driver) if stats else (None, error)
                append(self.out / f"{driver}.jsonl", self.row(driver, item, stats, result, query_error, use_cache))
                if stats and query_error and worker.proc.poll() is not None:
                    worker, restarted, restart_error = self.start(name, repo_dir, key, True)
                    if restarted is None:
                        stats, error = None, restart_error
            self.indexed.add((driver, first.repo))
        worker.close()

    def plan(self, pending: dict[str, list[Instance]]) -> list[tuple[str, dict[str, list[Instance]]]]:
        # one OmniGraph index serves both modes; search runs first because omni_brief logs retrievals into the DB
        shared: dict[str, list[Instance]] = {d: pending[d] for d in ("omnigraph_search", "omnigraph_brief") if d in pending}
        solo = [(d, {d: items}) for d, items in pending.items() if d not in shared]
        return solo + ([("omnigraph", shared)] if shared else [])

    def group(self, members: list[Instance], pending: dict[str, list[Instance]]) -> None:
        first = members[0]
        source = mirror(first.repo, first.base_commit)
        known = read_gold(self.out / "gold.jsonl")
        for item in members:
            if item.instance_id not in known:
                files, entities = gold_from_patch(item.patch, blob_reader(source, item.base_commit))
                write_gold(self.out / "gold.jsonl", item.instance_id, files, entities)
        if not pending:
            return
        with checkout(first.repo, first.base_commit) as repo_dir:
            refs = git("-C", str(repo_dir), "for-each-ref", "--format=%(refname)").split()
            self.checkout = {"checkout_head": git("-C", str(repo_dir), "rev-parse", "HEAD").strip(), "checkout_refs": refs}
            for name, work in self.plan(pending):
                print(f"  {name}: {sum(len(v) for v in work.values())} queries", flush=True)
                self.drive(name, work, repo_dir)

    def run(self, instances: list[Instance]) -> None:
        groups: dict[tuple[str, str], list[Instance]] = defaultdict(list)
        for item in instances:
            groups[(item.repo, item.base_commit)].append(item)
        done = {d: completed(self.out / f"{d}.jsonl") for d in self.args.drivers}
        self.indexed = {(d, r["repo"]) for d in DRIVERS for r in read_rows(self.out / f"{d}.jsonl") if r.get("index")}
        known = read_gold(self.out / "gold.jsonl")
        for number, ((repo, sha), members) in enumerate(sorted(groups.items()), 1):
            pending = {d: [i for i in members if i.instance_id not in done[d]] for d in self.args.drivers}
            pending = {d: items for d, items in pending.items() if items}
            if not pending and all(i.instance_id in known for i in members):
                continue
            print(f"[{number}/{len(groups)}] {repo}@{sha[:12]} ({len(members)} instances)", flush=True)
            try:
                self.group(members, pending)
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
                append(self.out / "infra_errors.jsonl", {"repo": repo, "base_commit": sha, "error": str(error)[:1000],
                                                         "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")})
                print(f"  infra error, skipped: {error}", flush=True)


def efficiency(rows: list[dict[str, Any]]) -> dict[str, Any]:
    indexes = {(r["repo"], r["base_commit"]): r["index"] for r in rows if r.get("index")}
    seconds = [i["seconds"] for i in indexes.values()]
    peaks = [i["peak_rss_mb"] for i in indexes.values()]
    latencies = [r["latency_ms"] for r in rows if r.get("latency_ms") is not None]
    return {"index_s_median": round(percentile(seconds, 50), 2), "index_s_total": round(sum(seconds), 1),
            "peak_ram_mb_median": round(percentile(peaks, 50), 1), "peak_ram_mb_max": max(peaks, default=0),
            "query_ms_p50": round(percentile(latencies, 50), 1), "query_ms_p95": round(percentile(latencies, 95), 1),
            "query_ms_p99": round(percentile(latencies, 99), 1),
            "indexing_llm_tokens": sum(i.get("llm_tokens", 0) for i in indexes.values()),
            "query_llm_tokens": sum(r.get("query_llm_tokens", 0) for r in rows),
            "errors": sum(1 for r in rows if r.get("error")), "rows": len(rows)}


def report(args: argparse.Namespace, instances: list[Instance]) -> dict[str, Any]:
    out = RESULTS / args.dataset
    golds: dict[str, Gold] = ({i.instance_id: official_gold(i) for i in instances} if args.gold == "official"
                              else read_gold(out / "gold.jsonl"))
    wanted = {i.instance_id for i in instances}
    summary: dict[str, Any] = {"dataset": args.dataset, "gold": args.gold, "drivers": {}}
    for driver in args.drivers:
        path = out / f"{driver}.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        rows = [r for r in rows if r["instance_id"] in wanted]
        pairs = [(predicted(r["files"], r["symbols"]), golds[r["instance_id"]]) for r in rows if r["instance_id"] in golds]
        summary["drivers"][driver] = {"accuracy": evaluate(pairs), "efficiency": efficiency(rows)}
    target = out / f"summary_{args.gold}.json"
    target.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    text, found = analyse({d: read_rows(out / f"{d}.jsonl") for d in args.drivers},
                          {iid: gold for iid, gold in golds.items() if iid in wanted})
    (out / f"stats_{args.gold}.md").write_text(text, encoding="utf-8")
    (out / f"stats_{args.gold}.json").write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(text)
    return summary


def main(argv: list[str] | None = None) -> None:
    args = arguments(argv)
    from bench.dataset import revision

    chosen = {i for i in args.instances.split(",") if i}
    excluded = set(args.exclude.read_text(encoding="utf-8").split()) if args.exclude else set()
    instances = sample([i for i in load(args.dataset) if (not chosen or i.instance_id in chosen) and i.instance_id not in excluded],
                       args.limit, args.seed)
    if args.report:
        report(args, instances)
        return
    runner = Runner(args, revision(args.dataset))
    append(RESULTS / args.dataset / "runs.jsonl", {"argv": sys.argv[1:], "instances": len(instances),
                                                    "python": sys.version.split()[0], "platform": platform.platform(),
                                                    **runner.meta, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")})
    runner.run(instances)


if __name__ == "__main__":
    main()
