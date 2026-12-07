import argparse
import json
import math
import os
import re
import sqlite3
import statistics
import subprocess
import time
from collections import Counter, defaultdict
from importlib.metadata import version
from pathlib import Path
from typing import Any

import psutil

from bench.arena import (
    LIMITED,
    MOUNTS,
    Audit,
    Mount,
    agent,
    agent_settings,
    answer,
    append,
    mount_cbm,
    mount_graphify,
    mount_omni,
    relative,
    sha256,
    tool_audit,
    usage_limited,
    workspace_changes,
)
from bench.claude_stream import summary
from bench.dataset import CACHE, RESULTS, normalize_path
from bench.drivers.codebase_memory import binary as cbm_binary
from bench.drivers.codebase_memory import isolated_env
from bench.repos import checkout, git, remove
from bench.run import omni_commit

REPO = "https://github.com/open-telemetry/opentelemetry-demo"
TAG, SHA = "3.1.0", "dedc0178918e260823323b8d95005a8cb924b007"
ROOT = CACHE / "polyglot"
WS = ROOT / "opentelemetry-demo"
STATE = ROOT / "state"
INDEX = ROOT / "index.json"
BEFORE = ROOT / "index_v1.3.json"
OMNI_LABEL = "OmniGraph v1.3.1 (7b4946b)"
OUT = RESULTS / "polyglot"
MOUNTERS = {"C3": mount_omni, "C1": mount_cbm, "C2": mount_graphify}
LANGS = {".go": "Go", ".java": "Java", ".kt": "Kotlin", ".cs": "C#", ".cpp": "C++", ".h": "C++", ".rs": "Rust", ".py": "Python",
         ".ts": "TS/JS", ".tsx": "TS/JS", ".js": "TS/JS", ".ex": "Elixir", ".exs": "Elixir", ".rb": "Ruby", ".php": "PHP",
         ".proto": "proto"}
CBM_SYMBOLS = {"Function", "Method", "Class", "Struct", "Interface", "Type", "Enum"}
FUZZY = {"SIMILAR_TO", "SEMANTICALLY_RELATED"}
GENERATED = ("_pb2", "genproto/", "/protos/", ".pb.", "/build/generated/")
# reference consumers from `git grep` of the call sites (generated stubs, docs, dashboards and the RN app excluded)
IMPACT_TRUTH = {
    "grpc:oteldemo.CartService/GetCart": ("cart (C#)", ["checkout (Go) main.go:528", "frontend (TS) gateways/rpc/Cart.gateway.ts:14"]),
    "grpc:oteldemo.ProductCatalogService/GetProduct": ("product-catalog (Go)",
                                                       ["checkout (Go) main.go:546", "frontend (TS) gateways/rpc/ProductCatalog.gateway.ts:19"]),
    "http:POST:/get-quote": ("shipping (Rust) shipping_service.rs:20", ["checkout (Go) main.go:494", "frontend (TS) gateways/http/Shipping.gateway.ts:31"]),
    "kafka:orders": ("checkout (Go) main.go:671 via kafka/producer.go:14", ["accounting (C#) Consumer.cs:46",
                                                                             "fraud-detection (Kotlin) main.kt:55"]),
}
IMPACT_SYMBOLS = {"grpc:oteldemo.CartService/GetCart": "opentelemetry-demo:src/cart/src/services/CartService.cs#CartService.GetCart",
                  "grpc:oteldemo.ProductCatalogService/GetProduct": "opentelemetry-demo:src/product-catalog/main.go#productCatalog.GetProduct"}


def clone() -> Path:
    if not (WS / ".git").exists():
        WS.mkdir(parents=True, exist_ok=True)
        git("init", "-q", cwd=WS)
        git("remote", "add", "origin", REPO, cwd=WS)
    if git("rev-parse", "HEAD", cwd=WS).strip() != SHA:
        git("fetch", "-q", "--depth", "1", "origin", SHA, cwd=WS)
        git("checkout", "-q", SHA, cwd=WS)
    return WS


