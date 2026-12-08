# Paper index

Every number used in the paper comes from one of the files below, at the commit given. Commit hashes are in this
repository (omni-graph-bench) unless marked `v2:` (omni-graph-v2, the OmniGraph source).

**Hardware (all studies):** AMD Ryzen 5 7600X, 15.6 GB RAM, Windows 11, CPU only. **LLM auth:** agent studies (2, 3b,
3c) run Claude Code with `--model sonnet` billed to a Claude subscription, `ANTHROPIC_API_KEY` removed, one attempt
per cell; studies 1, 3a and 4 make no LLM calls ($0).

| # | Study | Question | Preregistration | Result files | Commit | OmniGraph version | Reproduce |
|---|---|---|---|---|---|---|---|
| 1 | SWE-bench Lite retrieval (Exp 1) | File/function localization by retrieval alone, 224 confirmatory instances, 6 drivers | `PREREGISTRATION.md` (bc90db7) | `reports/EXP1_SWE_LITE_REPORT.md`, `results/swe_lite/stats_official.{md,json}`, `stats_patch.*`, `stats_official_le8000.*`, `*.jsonl`, `MANIFEST.sha256`, `cbm_ram_check.json` | 7ef5ec3 | v1.3 | `uv run python -m bench.run --dataset swe_lite --exclude results\swe_lite\dev_split.txt --report`; full list in the report's reproduction section |
| 1d | Exp 1 dev split (diagnostic only) | The 50 pilot instances whose error analysis drove v1.3; excluded from every test | `PREREGISTRATION.md` deviation 2 | `results/dev/` | 8a9c85e | v1.2, v1.3 | `uv run python -m bench.run --dataset swe_lite --limit 50 --seed 42` |
| 2 | Track 1 localization arena | Agent tokens, turns and File/Fn@5 with no tool (C0), codebase-memory-mcp (C1), graphify (C2), OmniGraph MCP (C3), OmniGraph CLI skill (C6); 20 instances x 5 | `PREREGISTRATION_ARENA.md` (§9 C6 addendum, 2dd0169) | `results/arena/track1_report.md`, `swe_lite_track1_audit.md`, `swe_lite_track1.jsonl` (100 rows) | cc49f75 | C3 `v2:81d5d58` (v1.3), C6 `v2:9af9319` (v1.3.2) | `uv run python -m bench.arena --conditions C0,C1,C2,C3,C6 --model sonnet --out results\arena\swe_lite_track1.jsonl`, then `uv run python -m bench.arena_report --out results\arena\swe_lite_track1.jsonl` |
| 2t | Trust-first probe | Symmetric directives on django-13158, 12 runs, before/after | — (exploratory) | `results/trust_probe/` | 1b04f28 | `v2:9af9319` (v1.3.2) | see `results/trust_probe/` report |
| 3a | Polyglot Phase 1 | Cross-service indexing and contract audit on opentelemetry-demo 3.1.0, $0 | `PREREGISTRATION_POLYGLOT.md` (1d010ec) | `results/polyglot/phase1_audit.md` (v1.3.1, current), `phase1_audit_v1.3.md` (earlier v1.3 run, kept for the before/after) | 8cd8d84 | `v2:7b4946b` (v1.3.1); `v2:81d5d58` (v1.3) for the `_v1.3` file | `uv run python -m bench.polyglot_arena index`, then `... audit` |
| 3b | Polyglot Phase 2 | Agent impact recall on cross-service tasks | `PREREGISTRATION_POLYGLOT.md` | `results/polyglot/phase2_report.md`, `phase2.jsonl`, `tasks.json` | 790cb98 | `v2:7b4946b` (v1.3.1) | `uv run python -m bench.polyglot_arena run`, then `... report` |
| 3c | Real-world implementation cases 1-3 | Feature implementation on opentelemetry-demo, 3 cases x C0-C3 (scored 0-5), plus C6 | `PREREGISTRATION_REALWORLD.md` (99bbbac) | `results/realworld/report.md`, `realworld.jsonl`, `patches/` (12 runs, 65bc1ed); `results/realworld/arch_exp/report.md`, `arch.jsonl` (C5a, C5b, C6 on case 2: cd9f58d; C6 on cases 1 and 3 and the 3-case table: 949b035) | 65bc1ed, cd9f58d, 949b035 | `v2:9af9319` (v1.3.2) | `uv run python -m bench.realworld_arena run`; `uv run python -m bench.arch_arena run --conditions C6`, then `... report` |
| 4 | Code-STALE (Exp 4) | Does an anchored claim go stale exactly when its function's logic changes? 50 real Python commits, 3 systems, $0 | `PREREGISTRATION_CODE_STALE.md` (abb6b2b) | `results/code_stale/report.md`, `results.jsonl`, `manifest.jsonl` | 33333bc | `v2:aa6be3a` (v1.4.0) | `uv run python -m bench.code_stale` |

## Headline numbers and where they are

| Claim | Value | Source |
|---|---|---|
| Exp 1 File Acc@5, OmniGraph search vs BM25 | 78.1% vs 63.4% | `reports/EXP1_SWE_LITE_REPORT.md`, main table |
| Track 1 mean total tokens C0 / C1 / C2 / C3 / C6 | 37,939 / 102,329 / 62,189 / 58,475 / 46,832 | `results/arena/track1_report.md` |
| Track 1 C6 vs C3 total tokens | -11.6k, p_holm 0.0001 | same, C6 addendum |
| Track 1 C6 vs C0 total tokens | +8.9k (C6 costs more than no tool), p_holm 0.025 | same |
| Code-STALE OmniGraph precision / recall / FIR | 1.00 / 1.00 [0.87, 1.00] / 0.00 [0.00, 0.13] | `results/code_stale/report.md` |
| Code-STALE file-hash baseline precision / recall / FIR | 0.50 / 1.00 / 1.00 | same |

## Caveats that travel with the numbers

- One attempt per agent cell; Track 1 accuracy is near ceiling, so only token and turn comparisons carry power.
- Track 1 C3 and C6 ran on different OmniGraph commits (v1.3 vs v1.3.2).
- Exp 1 codebase-memory peak RAM: the harness logged only its wrapper; directly measured indexer peaks are in the
  report footnote for requests and sympy only.
- Code-STALE is Python only, on one-file projects, with one environment per case (disclosed deviation).
