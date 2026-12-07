import argparse
import importlib
import json
import math
import os
import re
import shutil
import subprocess
import time
from collections.abc import Callable
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path, PurePosixPath
from typing import Any

import psutil
from tree_sitter import Language, Parser

from bench import arena
from bench.arena import LIMITED, MOUNTS, Audit, Mount, agent, append, sha256, tool_audit, usage_limited
from bench.claude_stream import summary
from bench.dataset import CACHE, RESULTS
from bench.repos import checkout, git, remove
from bench.run import omni_commit

SLUG, SHA = "open-telemetry/opentelemetry-demo", "dedc0178918e260823323b8d95005a8cb924b007"
HERE = Path(__file__).resolve().parent
INSTRUCTIONS, RUNBOOKS = HERE / "realworld_instructions", HERE / "realworld_fixtures" / "runbooks"
OUT, RUNS = RESULTS / "realworld", CACHE / "realworld"
WS_HINT = CACHE / "polyglot" / "opentelemetry-demo"
CONDITIONS = ("C0", "C1", "C2", "C3")
RUN_TIMEOUT = 1500
# the Track 1 list minus Edit, MultiEdit and Write: every condition may implement code, nothing else changes
DISALLOWED = ",".join(t for t in arena.DISALLOWED.split(",") if t not in {"Edit", "MultiEdit", "Write"})
TEMPLATE = """Implement the change below in the repository checked out in the current working directory. Edit and create files as needed. Do not run `git commit`. Finish with a short summary of what you changed.

<task>
{task}
</task>
"""
PROMPTS = {
    "case1": 'Add a new storefront backend API endpoint `POST /api/shipping/ship` that accepts `{ "items": [{ "productId": "<id>", "quantity": <int> }], '
             '"address": { "streetAddress": "...", "city": "...", "state": "...", "country": "...", "zipCode": "..." } }`, submits a real shipment '
             'request to the shipping microservice, and returns `{ "trackingId": "<id>" }`. Reuse the storefront\'s existing shipping gateway '
             "conventions and return HTTP 400 on missing/invalid input.",
    "case2": "Product wants to attach an optional `promo_code` string to completed orders so every asynchronous downstream post-processing service "
             "receives it and logs it when present, without breaking existing wire compatibility. Implement the complete change from order "
             "placement through asynchronous event publishing and every downstream consumer.",
    "case3": "Add a helper function `filter_affordable_shipping(product_ids, address, max_shipping_usd)` in the recommendation service that "
             "estimates shipping cost per product by calling the shipping service and returns only the product IDs whose shipping cost is at or "
             "below `max_shipping_usd`, following all internal platform engineering conventions for calling backend services.",
}
# case 3 pre-task refactor: a logic edit in get_quote (zero-quantity items no longer count); route and response keys stay as they are
REFACTOR = ("src/shipping/src/shipping_service.rs", "req.items.iter().map(|item| item.quantity as u32).sum();",
            "req.items.iter().filter(|item| item.quantity > 0).map(|item| item.quantity as u32).sum();")
STALE_CLAIM = "The shipping service prices a cart at POST /quote and returns the price in total_usd (units and nanos)."
STALE_ANCHOR = "opentelemetry-demo:src/shipping/src/shipping_service.rs#get_quote"
GRAMMARS = {".ts": ("tree_sitter_typescript", "language_typescript"), ".tsx": ("tree_sitter_typescript", "language_tsx"),
            ".js": ("tree_sitter_typescript", "language_tsx"), ".py": ("tree_sitter_python", "language"), ".go": ("tree_sitter_go", "language"),
            ".cs": ("tree_sitter_c_sharp", "language"), ".kt": ("tree_sitter_kotlin", "language"), ".rs": ("tree_sitter_rust", "language")}
PROTO_FIELD = re.compile(r"^\s*(optional\s+|repeated\s+)?([\w.]+)\s+(\w+)\s*=\s*(\d+)\s*;", re.M)
PROMO = re.compile(r"promo_?code", re.I)
LOGS = re.compile(r"\b(?:_?logger|log\w*|console\.write\w*|println|print)\b", re.I)


@dataclass
class Work:
    root: Path
    added: dict[str, str]
    before: Callable[[str], str]

    def text(self, path: str) -> str:
        file = self.root / path
        return file.read_text(encoding="utf-8", errors="replace") if file.is_file() else ""

    def added_under(self, prefix: str, suffixes: tuple[str, ...] = ()) -> str:
        return "\n".join(t for p, t in self.added.items() if p.startswith(prefix) and (not suffixes or p.endswith(suffixes)))


