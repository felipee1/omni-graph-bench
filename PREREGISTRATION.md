# Preregistration: Experiment 1 (SWE-bench Lite) and Experiment 2 (Loc-Bench V1)

This file was frozen on 2026-12-03, before the first pilot instance was run. Any later change to this file is a deviation and is logged in the last section.

## 1. Systems under test

| Component | Pinned version |
|---|---|
| OmniGraph | `omni-graph` v1.3 at commit `81d5d580749e67851747e9fd01529ca93c5bc8f9`, package version `1.3.0.dev0` (deviation 1; the pilot used v1.2 at `06644822dbfd5ef65851b85c21e9f1aaf5dd7851`). Installed non-editable from `../omni-graph-v2` with the `langs` extra |
| Benchmark harness | `omni-graph-bench` at the commit that records deviations 1–4 in this file (originally `f0df38c712caa9a4ccda4a96c8badc150b861a57`) |
| codebase-memory-mcp | `v0.12.1`, the official release `codebase-memory-mcp-windows-amd64.zip`, sha256 `4e4e0f16b45233af5c757a1fcbe3c3b16e9056375b1fbe2ce020b6de75dedcc0` |
| Graphify (deviation 5) | `graphifyy` 0.9.126 from PyPI, with the `mcp` extra, in its own venv `.cache/tools/graphify-venv` (its `tree-sitter` 0.25.2 never shares an environment with OmniGraph). Zero-LLM local AST mode: `python -m graphify extract <repo> --code-only --out <tempdir>`, then the stdio MCP server `python -m graphify.serve <graph.json>`, tool `query_graph` (defaults: BFS, depth 3; `token_budget` 20,000) |
| Statistics | `scipy` 1.18.1 (`binomtest`, `wilcoxon`), `numpy` bootstrap |
| Embedder (dense and OmniGraph) | `Xenova/bge-small-en-v1.5` @ `ea104dac`, `onnx/model_quantized.onnx`, sha256 `6c9c6101…dfe4` |
| Python, platform | CPython 3.12.15 (uv) on Windows 11 Pro 10.0.26300 |
| Hardware | AMD Ryzen 5 7600X (6 cores / 12 threads), 15.6 GB RAM, local NVMe SSD |

The six drivers are `bm25`, `dense`, `codebase_memory`, `graphify` (deviation 5), `omnigraph_brief` (`omni_brief`, `intent="debug"`) and `omnigraph_search` (`omni_search`, `limit=20`). None of them calls an LLM, so both `indexing_llm_tokens` and `query_llm_tokens` are 0.

No OmniGraph parameter will be changed in response to pilot or test results. The OmniGraph source is read-only for this study.

## 2. Data

