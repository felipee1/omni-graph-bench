import json
from pathlib import Path
from typing import Any

from bench.dataset import RESULTS

OUT = RESULTS / "trust_probe"
# before: the committed Track 1 and Phase 2 rows (same-shape directive, OmniGraph v1.3 / v1.3.1); after: trust-first directive, v1.3.2
RUNS = [("django__django-13158", RESULTS / "arena" / "swe_lite_track1.jsonl", OUT / "swe_lite.jsonl"),
        ("T2", RESULTS / "polyglot" / "phase2.jsonl", OUT / "polyglot.jsonl"),
        ("T3", RESULTS / "polyglot" / "phase2.jsonl", OUT / "polyglot.jsonl")]
CONDITIONS = ("C0", "C1", "C2", "C3")


def row(path: Path, task: str, condition: str) -> dict[str, Any] | None:
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    rows = [json.loads(line) for line in lines if line.strip()]
    found = [r for r in rows if (r.get("instance_id") or r.get("task_id")) == task and r["condition"] == condition
             and not r.get("infrastructure_failure")]
    return found[-1] if found else None


def accuracy(r: dict[str, Any]) -> str:
    if "file_acc@5" in r:
        return f"File@5 {r['file_acc@5']:.0f}, Func@5 {r['func_acc@5']:.0f}"
    return (f"svc {r['service_f1']:.2f}, file {r['file_f1']:.2f}, func {r['func_f1']:.2f}, "
            f"{'complete' if r['complete_impact'] else 'incomplete'}")


def cells(r: dict[str, Any] | None, label: str) -> list[str]:
    if r is None:
        return [label, *["-"] * 8]
    return [label, f"{r['total_tokens']:,}", f"{r['non_cached_tokens']:,}", str(r["turns"]), str(r["mcp_calls"]),
            str(r["grep_glob_calls"]), f"{r['read_calls']} ({r['whole_file_reads']})", accuracy(r), " > ".join(r["tool_sequence"])]


def report() -> str:
    out = ["# Trust-first probe: before (committed rows) vs after (trust-first directive, OmniGraph v1.3.2)", "",
           "| task | cond | run | total tokens | non-cached | turns | MCP | Grep/Glob | Reads (whole) | accuracy | tool sequence |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for task, before, after in RUNS:
        for condition in CONDITIONS:
            for label, path in (("before", before), ("after", after)):
                out.append("| " + " | ".join([task, condition, *cells(row(path, task, condition), label)]) + " |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    text = report()
    (OUT / "report.md").write_text(text, encoding="utf-8")
    print(text)
