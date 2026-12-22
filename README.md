# omni-graph-bench

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25537374-1682D4)](https://doi.org/10.5281/zenodo.25537374)

The reproducibility artifact for the OmniGraph paper. It contains the harnesses, frozen preregistrations, raw
results, agent transcripts and patches behind every number in the paper. OmniGraph itself is at
<https://github.com/felipee1/omni-graph>.

[PAPER_INDEX.md](PAPER_INDEX.md) is the authoritative map from each claim to its file, commit and OmniGraph version.
The table below repeats its study list.

## Studies

| # | Study | Question | Preregistration |
|---|---|---|---|
| 1 | SWE-bench Lite retrieval (Exp 1) | File/function localization by retrieval alone, 224 confirmatory instances, 6 drivers | [`PREREGISTRATION.md`](PREREGISTRATION.md) |
| 1d | Exp 1 dev split (diagnostic only) | The 50 pilot instances whose error analysis drove v1.3; excluded from every test | `PREREGISTRATION.md` deviation 2 |
| 2 | Track 1 localization arena | Agent tokens, turns and File/Fn@5 with no tool (C0), codebase-memory-mcp (C1), graphify (C2), OmniGraph MCP (C3), OmniGraph CLI skill (C6); 20 instances x 5 | [`PREREGISTRATION_ARENA.md`](PREREGISTRATION_ARENA.md) |
| 2t | Trust-first probe | Symmetric directives on django-13158, 12 runs, before/after | — (exploratory) |
| 3a | Polyglot Phase 1 | Cross-service indexing and contract audit on opentelemetry-demo 3.1.0, $0 | [`PREREGISTRATION_POLYGLOT.md`](PREREGISTRATION_POLYGLOT.md) |
| 3b | Polyglot Phase 2 | Agent impact recall on cross-service tasks | [`PREREGISTRATION_POLYGLOT.md`](PREREGISTRATION_POLYGLOT.md) |
| 3c | Real-world implementation cases 1-3 | Feature implementation on opentelemetry-demo, 3 cases x C0-C3 (scored 0-5), plus C6 | [`PREREGISTRATION_REALWORLD.md`](PREREGISTRATION_REALWORLD.md) |
| 4 | Code-STALE (Exp 4) | Does an anchored claim go stale exactly when its function's logic changes? 50 real Python commits, 3 systems, $0 | [`PREREGISTRATION_CODE_STALE.md`](PREREGISTRATION_CODE_STALE.md) |
| 5 | Paper matrix (3 harness/model arms) | Tokens, turns and 0-5 score on realworld cases 1-3 for C0 (no tool), C3 (OmniGraph MCP) and C6 (OmniGraph CLI skill via `omni setup`); 3 arms x 3 cases x 3 conditions x 3 repeats = 81 runs, 1500 s limit, subscription auth | [`PREREGISTRATION_PAPER_MATRIX.md`](PREREGISTRATION_PAPER_MATRIX.md) |

## Setup

Measured on Windows 11 (AMD Ryzen 5 7600X, 15.6 GB RAM, CPU only) with Python 3.12 and
[uv](https://docs.astral.sh/uv/). The bench installs OmniGraph from a sibling checkout named `omni-graph-v2`, and
the agent harnesses record that checkout's commit in every row:

```powershell
git clone https://github.com/felipee1/omni-graph ../omni-graph-v2
git -C ../omni-graph-v2 checkout v1.4.1        # the version a study used: OmniGraph version column of PAPER_INDEX.md
uv sync --reinstall-package omni-graph          # Python 3.12, omni-graph[langs,mcp] from ../omni-graph-v2 (non-editable)
uv run omni init                                # downloads OmniGraph's local models once
uv run python -m bench.drivers.codebase_memory check   # pinned codebase-memory-mcp v0.12.1, sha256-verified
uv run python -m bench.drivers.graphify                # isolated venv with graphifyy[mcp]==0.9.126
uv run pytest; uv run ruff check .; uv run mypy
```

Agent studies (2, 2t, 3b, 3c, 5) also need the Claude Code CLI (`claude`) signed in to a Claude subscription. Study 5
arm 3 needs the Antigravity CLI (`agy`) signed in with Google OAuth. No API key is used or accepted (see
Transparency).

## Reproduce

Each command resumes: rows already in the output file are skipped. Commits and versions are in
[PAPER_INDEX.md](PAPER_INDEX.md).

| Study | Command |
|---|---|
| 1 | `uv run python -m bench.run --dataset swe_lite --exclude results\swe_lite\dev_split.txt --report`; full list in the report's reproduction section |
| 1d | `uv run python -m bench.run --dataset swe_lite --limit 50 --seed 42` |
| 2 | `uv run python -m bench.arena --conditions C0,C1,C2,C3,C6 --model sonnet --out results\arena\swe_lite_track1.jsonl`, then `uv run python -m bench.arena_report --out results\arena\swe_lite_track1.jsonl` |
| 2t | see `results/trust_probe/` report |
| 3a | `uv run python -m bench.polyglot_arena index`, then `... audit` |
| 3b | `uv run python -m bench.polyglot_arena run`, then `... report` |
| 3c | `uv run python -m bench.realworld_arena run`; `uv run python -m bench.arch_arena run --conditions C6`, then `... report` |
| 4 | `uv run python -m bench.code_stale` |
| 5 | `uv run python -m bench.paper_arena --harness agy --model gemini-4-hydrogen-medium --conditions C0,C3,C6 --cases case1,case2,case3 --repeats 3 --out results/paper_matrix/runs.jsonl` (then `--harness claude --model haiku`, `--model sonnet`), then `uv run python -m bench.paper_report --out results/paper_matrix/runs.jsonl --md results/paper_matrix/report.md` |

Study 1's report is [`reports/EXP1_SWE_LITE_REPORT.md`](reports/EXP1_SWE_LITE_REPORT.md). The report commands (`bench.arena_report`, `bench.paper_report`, `bench.run --report`) rebuild the published tables
from the committed rows without any model call.

## Transparency

- **Billing.** Every agent run used a flat-rate subscription: Claude Code on a Claude subscription and Antigravity on
  Google OAuth. The harnesses strip `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`,
  `VERTEX_API_KEY`, `CLAUDECODE` and `CLAUDE_CODE_ENTRYPOINT` from every child process and assert they are absent;
  Claude rows record `apiKeySource: none`. Dollar figures in the rows are Claude Code's list-price estimates, not
  charges.
- **Frozen preregistrations.** Each `PREREGISTRATION*.md` is frozen at the commit listed in
  [PAPER_INDEX.md](PAPER_INDEX.md). Later changes are dated addenda appended to the file or deviations disclosed in
  the reports.
- **Disclosed correction (study 5).** Row `runs-claude-haiku-case2-C0-r3` was misparsed: Claude Code emitted two
  `result` events after a backgrounded Bash task and the harness read only the last. Commit `8258ae6` re-derived its
  token and turn counts from its committed stream with the Addendum 3 parser and kept the original values under
  `superseded` in the row. Both versions of the affected comparison are in [PAPER_INDEX.md](PAPER_INDEX.md).
- **Raw data.** Agent transcripts (`results/**/streams/`) and patches (`results/**/patches/`) are committed unedited.
  They contain absolute paths of the machine that ran them (the Windows user folder holding the temporary
  workspaces), and the public e-mail addresses of upstream maintainers where an agent printed git history; they
  contain no credentials.

## Layout

| Path | Contents |
|---|---|
| `bench/` | Harnesses, drivers, graders, statistics and report builders |
| `results/` | Raw rows (`*.jsonl`), transcripts, patches and generated reports, one folder per study |
| `reports/` | Study 1 report and charts |
| `tests/` | Harness tests (`uv run pytest`) |

## Study 1 harness details

- **Datasets.** `swe_lite` is `czlll/SWE-bench_Lite` (`test`, 274 rows: LocAgent's filtered Lite) and `loc_bench` is
  `czlll/Loc-Bench_V1` (`test`, 560 rows). The first run pins each dataset's HF commit in
  `results/<dataset>/dataset_revision.txt`; later runs load exactly that revision.
- **Leakage controls.** Each `(repo, base_commit)` group is checked out into a fresh repository that borrows a mirror's
  objects through `objects/info/alternates`, with `HEAD` as its only ref, so no later commit is reachable. Drivers
  receive only `problem_statement`; `test_patch` and `hints_text` are never loaded.
- **Gold.** `official` is the dataset's `edit_functions`, transformed as in LocAgent's `cal_metrics_w_dataset`; `patch`
  maps the gold patch's removed lines and pure insertions to the innermost function or class at `base_commit`.
- **Metrics** (`bench/metrics.py`). `Acc@k` is LocAgent's strict definition, `Hit@k` the lenient one, `Recall@k` uses
  LocAgent's denominator, and `MRR` is function-level over the top 20. Efficiency: index seconds, peak RAM, query
  latency percentiles and LLM tokens (0 for every driver).
- **Drivers.** `bm25`, `dense` (`bge-small-en-v1.5`, the same quantized ONNX file as OmniGraph), `codebase_memory`
  (codebase-memory-mcp v0.12.1), `graphify` (graphifyy 0.9.126, no LLM backend), `omnigraph_brief` and
  `omnigraph_search`. All run locally with zero LLM calls, each in a worker process killed on timeout.
- **Statistics** (`bench/stats.py`). Paired bootstrap 95% CIs (10,000 resamples, seed 42), exact McNemar for
  `Acc@k`, Wilcoxon signed-rank for `Recall@10` and `MRR`, Holm over the primary family.

## Paper and citation

Santos, F. S. C. dos (2026). *OmniGraph: Local-First Polyglot Code Graphs and Change-Aware Notes for Coding Agents*. Preprint, Zenodo. <https://doi.org/10.5281/zenodo.25537374>

```bibtex
@misc{santos2026omnigraph,
  author    = {Santos, Felipe Stefani Correia dos},
  title     = {{OmniGraph}: Local-First Polyglot Code Graphs and Change-Aware Notes for Coding Agents},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25537374},
  url       = {https://doi.org/10.5281/zenodo.25537374}
}
```

## License

[MIT](LICENSE).