| Dataset | HF id, split | Revision | Rows |
|---|---|---|---|
| Experiment 1 | `czlll/SWE-bench_Lite`, `test` | `97f9af8814fe7eb15dcd9b2abaa9010e1eadda63` | 274 (LocAgent's filtered Lite) |
| Experiment 2 | `czlll/Loc-Bench_V1`, `test` | `c44cf3b74e07ca642cec841b471a9939907c12a7` | 560 |

- **Dev split (deviation 2):** the 50 pilot instances (`--limit 50 --seed 42`, proportional, stratified by repo), listed in `results/swe_lite/dev_split.txt`. Their error analysis drove OmniGraph v1.3, so they are diagnostic only and are excluded from every confirmatory test. Their results live under `results/dev/`.
- **Blind confirmatory test sets:** the other 224 SWE-bench Lite instances (`--exclude results/swe_lite/dev_split.txt`) and all 560 Loc-Bench V1 instances, run once with the pinned versions above.

## 3. Ground truth

- **Primary:** the dataset's `edit_functions`, transformed exactly as in LocAgent `evaluation/eval_metric.py` (`cal_metrics_w_dataset`):
  - file = the text before `:`
  - module = `file:FirstComponent`
  - function = `file:Qualified.name`, with `.__init__` stripped
- **Sensitivity analysis:** gold derived from the gold `patch` with Tree-sitter at `base_commit` (`--gold patch`).
- `test_patch` and `hints_text` are never read by any driver.

## 4. Metrics

Notation: `pred` is a driver's ranked list, de-duplicated with order preserved. `G` is the gold set.

| Metric | Definition |
|---|---|
| `Acc@k` (primary, LocAgent strict) | 1 if the number of gold items in `pred[:k]` equals `min(|G|, k)`, else 0 |
| `Hit@k` (lenient) | 1 if at least one gold item is in `pred[:k]` |
| `Recall@k` | gold items in `pred[:k]` / `min(|G|, max(cap, k))`, where `cap` is LocAgent's default `max_k` (file 5, module 10, function 10) |
| `MRR` (function level) | 1 / rank of the first gold function within the top 20, else 0 |

Each instance is scored at a level only when its gold list for that level is non-empty, as in LocAgent. The k values are: file 1, 3, 5, 10; module 5, 10; function 5, 10, with Recall at 10 and 20.

The efficiency metrics are:

- cold index seconds per repo (the first commit of each repo, `cold_uncached: true`, with no embedding cache)
- index seconds per `(repo, commit)` group
- peak working set in MB, for the worker process and its children
- query latency p50, p95 and p99
- LLM tokens

## 5. Hypotheses and statistical analysis

- **Primary endpoints:** File `Acc@5`, Module `Acc@10` and Function `Acc@10`.
- **Primary comparisons:** each OmniGraph mode against each baseline: {`omnigraph_search`, `omnigraph_brief`} × {`bm25`, `dense`, `codebase_memory`, `graphify`}. With 3 endpoints, that makes **24 tests** (18 before deviation 5).
- **Family-wise control:** Holm–Bonferroni at α = 0.05 (two-sided) across the 24 tests. This is done separately for each experiment.
- **Binary per-instance outcomes** (`Acc@k`, `Hit@k`): exact two-sided McNemar test, a binomial test on the discordant pairs.
- **Continuous per-instance outcomes** (`Recall@k`, reciprocal rank): two-sided Wilcoxon signed-rank test, with zero differences dropped (`zero_method="wilcox"`).
- **Effect sizes:** the paired mean difference, with a 95% percentile bootstrap CI. Instances are resampled jointly across drivers: 10,000 resamples, seed 42.
- **Secondary endpoints:** every other metric in section 4, plus efficiency. These are reported with bootstrap CIs and without multiplicity claims.
- **Post-hoc fairness reference (deviation 5):** every baseline is also scored with test files removed from its ranking (`is_test_path`, the rule the patch gold uses), because OmniGraph v1.3 demotes tests. These `(tests-dropped)` rows and their comparisons are reported next to the raw ones, are labelled post-hoc, and are not part of the Holm family.
- **Sensitivity:** the same primary tests on patch-derived gold, and on the subset of instances whose `problem_statement` is 8,000 characters or less (OmniGraph's query limit).

## 6. Intent-to-treat and failure rules

- The timeouts are `--timeout-index 1200` and `--timeout-query 60`, enforced by killing the driver's worker process.
- Every sampled instance counts for every driver. An index or query failure, or a timeout, yields an empty prediction, which scores 0 or a miss. Such rows are kept and counted per driver.
- An infrastructure failure is a failed git clone or checkout of a `(repo, commit)` that affects all drivers equally. It is retried once on a later run. If it still fails, it is excluded from every driver alike and listed in the report.
- OmniGraph's input schema caps queries at 8,000 characters (`QUERY_MAX_CHARS = 8000`, deviation 3). Longer statements are truncated for both OmniGraph modes and flagged `query_truncated`. Other drivers receive the full text.

## 7. Harness determinism

- **Fresh state per commit:** every `(repo, base_commit)` gets a fresh checkout at `.cache/checkouts/<sha12>/<repo-name>` (deviation 4) and a fresh index or database. One OmniGraph database serves both modes. Search queries run before brief queries, because `omni_brief` logs retrievals.
- **Embedding cache:** `.cache/embed_cache.db` is keyed by the whole `embed()` call (model, batch and ordered texts). It replays the exact float32 output of the identical native call.
  - It is bypassed for the first commit of each repo; those rows carry `cold_uncached: true`.
  - On 2 django commits, predictions with and without the cache were verified identical.

## 8. Deviations log

All recorded on 2026-12-03, after the 50-instance pilot and before any confirmatory run.

1. **OmniGraph v1.2 → v1.3.** After an error analysis of the pilot, OmniGraph gained error signals in symbol cards, function bodies in FTS, a reranker body excerpt, test/CI demotion and long-query handling (commit `81d5d58`; details in its `docs/FINDINGS.md`). No constant was fitted on the confirmatory sets. This breaks the rule in section 1 for the pilot instances, hence deviation 2.
2. **Pilot becomes the dev split.** The 50 pilot instances are excluded from the confirmatory analysis of Experiment 1, which now has 224 instances. Experiment 2 is unchanged (560).
3. **`QUERY_MAX_CHARS` 2,000 → 8,000,** following v1.3's schema. At 8,000 characters, 5 of 274 SWE-bench Lite and 24 of 560 Loc-Bench statements are truncated (at 2,000: 61 and 208).
4. **Checkout folder `<owner>__<name>@<sha12>` → `<sha12>/<name>`.** The folder name is OmniGraph's project name, which enters the text it embeds; with the commit in it, the embedding cache never hit across commits of a repo. Predictions are unaffected: a cached call replays the exact native output, verified on two django commits.
5. **Graphify added as a sixth driver (2026-12-04),** after the dev split and before any confirmatory run. It is a zero-LLM baseline: `--code-only` extraction, `GRAPHIFY_BACKEND=none`, every `*API_KEY*`/`*TOKEN*`/`*SECRET*`/`AWS_`/`AZURE_`/`OLLAMA_` variable removed from its environment, and `HTTP(S)_PROXY` pointed at a dead local port. Its output (`NODE` lines, in ranked order) becomes files in order of first appearance, and symbols through the innermost Tree-sitter definition at each node's `src`/`loc`, as in the patch gold. Paths that do not exist in the checkout are dropped. One warm-up `query_graph` call, which builds graphify's lazy query caches, is counted as indexing time. Peak RAM adds the extraction process tree's per-process peaks to the worker's peak (an upper bound). The primary family grows from 18 to 24 tests, and the post-hoc tests-dropped reference rows are added. The statistics are implemented in `bench/stats.py` (zero differences are dropped before `wilcoxon`, so SciPy picks the exact or normal method from the non-zero differences alone).
