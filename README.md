# omni-graph-bench

This benchmark measures code localization on LocAgent's public benchmarks (ACL 2025). It compares OmniGraph v1.2 against BM25, a naive dense RAG baseline and codebase-memory-mcp. All drivers are local and make zero LLM calls.

| Dataset | HF id | Rows | Revision pinned in |
|---|---|---|---|
| `swe_lite` | `czlll/SWE-bench_Lite` (`test`) | 274 (LocAgent's filtered Lite, not 300) | `results/swe_lite/dataset_revision.txt` |
| `loc_bench` | `czlll/Loc-Bench_V1` (`test`) | 560 | `results/loc_bench/dataset_revision.txt` |

On first use, the runner resolves each dataset's HF commit SHA and writes it to that file. Every later run loads exactly that revision.

## Setup

```powershell
uv sync                                                # Python 3.12, installs omni-graph[langs] from ../omni-graph-v2 (non-editable)
uv run python -m bench.drivers.codebase_memory check   # downloads the pinned v0.12.1 release, verifies sha256, lists MCP tools
uv run python -m bench.drivers.graphify               # isolated venv .cache/tools/graphify-venv with graphifyy[mcp]==0.9.126
uv run pytest; uv run ruff check .; uv run mypy
```

The models come from `%USERPROFILE%\.omni-graph\models`, or from `OMNI_MODELS_DIR` if it is set. The dense baseline loads the same `bge-small-en-v1.5` quantized ONNX file through `omni.models.embedder`.

## Run

```powershell
uv run python -m bench.run --dataset swe_lite --drivers bm25,dense,codebase_memory,omnigraph_brief,omnigraph_search --limit 50 --seed 42
uv run python -m bench.run --dataset swe_lite --report                # LocAgent gold (edit_functions)
uv run python -m bench.run --dataset swe_lite --report --gold patch   # our Tree-sitter patch gold
```

- **Resumable output:** results go to `results/<dataset>/<driver>.jsonl`, one row per instance. A rerun skips any `instance_id` already present. To retry an instance, delete its row.
- **Sampling:** `--limit N --seed S` draws a proportional sample stratified by repo. `--instances id1,id2` selects instances explicitly.
- **Timeouts:** `--timeout-index 600` and `--timeout-query 60` apply per call. Each driver runs in a worker subprocess that is killed when a call times out. A query timeout restarts the worker and re-indexes. Index or query failures are recorded as `error` rows with empty predictions, so they score as misses, as in LocAgent.
- **Infra failures:** a failed clone or checkout is logged to `infra_errors.jsonl` and writes no rows, so the next run retries it.

## Leakage controls

- A mirror cache is kept per repo in `.cache/repos/<owner>__<name>.git`.
- Each `(repo, base_commit)` group is checked out once into a fresh repo under `.cache/checkouts/`. That repo borrows the mirror's objects through `objects/info/alternates`, and `HEAD` is its only ref. The checkout is detached at `base_commit` and verified with `rev-parse HEAD`. It is deleted after the group finishes.
- A plain `git worktree` was not used because it shares the mirror's refs: `git log --all` would show commits after `base_commit`.
- Drivers receive only `problem_statement`. `test_patch` and `hints_text` are never loaded.

## Gold truth

- **`official` (default):** the dataset's `edit_functions`, transformed exactly as in LocAgent's `evaluation/eval_metric.py` `cal_metrics_w_dataset`:
  - file = the part before `:`
  - module = `file:FirstComponent`
  - function = `file:Qualified.name`, with `.__init__` stripped
- **`patch`:** computed from the gold `patch` (`results/<dataset>/gold.jsonl`):
  - Removed lines, plus pure insertions, are mapped to the innermost function or class in the file at `base_commit`, parsed with Tree-sitter. A pure insertion is placed where both neighbouring old lines fall inside the same definition.
  - Nested functions count toward their outer function. Only class bodies are descended into.
  - Files: modified `.py`/`.pyx`/`.pxd`/`.pyi` files that are not tests.

## Metrics (`bench/metrics.py`)

- **`Acc@k`: LocAgent's definition (strict).** Scores 1 when the hits in the top-k equal `min(|gold|, k)`. In practice, with 2 gold files, `Acc@1` needs only one of them at rank 1, and `Acc@5` needs both in the top 5.
- **`Hit@k`: the lenient variant.** At least one gold item in the top-k.
- **`Recall@k`:** hits@k / `min(|gold|, max(cap, k))`, where `cap` is LocAgent's default `max_k` for the level (file 5, module and function 10). This matches LocAgent exactly for k ≤ cap. LocAgent itself does not report `Recall@20`.
- **`MRR`:** function-level, over the top 20. LocAgent does not report it.
- **Instances with an empty gold list are skipped at that level**, as in LocAgent.
- **Efficiency:**
  - index seconds and peak RAM per `(repo, commit)` group. Peak RAM is the worker plus its children; on Windows it is the peak working set, elsewhere current RSS.
  - query latency p50/p95/p99
  - LLM tokens for indexing and queries (0 for every driver)

## Drivers

| Driver | What it does |
|---|---|
| `bm25` | `rank-bm25` over files (path + content) and Tree-sitter symbols (path + name + body), with identifier-split tokens |
| `dense` | 20-line chunks with no overlap (~200 BGE tokens each), `bge-small-en-v1.5` (the same quantized ONNX file as OmniGraph), batch=1 (2x faster than batch=8 on CPU), cosine top-k. Files rank by best chunk; symbols are the ones overlapping ranked chunks |
| `codebase_memory` | `codebase-memory-mcp` v0.12.1 over stdio JSON-RPC: `index_repository` (default `full` mode), then `search_graph` with `query=<problem statement>`, which is BM25 (`format=json`). HOME and cache dirs are isolated per group |
| `graphify` | `graphifyy` 0.9.126 in its own venv: `extract --code-only` (local Tree-sitter AST, no LLM backend, no keys, dead HTTP proxy) into a temp dir, then `query_graph` over its stdio MCP server (`token_budget` 20,000). Files in the order of its `NODE` lines; symbols are the innermost definition at each node's `src`/`loc` |
| `omnigraph_brief` | `omni_brief(query, intent="debug")` in a temp `OMNI_HOME`; files and symbols come from `items` |
| `omnigraph_search` | `omni_search(query, limit=20)`, the raw ranking without the brief's budget packing |

OmniGraph's input schema caps queries at 8000 characters (2000 before v1.3), so longer problem statements are truncated for both OmniGraph modes. Truncated queries are flagged as `query_extra.query_truncated`.

## Statistics

`--report` also writes `stats_<gold>.md` and `stats_<gold>.json` (`bench/stats.py`, PREREGISTRATION section 5): the scoreboard with post-hoc `(tests-dropped)` baseline rows, paired bootstrap 95% CIs (10,000 resamples, seed 42), exact McNemar for `Acc@k`, Wilcoxon signed-rank for `Recall@10`/`MRR`, and Holm over the primary family. To combine results folders, run `python -m bench.stats --dataset swe_lite --rows label=path.jsonl ...` (labels starting with `omnigraph` are treatments).

## Smoke audit

`python -m bench.audit --dataset <ds> --instances <ids>` runs these checks against the results folder: gold agreement, path normalization against `git ls-tree` at `base_commit`, driver health, query-length flags, leakage and duplicate rows. It also prints index and query timing for each `(repo, commit)` group.