def index_all(only: list[str]) -> dict[str, Any]:
    # omni first: graphify writes graphify-out/ into the checkout, which the other indexers must not see
    clone()
    found: dict[str, Any] = {"repo": REPO, "tag": TAG, "sha": SHA, "llm_tokens": 0}
    if only and INDEX.exists():
        found = json.loads(INDEX.read_text(encoding="utf-8"))
    for condition, mounter in MOUNTERS.items():
        if only and condition not in only:
            continue
        state = STATE / condition
        state.mkdir(parents=True, exist_ok=True)
        mount = mounter(WS, state)
        found[condition] = {"servers": mount.servers, "meta": mount.meta}
        print(f"{condition}: indexed in {mount.meta.get('index_seconds')} s, peak {mount.meta.get('index_peak_mb')} MB", flush=True)
    INDEX.write_text(json.dumps(found, indent=1), encoding="utf-8")
    return found


def service(path: str | None) -> str | None:
    parts = (path or "").replace("\\", "/").removeprefix("./").split("/")
    if parts[0] == "src" and len(parts) > 2:
        return parts[1]
    return "pb" if parts[0] == "pb" else None


def generated(*paths: str | None) -> bool:
    return any(g in (p or "") for p in paths for g in GENERATED)


def language(path: str) -> str | None:
    return LANGS.get(Path(path).suffix.lower())


def services() -> dict[str, str]:
    files = git("ls-files", "src", cwd=WS).splitlines()
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    for f in files:
        svc, lang = service(f), language(f)
        if svc and lang and not any(g in f for g in GENERATED):
            counts[svc][lang] += 1
    return {svc: c.most_common(1)[0][0] for svc, c in sorted(counts.items())}


def omni_db(index: Path = INDEX) -> Path:
    home = json.loads(index.read_text(encoding="utf-8"))["C3"]["servers"]["omni"]["env"]["OMNI_HOME"]
    return Path(home) / "envs" / "bench" / "omni.db"


def omni_path(key: str) -> str:
    return key.split(":", 1)[1].split("#")[0] if ":" in key else ""


def audit_omni(index: Path = INDEX) -> dict[str, Any]:
    db = sqlite3.connect(omni_db(index))
    symbols = Counter(service(omni_path(k)) for (k,) in db.execute("SELECT canonical_key FROM nodes WHERE kind='symbol'"))
    langs = Counter(language(omni_path(k)) for (k,) in db.execute("SELECT canonical_key FROM nodes WHERE kind='symbol'"))
    contracts = Counter(s for (s,) in db.execute("SELECT subtype FROM nodes WHERE kind='contract'"))
    rows = db.execute("""SELECT e.predicate, s.canonical_key, d.canonical_key FROM edges e JOIN nodes s ON s.id = e.src
                         JOIN nodes d ON d.id = e.dst WHERE d.kind = 'contract' AND e.state = 'active'""").fetchall()
    sides: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for predicate, src, contract in rows:
        if predicate in ("exposes", "produces", "consumes"):
            sides[contract]["consumes" if predicate == "consumes" else "exposes"].add(f"{service(omni_path(src)) or omni_path(src).split('/')[0]}:{omni_path(src)}")
    code = db.execute("""SELECT e.predicate, s.canonical_key, d.canonical_key FROM edges e JOIN nodes s ON s.id = e.src
                         JOIN nodes d ON d.id = e.dst WHERE e.predicate IN ('calls', 'imports', 'inherits') AND e.state = 'active'""").fetchall()
    cross = Counter((p, service(omni_path(a)), service(omni_path(b))) for p, a, b in code
                    if service(omni_path(a)) and service(omni_path(b)) and service(omni_path(a)) != service(omni_path(b)))
    return {"symbols": symbols, "langs": langs, "contracts": contracts, "sides": sides, "code_cross": cross}


def cbm(tool: str, args: dict[str, Any]) -> dict[str, Any]:
    env = isolated_env(STATE / "C1")
    project = "C-Users-felipe-omni-graph-bench-.cache-polyglot-opentelemetry-demo"
    found: dict[str, Any] = {}
    cursor: str | None = None
    while True:
        page_args = {"project": project, "format": "json", **args, **({"cursor": cursor} if cursor else {})}
        done = subprocess.run([str(cbm_binary()), "cli", "--quiet", tool, json.dumps(page_args)],
                              env=env, capture_output=True, text=True, encoding="utf-8", timeout=600, check=True)
        page: dict[str, Any] = json.loads(done.stdout)
        found = {**page, "rows": found.get("rows", []) + page.get("rows", [])}
        cursor = page.get("next_cursor") if page.get("has_more") else None
        if not cursor:
            return found


