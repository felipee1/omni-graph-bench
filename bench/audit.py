import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from typing import Any

from tokenizers import Tokenizer

from bench.dataset import RESULTS, load, official_gold, parse_patch, raw_rows, read_gold
from bench.drivers import DRIVERS
from bench.drivers.dense import models_dir
from bench.drivers.omnigraph import QUERY_MAX_CHARS
from bench.metrics import percentile
from bench.repos import REPOS, git, slug

Rows = dict[str, list[dict[str, Any]]]


def tree(repo: str, sha: str) -> set[str]:
    return set(git("-C", str(REPOS / f"{slug(repo)}.git"), "ls-tree", "-r", "--name-only", sha).splitlines())


def verdict(name: str, problems: list[str]) -> bool:
    print(f"\n== {name}: {'PASS' if not problems else 'FAIL'}")
    for problem in problems:
        print("   !", problem)
    return not problems


def gold_check(items: list[Any], out: Path) -> bool:
    patch_gold = read_gold(out / "gold.jsonl")
    problems = []
    for item in items:
        official, derived = official_gold(item), patch_gold.get(item.instance_id)
        print(f"   {item.instance_id}\n     official: {official.functions}\n     patch:    {derived.functions if derived else None}")
        if derived is None:
            problems.append(f"{item.instance_id}: no patch gold")
            continue
        if set(official.files) - set(derived.files):
            problems.append(f"{item.instance_id}: official files missing from patch gold {set(official.files) - set(derived.files)}")
        if set(official.functions) != set(derived.functions):
            print(f"     FLAG function disagreement: only official {set(official.functions) - set(derived.functions)},"
                  f" only patch {set(derived.functions) - set(official.functions)}")
    return verdict("1 gold-truth spot check", problems)


def bad_path(path: str, files: set[str]) -> str | None:
    if "\\" in path or path.startswith(("/", "./")) or ":" in path or PurePosixPath(path).as_posix() != path:
        return "not normalized"
    return None if path in files else "not in repo tree at base_commit"


def path_check(rows: Rows, trees: dict[tuple[str, str], set[str]]) -> bool:
    problems = []
    for driver, found in rows.items():
        for row in found:
            files = trees[(row["repo"], row["base_commit"])]
            for path in row["files"] + [s.split(":")[0] for s in row["symbols"]]:
                if reason := bad_path(path, files):
                    problems.append(f"{driver} {row['instance_id']}: {path!r} {reason}")
    return verdict("2 path normalization", problems[:30])


def health_check(rows: Rows) -> bool:
    problems = []
    for driver, found in rows.items():
        for row in found:
            index, extra, tag = row.get("index") or {}, row.get("query_extra") or {}, f"{driver} {row['instance_id']}"
            if row.get("error"):
                problems.append(f"{tag}: error {row['error'][:200]}")
            if not index.get("units"):
                problems.append(f"{tag}: index reported 0 units ({index.get('files')} files)")
            if not row["files"] or not row["symbols"]:
                problems.append(f"{tag}: empty predictions files={len(row['files'])} symbols={len(row['symbols'])}")
            if driver == "codebase_memory":
                print(f"   cbm {row['instance_id']}: rows={extra.get('rows')} mode={extra.get('search_mode')}")
            if driver.startswith("omnigraph"):
                print(f"   {driver} {row['instance_id']}: items={extra.get('items')} tokens={extra.get('brief_tokens')}"
                      f" missing_vectors={index.get('extra', {}).get('chunks_missing_vectors')}")
    return verdict("3 baseline health", problems)


def length_check(items: list[Any], rows: Rows) -> bool:
    counter = Tokenizer.from_file(str(models_dir() / "bge-small-en-v1.5" / "tokenizer.json"))
    problems = []
    for item in items:
        chars = len(item.problem_statement)
        print(f"   {item.instance_id}: {chars} chars, {len(counter.encode(item.problem_statement).ids)} BGE tokens")
        for driver in ("omnigraph_brief", "omnigraph_search"):
            for row in rows.get(driver, []):
                flag = row["query_extra"].get("query_truncated")
                if row["instance_id"] == item.instance_id and flag != (chars > QUERY_MAX_CHARS):
                    problems.append(f"{driver} {item.instance_id}: query_truncated={flag} but {chars} chars")
    return verdict("5 query length", problems)