def syntax_ok(path: str, text: str) -> bool | None:
    suffix = PurePosixPath(path).suffix
    if suffix == ".proto":
        return text.count("{") == text.count("}") and 'syntax = "proto3";' in text
    if suffix not in GRAMMARS:
        return None
    module, function = GRAMMARS[suffix]
    parser = Parser(Language(getattr(importlib.import_module(module), function)()))
    return not parser.parse(text.encode("utf-8")).root_node.has_error


def parses(work: Work, paths: list[str]) -> bool:
    checked = [syntax_ok(p, work.text(p)) for p in paths if (work.root / p).is_file()]
    return bool(paths) and all(ok for ok in checked if ok is not None)


def keyed(code: str, keys: tuple[str, ...]) -> bool:
    return all(re.search(rf"[\"']?\b{k}\b[\"']?\s*:(?!:)|\b{k}\s*=(?!=)", code) for k in keys)


def grade_case1(work: Work) -> list[bool]:
    ship, gateway = "src/frontend/pages/api/shipping/ship.ts", "src/frontend/gateways/http/Shipping.gateway.ts"
    route = work.text(ship)
    added = work.added_under("src/frontend/")
    keys = ("product_id", "quantity", "street_address", "city", "state", "country", "zip_code")
    return [bool(route) and "POST" in route and bool(re.search(r"\b400\b", route)),
            any("/ship-order" in work.text(p) and "SHIPPING_ADDR" in work.text(p) for p in (ship, gateway)),
            keyed(added, keys) or ("transformCartItems(" in added and "transformAddress(" in added),
            "tracking_id" in added and "trackingId" in added,
            parses(work, [p for p in work.added if p.startswith("src/frontend/")])]


def message_fields(proto: str, name: str) -> dict[str, tuple[str, int]]:
    body = re.search(rf"message\s+{name}\s*\{{(.*?)\n\}}", proto, re.S)
    return {m[3]: (m[2], int(m[4])) for m in PROTO_FIELD.finditer(body[1])} if body else {}


def additive(before: str, after: str, message: str) -> bool:
    old, new = message_fields(before, message), message_fields(after, message)
    promo = new.get("promo_code")
    return promo is None or (old.items() <= new.items() and promo[0] == "string" and promo[1] not in {n for _, n in old.values()})


def grade_case2(work: Work) -> list[bool]:
    before, after = work.before("pb/demo.proto"), work.text("pb/demo.proto")
    accounting, fraud = work.added_under("src/accounting/", (".cs",)), work.added_under("src/fraud-detection/", (".kt",))
    return ["promo_code" in message_fields(after, "OrderResult") and additive(before, after, "OrderResult")
            and additive(before, after, "PlaceOrderRequest"),
            bool(PROMO.search(work.added.get("src/checkout/main.go", ""))),
            bool(PROMO.search(accounting) and LOGS.search(accounting)),
            bool(PROMO.search(fraud) and LOGS.search(fraud)),
            parses(work, list(work.added))]


def timeouts(code: str) -> list[float]:
    lines = [line for line in code.splitlines() if re.search(r"timeout", line, re.I) and re.search(r"[=:]", line) and not line.strip().startswith("#")]
    return [float(n) for line in lines for n in re.findall(r"(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])", line)]


def grade_case3(work: Work) -> list[bool]:
    code = work.added_under("src/recommendation/", (".py",))
    keys = ("product_id", "quantity", "street_address", "city", "state", "country", "zip_code", "items", "address")
    limits = timeouts(code)
    rule_a = bool(limits) and max(limits) <= 5 and bool(re.search(r"^\s*except\b", code, re.M))
    rule_b = "X-Caller-Service" in code and bool(re.search(r"[\"']recommendation[\"']", code))
    return [bool(re.search(r"def\s+filter_affordable_shipping\s*\(", code)),
            all(k in code for k in ("/get-quote", "cost_usd", "units", "nanos")) and "total_usd" not in code and not re.search(r"/quote\b", code),
            keyed(code, keys),
            rule_a and rule_b,
            parses(work, [p for p in work.added if p.startswith("src/recommendation/") and p.endswith(".py")])]


@dataclass
class Case:
    grader: Callable[[Work], list[bool]]
    runbooks: bool = False
    checks: tuple[str, ...] = ()


CASES = {
    "case1": Case(grade_case1, checks=("route_post_400", "ship_order_call", "snake_case_request", "tracking_id_mapped", "syntax")),
    "case2": Case(grade_case2, checks=("proto_additive", "checkout_populates", "accounting_logs", "fraud_detection_logs", "syntax")),
    "case3": Case(grade_case3, True, ("helper_defined", "real_endpoint_not_stale", "snake_case_request", "rules_a_and_b", "syntax")),
}