def audit_cbm() -> dict[str, Any]:
    nodes = cbm("query_graph", {"query": "MATCH (n) RETURN n.file_path, labels(n) LIMIT 100000"})["rows"]
    symbols = [(p, json.loads(lab)[0] if isinstance(lab, str) else lab[0]) for p, lab in nodes]
    symbols = [(p, lab) for p, lab in symbols if lab in CBM_SYMBOLS]
    edges = cbm("query_graph", {"query": "MATCH (a)-[r]->(b) RETURN type(r), a.file_path, b.file_path, a.name, b.name, labels(b) "
                                         "LIMIT 200000"})["rows"]
    cross = Counter((t, service(a), service(b), generated(a, b)) for t, a, b, *_ in edges if service(a) and service(b) and service(a) != service(b))
    routes: dict[str, set[str]] = defaultdict(set)
    for t, a, _b, _an, bn, _lab in edges:
        if t == "HTTP_CALLS" and service(a):
            routes[str(bn)].add(f"{service(a)}:{a}")
    compose = {(an, bn) for t, *_x, an, bn, _lab in edges if t == "CONNECTS_TO"}
    handles = [(a, an, bn) for t, a, _b, an, bn, _lab in edges if t == "HANDLES"]
    return {"symbols": Counter(service(p) for p, _ in symbols), "langs": Counter(language(p or "") for p, _ in symbols),
            "cross": cross, "routes": routes, "compose": compose, "handles": handles, "edge_total": len(edges)}


def audit_graphify() -> dict[str, Any]:
    graph = json.loads((WS / "graphify-out" / "graph.json").read_text(encoding="utf-8"))
    where = {n["id"]: n.get("source_file") for n in graph["nodes"]}
    code = [n for n in graph["nodes"] if n.get("file_type") == "code"]
    cross = Counter((link.get("relation"), service(where.get(link["source"])), service(where.get(link["target"])),
                     generated(where.get(link["source"]), where.get(link["target"])))
                    for link in graph["links"]
                    if service(where.get(link["source"])) and service(where.get(link["target"]))
                    and service(where.get(link["source"])) != service(where.get(link["target"])))
    return {"symbols": Counter(service(n.get("source_file")) for n in code), "langs": Counter(language(n.get("source_file") or "") for n in code),
            "cross": cross, "graph": graph, "where": where}


def impacts() -> list[dict[str, Any]]:
    from omni.envs import Service
    from omni.tools import dispatch

    home = omni_db().parents[2]
    os.environ["OMNI_HOME"] = str(home)
    svc = Service(home)
    try:
        found = []
        for contract in IMPACT_TRUTH:
            for target in filter(None, (contract, IMPACT_SYMBOLS.get(contract))):
                result = dispatch(svc, "omni_impact", {"target": target, "workspace_path": str(WS), "depth": 3})
                known = [str(k.get("key") or k.get("title") or k) if isinstance(k, dict) else str(k)
                         for items in (result.get("known") or {}).values() for k in items]
                found.append({"contract": contract, "target": target, "verdict": result.get("verdict"), "known": known,
                              "contracts": result.get("contracts"), "unknown": len(result.get("unknown_coverage") or [])})
        return found
    finally:
        svc.close()


def cbm_traces() -> list[tuple[str, str]]:
    found = []
    prefix = "C-Users-felipe-omni-graph-bench-.cache-polyglot-opentelemetry-demo."
    for name in (prefix + "src.cart.src.services.CartService.CartService.GetCart", "__grpc__CartService/GetCart",
                 prefix + "src.product-catalog.main.productCatalog.GetProduct", "__grpc__ProductCatalogService/GetProduct"):
        try:
            rows = cbm("trace_path", {"function_name": name, "direction": "inbound", "depth": 3})
            text = json.dumps(rows)
        except (subprocess.CalledProcessError, RuntimeError, json.JSONDecodeError) as error:
            text = f"error: {error}"
        found.append((name, text))
    return found