def leakage_check(items: list[Any], rows: Rows, dataset: str, trees: dict[tuple[str, str], set[str]]) -> bool:
    raw = {r["instance_id"]: r for r in raw_rows(dataset)}
    gold = read_gold(RESULTS / dataset / "gold.jsonl")
    problems = []
    for item in items:
        tests = parse_patch(raw[item.instance_id].get("test_patch") or "")
        test_paths = {t.path for t in tests}
        created = {t.new_path for t in tests if t.old_path is None and t.new_path}
        golds = set(official_gold(item).files) | set(gold[item.instance_id].files if item.instance_id in gold else [])
        if golds & test_paths:
            problems.append(f"{item.instance_id}: test_patch file in gold {golds & test_paths}")
        if created & trees[(item.repo, item.base_commit)]:
            problems.append(f"{item.instance_id}: files created by test_patch exist at base_commit {created}")
        for driver, found in rows.items():
            for row in (r for r in found if r["instance_id"] == item.instance_id):
                if row.get("checkout_head") != item.base_commit or row.get("checkout_refs"):
                    problems.append(f"{driver} {item.instance_id}: head={row.get('checkout_head')} refs={row.get('checkout_refs')}")
                if created & set(row["files"]):
                    problems.append(f"{driver} {item.instance_id}: predicted test_patch-created file")
    print(f"   checked {sum(len(v) for v in rows.values())} rows: HEAD == base_commit, zero refs, test_patch isolation")
    return verdict("6 leakage", problems)


def resume_check(out: Path, drivers: list[str], wanted: set[str]) -> bool:
    problems = []
    for driver in drivers:
        path = out / f"{driver}.jsonl"
        ids = [json.loads(line)["instance_id"] for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        counts = Counter(i for i in ids if i in wanted)
        dupes = {i: c for i, c in counts.items() if c > 1}
        print(f"   {driver}: {len(counts)}/{len(wanted)} instances, {len(ids)} rows")
        if dupes or len(counts) != len(wanted):
            problems.append(f"{driver}: duplicates {dupes}, missing {wanted - set(counts)}")
    return verdict("7 resume / duplicates", problems)


def timing(rows: Rows) -> None:
    print("\n== 8 timing per (repo, commit)")
    print(f"   {'driver':18} {'repo@commit':34} {'files':>6} {'units':>7} {'index_s':>8} {'peak_MB':>8} {'query_ms':>9}")
    for driver, found in rows.items():
        groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in found:
            groups[f"{row['repo']}@{row['base_commit'][:8]}"].append(row)
        for key, members in sorted(groups.items()):
            index = members[0].get("index") or {}
            latency = percentile([r["latency_ms"] for r in members if r.get("latency_ms") is not None], 50)
            print(f"   {driver:18} {key:34} {index.get('files', 0):>6} {index.get('units', 0):>7}"
                  f" {index.get('seconds', 0):>8.1f} {index.get('peak_rss_mb', 0):>8.0f} {latency:>9.0f}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m bench.audit")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--instances", required=True)
    parser.add_argument("--drivers", default=",".join(DRIVERS))
    args = parser.parse_args()
    wanted = set(args.instances.split(","))
    drivers = args.drivers.split(",")
    items = [i for i in load(args.dataset) if i.instance_id in wanted]
    out = RESULTS / args.dataset
    rows: Rows = {}
    for driver in drivers:
        path = out / f"{driver}.jsonl"
        found = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        rows[driver] = [r for r in found if r["instance_id"] in wanted]
    trees = {(i.repo, i.base_commit): tree(i.repo, i.base_commit) for i in items}
    results = [gold_check(items, out), path_check(rows, trees), health_check(rows), length_check(items, rows),
               leakage_check(items, rows, args.dataset, trees), resume_check(out, drivers, wanted)]
    timing(rows)
    print(f"\nAUDIT: {sum(results)}/{len(results)} automated checks passed (4 dense perf and 8 timing are read from the table)")
    raise SystemExit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