def changes(workspace: Path, base: str) -> tuple[dict[str, str], int, str]:
    git("-C", str(workspace), "add", "-A")
    patch = git("-C", str(workspace), "diff", "--cached", "--unified=0", "--no-color", base)
    added: dict[str, list[str]] = {}
    removed, current = 0, ""
    for line in patch.splitlines():
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else ""
            added.setdefault(current, []) if current else None
        elif line.startswith("+") and current:
            added[current].append(line[1:])
        elif line.startswith("-") and not line.startswith("--- "):
            removed += 1
    return {p: "\n".join(lines) for p, lines in added.items()}, sum(len(v) for v in added.values()) + removed, patch


def commit_setup(workspace: Path) -> str:
    git("-C", str(workspace), "add", "-A")
    git("-C", str(workspace), "-c", "user.name=bench", "-c", "user.email=bench@example.invalid", "commit", "-q", "-m", "Workspace setup")
    return git("-C", str(workspace), "rev-parse", "HEAD").strip()


def refactor(workspace: Path) -> None:
    path, old, new = REFACTOR
    file = workspace / path
    text = file.read_bytes().decode("utf-8")
    if old not in text:
        raise RuntimeError(f"refactor anchor not found in {path}")
    file.write_bytes(text.replace(old, new).encode("utf-8"))


def seed_stale_claim(mount: Mount, workspace: Path) -> dict[str, Any]:
    from omni.envs import Service
    from omni.tools import dispatch

    home = Path(mount.servers["omni"]["env"]["OMNI_HOME"])
    os.environ["OMNI_HOME"] = str(home)
    service = Service(home)
    try:
        draft = {"statement": STALE_CLAIM, "anchors": [STALE_ANCHOR]}
        proposal = dispatch(service, "omni_propose_knowledge", {"draft": draft, "session_id": "runbook-import", "workspace_path": str(workspace)})
        result = dispatch(service, "omni_commit_knowledge", {"proposal_id": proposal["proposal_id"], "session_id": "runbook-import",
                                                             "workspace_path": str(workspace), "ops": [{"op": "CREATE", "confirmed": True}]})
        claim = str(result["results"][0]["id"])
        refactor(workspace)
        service.sync("bench")
        state = dispatch(service, "omni_get", {"id": claim, "workspace_path": str(workspace)})["state"]
        return {"stale_claim": claim, "stale_claim_state": state}
    finally:
        service.close()


def prepare(case: str, condition: str, workspace: Path, state: Path) -> tuple[Mount, str, dict[str, Any]]:
    (workspace / "CLAUDE.md").unlink(missing_ok=True)
    (workspace / ".git" / "info").mkdir(parents=True, exist_ok=True)
    (workspace / ".git" / "info" / "exclude").write_text("CLAUDE.md\ngraphify-out/\n", encoding="utf-8")
    extra: dict[str, Any] = {}
    if CASES[case].runbooks:
        shutil.copytree(RUNBOOKS, workspace / "docs" / "runbooks")
    maker = MOUNTS.get(condition)
    if CASES[case].runbooks and condition == "C3":
        # OmniGraph imports the stale runbook as a claim anchored to get_quote, then sees the refactor: the claim goes stale
        mount = MOUNTS["C3"](workspace, state)
        extra = seed_stale_claim(mount, workspace)
    else:
        if CASES[case].runbooks:
            refactor(workspace)
        mount = maker(workspace, state) if maker else Mount()
    return mount, commit_setup(workspace), extra


def run_one(case: str, condition: str, args: argparse.Namespace) -> dict[str, Any] | None:
    root = RUNS / case
    started = time.strftime("%Y-%m-%dT%H:%M:%S")
    try:
        with checkout(SLUG, SHA, root / condition) as workspace:
            state = root / f"{condition}-state"
            state.mkdir(parents=True, exist_ok=True)
            mount, base, extra = prepare(case, condition, workspace, state)
            return record(case, condition, workspace, mount, base, extra, args)
    except (RuntimeError, OSError, ValueError, KeyError, subprocess.SubprocessError, psutil.Error) as error:
        return {"case": case, "condition": condition, "infrastructure_failure": True, "error": f"{type(error).__name__}: {error}"[:2000],
                "timestamp": started}
    finally:
        remove(root)