def graphify_neighbors(g: dict[str, Any]) -> list[tuple[str, list[str]]]:
    graph, where = g["graph"], g["where"]
    found = []
    for name, provider in (("getcart", "cart"), ("getproduct", "product-catalog")):
        ids = {n["id"] for n in graph["nodes"] if n.get("label", "").strip(".()").lower() == name
               and service(n.get("source_file")) == provider and not generated(n.get("source_file"))}
        hits = sorted({f"{service(where.get(o))}:{where.get(o)}" for link in graph["links"] for a, o in
                       ((link["source"], link["target"]), (link["target"], link["source"])) if a in ids})
        found.append((f"{provider} {name} ({len(ids)} node)", hits))
    return found


def table(header: list[str], rows: list[list[Any]]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def contract_links(om: dict[str, Any]) -> dict[str, tuple[list[str], list[str], list[str]]]:
    found = {}
    for contract, side in om["sides"].items():
        providers = sorted({p.split(":")[0] for p in side.get("exposes", set())})
        consumers = sorted({p.split(":")[0] for p in side.get("consumes", set())})
        found[contract] = (providers, consumers, sorted({f"{c} -> {p}" for c in consumers for p in providers if c != p}))
    return found


def compare_section(after: dict[str, Any]) -> list[str]:
    if not BEFORE.exists():
        return []
    before, now = contract_links(audit_omni(BEFORE)), contract_links(after)
    linked = sorted(c for c in before.keys() | now.keys() if before.get(c, ([], [], []))[2] or now.get(c, ([], [], []))[2])
    out = ["", "## OmniGraph v1.3 -> v1.3.1: cross-service contract links", ""]
    out += table(["family", "contracts with code edges v1.3", "same v1.3.1", "cross-service links v1.3", "cross-service links v1.3.1"],
                 [[f, sum(c.startswith(f) for c in before), sum(c.startswith(f) for c in now), sum(len(v[2]) for c, v in before.items() if c.startswith(f)),
                   sum(len(v[2]) for c, v in now.items() if c.startswith(f))] for f in ("grpc:", "http:", "kafka:")])
    out += [""]
    out += table(["contract", "v1.3 links", "v1.3.1 links"],
                        [[f"`{c}`", ", ".join(before.get(c, ([], [], []))[2]) or "-", ", ".join(now.get(c, ([], [], []))[2]) or "-"] for c in linked])
    return out


def report() -> str:
    meta = json.loads(INDEX.read_text(encoding="utf-8"))
    svcs = services()
    om, cb, gr = audit_omni(), audit_cbm(), audit_graphify()
    out = ["# Polyglot arena, Phase 1: cross-service indexing and contract audit", "",
           f"Repo `{REPO}` at tag `{TAG}`, commit `{SHA}`. One shared index per tool over the whole repo. LLM tokens: 0.", ""]
    out += table(["tool", "index wall s", "peak child-tree MB", "symbols (all)", "symbols in src/ services", "languages with symbols"],
                 [[name, meta[c]["meta"]["index_seconds"], meta[c]["meta"]["index_peak_mb"], sum(a["symbols"].values()),
                   sum(v for k, v in a["symbols"].items() if k and k != "pb"),
                   ", ".join(sorted(k for k in a["langs"] if k))]
                  for name, c, a in ((OMNI_LABEL, "C3", om), ("codebase-memory 0.12.1", "C1", cb), ("Graphify 0.9.126", "C2", gr))])
    out += compare_section(om)
    out += ["", "## Services: language and symbols indexed", ""]
    out += table(["service", "language", "OmniGraph", "codebase-memory", "Graphify (code nodes)"],
                 [[s, lang, om["symbols"].get(s, 0), cb["symbols"].get(s, 0), gr["symbols"].get(s, 0)] for s, lang in svcs.items()])
    out += ["", "## OmniGraph contracts (`grpc:`, `http:`, `kafka:`)", "",
            f"Contract nodes by family: {dict(om['contracts'])}. Kafka contracts: {om['contracts'].get('kafka', 0)}.", ""]
    rows = [[f"`{c}`", ", ".join(p) or "-", ", ".join(u) or "-", ", ".join(k) or "**none**"] for c, (p, u, k) in sorted(contract_links(om).items())]
    out += table(["contract", "provider/producer services", "consumer services", "cross-service link"], rows)
    out += ["", "OmniGraph code edges (calls/imports/inherits) crossing service folders:", ""]
    out += [f"- {p}: {a} -> {b} ({n})" for (p, a, b), n in om["code_cross"].most_common()] or ["- none"]
    out += ["", "## codebase-memory cross-service edges", "", f"{cb['edge_total']} edges read.", ""]
    out += table(["edge type", "from service", "to service", "an endpoint in generated stubs", "count"],
                 [[t + (" (fuzzy)" if t in FUZZY else ""), a, b, "yes" if g else "no", n] for (t, a, b, g), n in cb["cross"].most_common(40)])
    out += ["", "HTTP_CALLS routes and the services calling them (no route is linked to a handler in another service):", ""]
    out += [f"- `{r}`: {', '.join(sorted({c.split(':')[0] for c in callers}))}" for r, callers in sorted(cb["routes"].items())]
    out += ["", f"HANDLES edges: {len(cb['handles'])}, all `pb/demo.proto` rpc -> Route node in the same file "
                f"({sum(1 for a, *_ in cb['handles'] if (a or '').startswith('pb/'))} from pb/), so no implementation is attached.",
            "", f"CONNECTS_TO (docker compose `depends_on`/env topology, service level, not code): {len(cb['compose'])} pairs, e.g. "
                + ", ".join(f"{a} -> {b}" for a, b in sorted(cb["compose"])[:12]), ""]
    out += ["## Graphify cross-service links", ""]
    out += table(["relation", "from service", "to service", "an endpoint in generated stubs", "count"],
                 [[t, a, b, "yes" if g else "no", n] for (t, a, b, g), n in gr["cross"].most_common(40)])
    out += ["", "## Impact on real contracts", ""]
    found = impacts()
    for contract, (provider, consumers) in IMPACT_TRUTH.items():
        out += [f"### `{contract}`", "", f"Reference (git grep of call sites): provider {provider}; consumers {'; '.join(consumers)}.", ""]
        for row in [r for r in found if r["contract"] == contract]:
            out += [f"- OmniGraph `omni_impact(target={row['target']!r})`: verdict **{row['verdict']}**; known: {row['known'] or 'none'};"
                    f" contracts: {row['contracts']}; unresolved sites: {row['unknown']}"]
        out += [""]
    out += ["### codebase-memory `trace_path(direction=inbound)`", ""] + [f"- `{n.split('demo.')[-1]}`: `{t[:600]}`" for n, t in cbm_traces()]
    out += ["", "### Graphify neighbours of the RPC-named nodes", ""]
    out += [f"- {n}: {hits or 'none'}" for n, hits in graphify_neighbors(gr)]
    return "\n".join(out) + "\n"


SLUG = "open-telemetry/opentelemetry-demo"
TASKS = OUT / "tasks.json"
PHASE2 = OUT / "phase2.jsonl"
RUNS = ROOT / "runs"
POLY_INSTRUCTIONS = Path(__file__).resolve().parent / "polyglot_instructions"
CONDITIONS = ("C0", "C1", "C2", "C3")
PROMPT = """Find every place in this repository affected by the change described below. The repository, a polyglot microservice application, is checked out in the current working directory. Do not edit, create or delete any files: only investigate and report locations.

<task>
{task}
</task>

Report application code only: exclude generated protobuf/gRPC stubs, tests, docs, deployment config and infrastructure (feature flags, telemetry collector, Kafka broker, databases). Name each function that implements or handles the contract and each function that directly calls it, produces to it, or consumes from it; do not list the callers of those callers.

End your final response with one fenced JSON block. Services are folder names under src/. Use repository-relative paths with forward slashes, and name each function as path:function or path:Class.method.

```json
{{"services": ["service"], "files": ["repo/relative/path"], "functions": ["repo/relative/path:Class.method_or_func"]}}
```
"""
# `(cs *checkout).Name`, `(*checkout).Name` and `(checkout).Name` are Go receivers: same as `checkout.Name`
GO_RECEIVER = re.compile(r"^\(\s*(?:\w+\s+)?\*?\s*(\w+)\s*\)\.")
PATH_NAME = re.compile(r"^(.+?\.[A-Za-z]\w*):(.+)$")
METRICS = ("service", "file", "func")


def load_tasks() -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = json.loads(TASKS.read_text(encoding="utf-8"))["tasks"]
    return tasks


def service_key(name: str) -> str:
    text = re.sub(r"[^a-z0-9]", "", name.strip().lower().replace("\\", "/").rstrip("/").split("/")[-1])
    return text.removesuffix("service") or text


def function_key(entry: str, workspace: str = "") -> tuple[str, str]:
    match = PATH_NAME.match(relative(entry, workspace))
    if not match:
        return "", entry.strip()
    name = GO_RECEIVER.sub(r"\1.", match[2].strip()).replace("::", ".").replace("#", ".").replace("->", ".")
    return normalize_path(match[1]), name.removesuffix("()").strip(". ")


def resolve(key: tuple[str, str], pool: list[tuple[str, str]]) -> tuple[str, str] | None:
    # exact path:name first; else a wildcard entry for the file; else the one entry in that file with the same last name part
    # (so `getCart`, `CartGateway.getCart` and `Foo.getCart` all match `CartGateway.getCart`), never when two share it
    same = [g for g in pool if g[0] == key[0]]
    if key in same:
        return key
    wild = [g for g in same if g[1] == "*"]
    if wild:
        return wild[0]
    hits = [g for g in same if g[1].split(".")[-1].lower() == key[1].split(".")[-1].lower()]
    return hits[0] if len(hits) == 1 else None


def prf(name: str, hit: int, predicted: int, gold: int) -> dict[str, float]:
    precision, recall = hit / predicted if predicted else 0.0, hit / gold if gold else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {f"{name}_precision": round(precision, 4), f"{name}_recall": round(recall, 4), f"{name}_f1": round(f1, 4)}


def score_task(data: dict[str, Any] | None, workspace: str, task: dict[str, Any]) -> dict[str, Any]:
    def items(key: str) -> list[str]:
        return [x for x in (data or {}).get(key) or [] if isinstance(x, str) and x.strip()]

    gold, neutral = task["gold"], task["neutral"]
    gold_services, skip = {service_key(s) for s in gold["services"]}, {service_key(s) for s in neutral["services"]}
    services = {service_key(s) for s in items("services")} - skip
    files = {normalize_path(relative(f, workspace)) for f in items("files")} - set(neutral["files"])
    golds, neutrals = [function_key(f) for f in gold["functions"]], [function_key(f) for f in neutral["functions"]]
    hit: set[tuple[str, str]] = set()
    wrong: set[tuple[str, str]] = set()
    for key in (function_key(f, workspace) for f in items("functions")):
        found = resolve(key, golds)
        if found:
            hit.add(found)
        elif not resolve(key, neutrals):
            wrong.add(key)
    scores = {**prf("service", len(services & gold_services), len(services), len(gold_services)),
              **prf("file", len(files & set(gold["files"])), len(files), len(gold["files"])),
              **prf("func", len(hit), len(hit) + len(wrong), len(golds))}
    return {"answer_parsed": data is not None, **scores,
            "complete_impact": scores["service_recall"] == 1.0 and scores["file_recall"] == 1.0,
            "missed_services": sorted(gold_services - services), "extra_services": sorted(services - gold_services),
            "missed_files": sorted(set(gold["files"]) - files), "extra_files": sorted(files - set(gold["files"])),
            "missed_functions": sorted(":".join(g) for g in set(golds) - hit), "extra_functions": sorted(":".join(k) for k in wrong)}


def verify_gold(workspace: Path = WS) -> list[str]:
    tracked = set(git("ls-files", cwd=workspace).splitlines())
    problems = []
    for task in load_tasks():
        for kind in ("gold", "neutral"):
            entries = task[kind]["files"] + [f.split(":")[0] for f in task[kind]["functions"]]
            problems += [f"{task['id']} {kind}: {f} not tracked" for f in entries if f not in tracked]
        for path, name in (function_key(f) for f in task["gold"]["functions"]):
            text = (workspace / path).read_text(encoding="utf-8") if path in tracked else ""
            if not re.search(rf"\b{re.escape(name.split('.')[-1])}\b", text):
                problems.append(f"{task['id']}: {name} not found in {path}")
        problems += [f"{task['id']}: gold file {f} is generated or a test" for f in task["gold"]["files"]
                     if generated(f) or re.search(r"(^|/)tests?/|_test\.|\.test\.", f)]
    return problems


def poly_instruction(condition: str) -> str:
    path = POLY_INSTRUCTIONS / f"{condition}.md"
    return path.read_bytes().decode("utf-8") if path.exists() else ""


def run_one(task: dict[str, Any], condition: str, workspace: Path, mount: Mount, args: argparse.Namespace) -> dict[str, Any] | None:
    text = poly_instruction(condition)
    if text:
        (workspace / "CLAUDE.md").write_bytes(text.encode("utf-8"))
    config = workspace.parent.parent / f"{condition}-mcp.json"
    config.write_text(json.dumps({"mcpServers": mount.servers}), encoding="utf-8")
    prompt = PROMPT.format(task=task["prompt"])
    try:
        out, err, code, timed_out, seconds = agent(workspace, config, prompt, args.model, condition)
    finally:
        mount.cleanup()
    base, audit = summary(out), tool_audit(Audit().feed(out))
    final = str(base["final_message"])
    if usage_limited(final, bool(base["is_error"]), err) or audit["api_key_source"] not in (None, "none"):
        LIMITED.set()
        print(f"  {condition}: usage limit or apiKeySource={audit['api_key_source']}; nothing recorded: {(final or err)[:200]}", flush=True)
        return None
    agent_env, disallowed = agent_settings(condition)
    return {"task_id": task["id"], "condition": condition, "model": base["model_reported"], "subscription_auth": audit["api_key_source"] == "none",
            "instruction_sha256": sha256(text) if text else None, "instruction_tokens": math.ceil(len(text.encode("utf-8")) / 4),
            "prompt_sha256": sha256(prompt), "template_sha256": sha256(PROMPT), "tasks_sha256": sha256(TASKS.read_text(encoding="utf-8")),
            "disallowed_tools": disallowed, "agent_env": agent_env,
            "total_tokens": base["total_tokens"], "non_cached_tokens": base["non_cached_tokens"],
            "cache_read_tokens": base["cache_read_input_tokens"], "cache_creation_tokens": base["cache_creation_input_tokens"],
            "input_tokens": base["input_tokens"], "output_tokens": base["output_tokens"], "peak_prompt_tokens": base["peak_context_tokens"],
            "turns": base["iterations"], "api_turns": base["api_turns"], "wall_seconds": seconds, "timed_out": timed_out, "exit_code": code,
            "is_error": base["is_error"], "cost_usd_equivalent": base["cost_usd"], "session_id": base["session_id"], **audit,
            **score_task(answer(final), str(workspace), task), "index": mount.meta, "workspace_changes": workspace_changes(workspace),
            "final_message": final[-8000:], "stderr_tail": err[-1000:], "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}


def attempt_one(task: dict[str, Any], condition: str, args: argparse.Namespace) -> dict[str, Any] | None:
    root = RUNS / task["id"]
    try:
        with checkout(SLUG, SHA, root / condition) as workspace:
            # the repo's own CLAUDE.md (`@AGENTS.md`) goes for every condition, so C0 does not read a file C1-C3 lose
            (workspace / "CLAUDE.md").unlink(missing_ok=True)
            state = root / f"{condition}-state"
            state.mkdir(parents=True, exist_ok=True)
            maker = MOUNTS.get(condition)
            return run_one(task, condition, workspace, maker(workspace, state) if maker else Mount(), args)
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError, psutil.Error) as error:
        return {"task_id": task["id"], "condition": condition, "infrastructure_failure": True, "error": f"{type(error).__name__}: {error}"[:2000],
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}
    finally:
        remove(root)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.exists() else []


def run_phase2(args: argparse.Namespace) -> None:
    done = {(r["task_id"], r["condition"]) for r in read_jsonl(args.out) if not r.get("infrastructure_failure")}
    tasks = [t for t in load_tasks() if not args.tasks or t["id"] in args.tasks.split(",")]
    conditions = [c for c in args.conditions.split(",") if c]
    meta = {"omni_graph_commit": omni_commit(), "omni_graph_version": version("omni-graph"), "seed": args.seed, "repo_sha": SHA,
            "instructions_dir": args.instructions.name}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    pending = sum(1 for t in tasks for c in conditions if (t["id"], c) not in done)
    print(f"{pending} runs pending over {len(tasks)} tasks -> {args.out}", flush=True)
    for task in tasks:
        # per-task shuffled condition order, so prompt-cache warmth does not favour one condition
        for condition in sorted(conditions, key=lambda c: sha256(f"{args.seed}:{task['id']}:{c}")):
            if (task["id"], condition) in done or LIMITED.is_set():
                continue
            row = attempt_one(task, condition, args)
            if row is None:
                break
            append(args.out, {**meta, **row})
            print(f"  {task['id']} {condition}: tokens={row.get('total_tokens')} turns={row.get('turns')} mcp={row.get('mcp_calls')}"
                  f" mcp_err={row.get('mcp_errors')} parsed={row.get('answer_parsed')} svcR={row.get('service_recall')}"
                  f" fileF1={row.get('file_f1')} funcF1={row.get('func_f1')} complete={row.get('complete_impact')} {row.get('error', '')}", flush=True)
    print("stopped: usage limit or non-subscription auth; rerun to resume" if LIMITED.is_set() else "done", flush=True)


def phase2_report(path: Path) -> str:
    rows = [r for r in read_jsonl(path) if not r.get("infrastructure_failure")]
    columns = [f"{m}_{k}" for m in METRICS for k in ("precision", "recall", "f1")]
    costs = ("total_tokens", "non_cached_tokens", "turns", "grep_glob_calls", "read_calls", "mcp_calls", "mcp_errors", "wall_seconds")
    out = ["# Polyglot arena, Phase 2 results", "", f"{len(rows)} runs from `{path.name}`. Means per condition.", ""]
    by = {c: [r for r in rows if r["condition"] == c] for c in CONDITIONS}
    out += table(["condition", "n", *columns, "complete_impact"],
                 [[c, len(rs), *[round(statistics.mean(r[k] for r in rs), 3) for k in columns],
                   f"{sum(r['complete_impact'] for r in rs)}/{len(rs)}"] for c, rs in by.items() if rs])
    out += ["", *table(["condition", *costs], [[c, *[round(statistics.mean(r[k] for r in rs)) for k in costs]] for c, rs in by.items() if rs])]
    out += ["", "## Function F1 / complete impact per task", ""]
    cell = {(r["task_id"], r["condition"]): f"{r['func_f1']:.2f} / {'yes' if r['complete_impact'] else 'no'}" for r in rows}
    out += table(["task", *CONDITIONS], [[t["id"], *[cell.get((t["id"], c), "-") for c in CONDITIONS]] for t in load_tasks()])
    out += ["", "## Missed services per run", ""]
    out += [f"- {r['task_id']} {r['condition']}: {', '.join(r['missed_services']) or 'none'}" for r in sorted(rows, key=lambda r: (r["task_id"], r["condition"]))]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> None:
    global POLY_INSTRUCTIONS
    parser = argparse.ArgumentParser(prog="python -m bench.polyglot_arena")
    parser.add_argument("phase", choices=["index", "audit", "verify", "run", "report"])
    parser.add_argument("only", nargs="*", default=[], help="index: only these conditions (C1, C2, C3), keeping the others")
    parser.add_argument("--tasks", default="", help="run: comma-separated task ids; default all")
    parser.add_argument("--conditions", default=",".join(CONDITIONS))
    parser.add_argument("--model", default="sonnet", help="CLI model alias, billed to the subscription")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=PHASE2)
    parser.add_argument("--instructions", type=Path, default=POLY_INSTRUCTIONS, help="folder holding C1.md-C3.md")
    args = parser.parse_args(argv)
    POLY_INSTRUCTIONS = args.instructions
    if args.phase == "index":
        index_all(args.only)
    elif args.phase == "verify":
        problems = verify_gold()
        print("\n".join(problems) or f"gold verified: {len(load_tasks())} tasks")
        raise SystemExit(1 if problems else 0)
    elif args.phase == "run":
        run_phase2(args)
    elif args.phase == "report":
        text = phase2_report(args.out)
        args.out.with_name(args.out.stem + "_report.md").write_text(text, encoding="utf-8")
        print(text)
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        text = report()
        (OUT / "phase1_audit.md").write_text(text, encoding="utf-8")
        print(text)


if __name__ == "__main__":
    main()