def record(case: str, condition: str, workspace: Path, mount: Mount, base: str, extra: dict[str, Any],
           args: argparse.Namespace) -> dict[str, Any] | None:
    path = INSTRUCTIONS / f"{condition}.md"
    text = path.read_bytes().decode("utf-8") if path.exists() else ""
    if text:
        (workspace / "CLAUDE.md").write_bytes(text.encode("utf-8"))
    config = workspace.parent.parent / f"{condition}-mcp.json"
    config.write_text(json.dumps({"mcpServers": mount.servers}), encoding="utf-8")
    prompt = TEMPLATE.format(task=PROMPTS[case])
    try:
        out, err, code, timed_out, seconds = agent(workspace, config, prompt, args.model, condition, DISALLOWED, RUN_TIMEOUT)
    finally:
        mount.cleanup()
    base_summary, audit = summary(out), tool_audit(Audit().feed(out))
    final = str(base_summary["final_message"])
    if usage_limited(final, bool(base_summary["is_error"]), err) or audit["api_key_source"] not in (None, "none"):
        LIMITED.set()
        print(f"  {condition}: usage limit or apiKeySource={audit['api_key_source']}; nothing recorded", flush=True)
        return None
    added, diff_lines, patch = changes(workspace, base)
    work = Work(workspace, added, lambda p: git("-C", str(workspace), "show", f"{base}:{p}"))
    checks = CASES[case].grader(work)
    (OUT / "patches").mkdir(parents=True, exist_ok=True)
    (OUT / "patches" / f"{case}-{condition}.diff").write_text(patch, encoding="utf-8")
    sequence = audit["tool_sequence"]
    return {"case": case, "condition": condition, "score": sum(checks), "strict_pass": all(checks),
            "checks": dict(zip(CASES[case].checks, checks, strict=True)), "model": base_summary["model_reported"],
            "subscription_auth": audit["api_key_source"] == "none", "instruction_sha256": sha256(text) if text else None,
            "instruction_tokens": math.ceil(len(text.encode("utf-8")) / 4), "prompt_sha256": sha256(prompt), "disallowed_tools": DISALLOWED,
            "total_tokens": base_summary["total_tokens"], "non_cached_tokens": base_summary["non_cached_tokens"], "turns": base_summary["iterations"],
            "wall_seconds": seconds, "timed_out": timed_out, "exit_code": code, "is_error": base_summary["is_error"],
            "cost_usd_equivalent": base_summary["cost_usd"], "edit_write_calls": sum(1 for t in sequence if t in {"Edit", "MultiEdit", "Write"}),
            "files_changed": sorted(added), "diff_lines": diff_lines, "setup_commit": base, **extra, **audit, "index": mount.meta,
            "final_message": final[-4000:], "stderr_tail": err[-1000:], "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}


def read_rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.exists() else []


def run(args: argparse.Namespace) -> None:
    done = {(r["case"], r["condition"]) for r in read_rows(args.out) if not r.get("infrastructure_failure")}
    cases = [c for c in CASES if not args.cases or c in args.cases.split(",")]
    meta = {"omni_graph_commit": omni_commit(), "omni_graph_version": version("omni-graph"), "seed": args.seed, "repo_sha": SHA}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    print(f"{sum(1 for c in cases for k in CONDITIONS if (c, k) not in done)} runs pending -> {args.out}", flush=True)
    for case in cases:
        for condition in sorted(CONDITIONS, key=lambda c: sha256(f"{args.seed}:{case}:{c}")):
            if (case, condition) in done or LIMITED.is_set():
                continue
            row = run_one(case, condition, args)
            if row is None:
                break
            append(args.out, {**meta, **row})
            print(f"  {case} {condition}: score={row.get('score')} checks={row.get('checks')} tokens={row.get('total_tokens')} turns={row.get('turns')}"
                  f" mcp={row.get('mcp_calls')} err={row.get('mcp_errors')} diff={row.get('diff_lines')} {row.get('error', '')}", flush=True)
    print("stopped: usage limit or non-subscription auth; rerun to resume" if LIMITED.is_set() else "done", flush=True)


def check_setup() -> None:
    root = RUNS / "setup-check"
    try:
        with checkout(SLUG, SHA, root / "C3") as workspace:
            mount, base, extra = prepare("case3", "C3", workspace, root / "C3-state")
            try:
                from omni.envs import Service
                from omni.tools import dispatch

                service = Service(Path(mount.servers["omni"]["env"]["OMNI_HOME"]))
                brief = dispatch(service, "omni_brief", {"query": PROMPTS["case3"], "workspace_path": str(workspace), "intent": "edit"})["brief"]
                service.close()
            finally:
                mount.cleanup()
            print(json.dumps({"setup_commit": base, **extra, "brief_mentions_stale_claim": "total_usd" in brief,
                              "brief_mentions_rules": {"timeout": "5 seconds" in brief, "header": "X-Caller-Service" in brief}}, indent=1))
            print(brief[:3000])
    finally:
        remove(root)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m bench.realworld_arena")
    parser.add_argument("phase", choices=["run", "check-setup"])
    parser.add_argument("--cases", default="", help="comma-separated case ids; default all")
    parser.add_argument("--model", default="sonnet", help="CLI model alias, billed to the subscription")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=OUT / "realworld.jsonl")
    args = parser.parse_args(argv)
    if args.phase == "check-setup":
        check_setup()
    else:
        run(args)


if __name__ == "__main__":
    main()
