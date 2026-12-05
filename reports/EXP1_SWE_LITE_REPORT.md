# Experiment 1: code localization on SWE-bench Lite (blind test set)

**Set:** the 224 LocAgent-filtered SWE-bench Lite instances outside the 50-instance dev split (`czlll/SWE-bench_Lite` @ `97f9af88`). It was run once with the versions pinned in `PREREGISTRATION.md`: OmniGraph v1.3 @ `81d5d58`, codebase-memory-mcp v0.12.1, graphifyy 0.9.126.

**Gold:** the official `edit_functions`, scored as in LocAgent.

**Run health:** every driver produced 224 rows, with 0 errors and 0 LLM tokens. codebase_memory returned 3 empty predictions, which score as misses. 3 problem statements were truncated to 8,000 characters for OmniGraph.

**Integrity:** raw rows are hashed in `results/swe_lite/MANIFEST.sha256`.

## 1. Headline

![Primary endpoints](charts/primary_endpoints.svg)

Accuracy is in %. Efficiency is per `(repo, commit)` index group, on a Ryzen 5 7600X with 15.6 GB RAM.

| Driver | File Acc@1 | File Acc@3 | File Acc@5 | Module Acc@5 | Module Acc@10 | Function Acc@5 | Function Acc@10 | Function MRR | Index s (median) | Peak RAM MB (median) | Query ms p50 / p95 | LLM cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **omnigraph_search** | 44.2 | 66.1 | 78.1 | 58.5 | 69.6 | 33.0 | 46.9 | 27.5 | 39.2 | 586 | 852 / 1142 | $0 |
| **omnigraph_brief** | 44.2 | 62.5 | 72.8 | 54.9 | 69.2 | 26.8 | 47.3 | 25.4 | 39.2 | 586 | 821 / 1026 | $0 |
| **bm25** | 39.3 | 57.1 | 63.4 | 43.8 | 50.0 | 29.5 | 35.3 | 24.1 | 13.3 | 418 | 487 / 2643 | $0 |
| **dense** | 36.2 | 61.6 | 68.3 | 48.7 | 55.4 | 30.8 | 37.1 | 18.5 | 31.6 | 198 | 26 / 44 | $0 |
| **codebase_memory** | 18.3 | 34.4 | 42.0 | 31.2 | 38.4 | 16.1 | 19.6 | 11.4 | 14.9 | 60 (wrapper only) † | 245 / 481 | $0 |
| **graphify** | 17.9 | 41.1 | 54.9 | 35.7 | 43.3 | 12.9 | 16.5 | 7.5 | 40.4 | 1911 | 1114 / 3210 | $0 |

† The harness logged about 60 MB for codebase_memory on every repo. That figure covers only the Python worker and the two idle `codebase-memory-mcp` server processes: the binary indexes in a separate child process that exits before the harness samples memory. A direct re-measurement (`scripts/cbm_ram_check.py`, `results/swe_lite/cbm_ram_check.json`) samples that child while it runs:

| Repo | Harness figure (MB) | Indexer child peak (MB) | True peak, upper bound (MB) |
|---|---|---|---|
| psf/requests | 59.9 | 111.0 | 170.9 |
| sympy/sympy | 60.0 | 953.8 | 1013.8 |

The other drivers either run in the worker process (bm25, dense, OmniGraph), or have their short-lived children sampled by the driver (graphify), so their figures stand. graphify's figure sums the peaks of its parallel AST workers, which makes it an upper bound.

### Published reference rows (not run by us; not paired; not part of any test)

These numbers are copied from the papers: LocAgent, arXiv 2503.09089, Tables 4 and 5; RepoGraph, arXiv 2410.14684, Tables 2 and 3.

They are not directly comparable to the table above:
- **Different instances:** LocAgent's N is all 274 instances, including our 50 dev instances.
- **LLM cost:** the agent rows spend LLM calls on every instance.
- **Different metric:** RepoGraph reports patch edit-location coverage, not Acc@k.
- **A consistency check:** LocAgent's own BM25 row (61.7 File Acc@5, 36.9 Function Acc@10) agrees with our BM25 on the blind 224 to within about 2 points.

| Published system (N = 274, includes our dev split) | File Acc@1 | File Acc@3 | File Acc@5 | Module Acc@5 | Module Acc@10 | Function Acc@5 | Function Acc@10 | Cost per instance |
|---|---|---|---|---|---|---|---|---|
| LocAgent, Claude-3.5 | 77.74 | 91.97 | 94.16 | 86.50 | 87.59 | 73.36 | 77.37 | $0.66 |
| LocAgent, Qwen2.5-32B (fine-tuned) | 75.91 | 90.51 | 92.70 | 85.77 | 87.23 | 71.90 | 77.01 | $0.09 |
| LocAgent, Qwen2.5-7B (fine-tuned) | 70.80 | 84.67 | 88.32 | 81.02 | 82.85 | 64.23 | 71.53 | $0.05 |
| CodeRankEmbed (retrieval, as reported by LocAgent) | 52.55 | 77.74 | 84.67 | 71.90 | 78.83 | 51.82 | 58.76 | $0 |
| BM25 (as reported by LocAgent) | 38.69 | 51.82 | 61.68 | 45.26 | 52.92 | 31.75 | 36.86 | $0 |

| RepoGraph (different metric: patch edits a superset of gold locations; N = 300) | File % | Function % | Avg cost |
|---|---|---|---|
| Agentless + RepoGraph, GPT-4o | 74.3 | 54.0 | $0.39 |
| Agentless, GPT-4o | 68.7 | 51.0 | $0.34 |
| SWE-agent + RepoGraph, GPT-4o | 67.3 | 49.3 | $2.69 |

## 2. Preregistered primary analysis (Holm–Bonferroni across 24 tests)

**Result:** 23 of 24 primary comparisons are significant at family-wise α = 0.05.

**Design:**
- Comparisons: each OmniGraph mode against each baseline, on File Acc@5, Module Acc@10 and Function Acc@10.
- Test: an exact McNemar test on the paired binary outcomes.
- Effect sizes: paired mean differences, with percentile bootstrap 95% CIs (10,000 joint resamples, seed 42).

**Robustness:** the same 23/24 pattern, with the same single non-significant test, holds in both preregistered sensitivity analyses:
- patch-derived gold (`results/swe_lite/stats_patch.md`)
- the 221 instances of 8,000 characters or less (`results/swe_lite/stats_official_le8000.md`)

![Paired differences](charts/paired_differences.svg)

Filled blue: the preregistered primary tests. Hollow gray: the post-hoc tests-dropped reference rows (section 3).

| OmniGraph mode | Baseline | Endpoint | OmniGraph | Baseline | Diff [95% CI] | Exact McNemar p | Holm p | Significant |
|---|---|---|---|---|---|---|---|---|
| omnigraph_brief | bm25 | file Acc@5 | 0.728 | 0.634 | +0.094 [+0.027, +0.161] | 0.0099 | 0.0222 | yes |
| omnigraph_brief | bm25 | module Acc@10 | 0.692 | 0.500 | +0.192 [+0.125, +0.259] | 0.0000 | 0.0000 | yes |
| omnigraph_brief | bm25 | function Acc@10 | 0.473 | 0.353 | +0.121 [+0.054, +0.188] | 0.0007 | 0.0051 | yes |
| omnigraph_brief | dense | file Acc@5 | 0.728 | 0.683 | +0.045 [-0.022, +0.112] | 0.2288 | 0.2288 | **no** |
| omnigraph_brief | dense | module Acc@10 | 0.692 | 0.554 | +0.138 [+0.076, +0.201] | 0.0000 | 0.0002 | yes |
| omnigraph_brief | dense | function Acc@10 | 0.473 | 0.371 | +0.103 [+0.036, +0.170] | 0.0044 | 0.0222 | yes |
| omnigraph_brief | codebase_memory | file Acc@5 | 0.728 | 0.420 | +0.308 [+0.241, +0.379] | 0.0000 | 0.0000 | yes |
| omnigraph_brief | codebase_memory | module Acc@10 | 0.692 | 0.384 | +0.308 [+0.241, +0.375] | 0.0000 | 0.0000 | yes |
| omnigraph_brief | codebase_memory | function Acc@10 | 0.473 | 0.196 | +0.277 [+0.205, +0.344] | 0.0000 | 0.0000 | yes |
| omnigraph_brief | graphify | file Acc@5 | 0.728 | 0.549 | +0.179 [+0.107, +0.250] | 0.0000 | 0.0000 | yes |
| omnigraph_brief | graphify | module Acc@10 | 0.692 | 0.433 | +0.259 [+0.183, +0.335] | 0.0000 | 0.0000 | yes |
| omnigraph_brief | graphify | function Acc@10 | 0.473 | 0.165 | +0.308 [+0.241, +0.375] | 0.0000 | 0.0000 | yes |
| omnigraph_search | bm25 | file Acc@5 | 0.781 | 0.634 | +0.147 [+0.085, +0.214] | 0.0000 | 0.0002 | yes |
| omnigraph_search | bm25 | module Acc@10 | 0.696 | 0.500 | +0.196 [+0.129, +0.263] | 0.0000 | 0.0000 | yes |
| omnigraph_search | bm25 | function Acc@10 | 0.469 | 0.353 | +0.116 [+0.054, +0.179] | 0.0011 | 0.0064 | yes |
| omnigraph_search | dense | file Acc@5 | 0.781 | 0.683 | +0.098 [+0.031, +0.165] | 0.0046 | 0.0222 | yes |
| omnigraph_search | dense | module Acc@10 | 0.696 | 0.554 | +0.143 [+0.080, +0.205] | 0.0000 | 0.0001 | yes |
| omnigraph_search | dense | function Acc@10 | 0.469 | 0.371 | +0.098 [+0.036, +0.161] | 0.0046 | 0.0222 | yes |
| omnigraph_search | codebase_memory | file Acc@5 | 0.781 | 0.420 | +0.362 [+0.295, +0.429] | 0.0000 | 0.0000 | yes |
| omnigraph_search | codebase_memory | module Acc@10 | 0.696 | 0.384 | +0.312 [+0.246, +0.379] | 0.0000 | 0.0000 | yes |
| omnigraph_search | codebase_memory | function Acc@10 | 0.469 | 0.196 | +0.272 [+0.205, +0.339] | 0.0000 | 0.0000 | yes |
| omnigraph_search | graphify | file Acc@5 | 0.781 | 0.549 | +0.232 [+0.161, +0.304] | 0.0000 | 0.0000 | yes |
| omnigraph_search | graphify | module Acc@10 | 0.696 | 0.433 | +0.263 [+0.192, +0.335] | 0.0000 | 0.0000 | yes |
| omnigraph_search | graphify | function Acc@10 | 0.469 | 0.165 | +0.304 [+0.237, +0.371] | 0.0000 | 0.0000 | yes |

## 3. Post-hoc fairness check: baselines with test files dropped

OmniGraph v1.3 demotes test files, while the lexical and dense baselines rank them freely. To see how much of the gap comes from that one rule, every baseline was re-scored with test paths removed from its ranking. The rule used is `is_test_path`, the same one the patch gold uses.

This was not preregistered as a hypothesis (deviation 5 added it as a reference). It is outside the Holm family, and its p-values are descriptive.

OmniGraph beats the baselines as they actually run. Against baselines given the same "ignore test files" rule, it reliably wins only at module level:

- **Module level:** the lead holds. Module Acc@10 stays about +0.12 to +0.14 ahead of tests-dropped bm25 and dense, and every CI excludes 0.
- **Function level:** the lead shrinks to about +0.05 to +0.07, and every CI touches or crosses 0.
- **File level:** omnigraph_search keeps a small edge over tests-dropped bm25. It is level with tests-dropped dense, and omnigraph_brief is slightly behind dense.

Most of OmniGraph's file- and function-level lead over bm25 and dense is test demotion. codebase_memory and graphify stay well behind even with tests dropped (see `results/swe_lite/stats_official.md`).

| OmniGraph mode | Baseline | Endpoint | OmniGraph | Baseline | Diff [95% CI] | Exact McNemar p | Note |
|---|---|---|---|---|---|---|---|---|
| omnigraph_brief | bm25 (tests-dropped) | file Acc@5 | 0.728 | 0.710 | +0.018 [-0.049, +0.085] | 0.6940 | post-hoc, no Holm |
| omnigraph_brief | bm25 (tests-dropped) | module Acc@10 | 0.692 | 0.554 | +0.138 [+0.076, +0.201] | 0.0000 | post-hoc, no Holm |
| omnigraph_brief | bm25 (tests-dropped) | function Acc@10 | 0.473 | 0.415 | +0.058 [-0.009, +0.125] | 0.1237 | post-hoc, no Holm |
| omnigraph_brief | dense (tests-dropped) | file Acc@5 | 0.728 | 0.772 | -0.045 [-0.103, +0.013] | 0.1742 | post-hoc, no Holm |
| omnigraph_brief | dense (tests-dropped) | module Acc@10 | 0.692 | 0.576 | +0.116 [+0.054, +0.179] | 0.0004 | post-hoc, no Holm |
| omnigraph_brief | dense (tests-dropped) | function Acc@10 | 0.473 | 0.406 | +0.067 [+0.000, +0.134] | 0.0722 | post-hoc, no Holm |
| omnigraph_search | bm25 (tests-dropped) | file Acc@5 | 0.781 | 0.710 | +0.071 [+0.009, +0.134] | 0.0365 | post-hoc, no Holm |
| omnigraph_search | bm25 (tests-dropped) | module Acc@10 | 0.696 | 0.554 | +0.143 [+0.080, +0.210] | 0.0000 | post-hoc, no Holm |
| omnigraph_search | bm25 (tests-dropped) | function Acc@10 | 0.469 | 0.415 | +0.054 [-0.013, +0.121] | 0.1550 | post-hoc, no Holm |
| omnigraph_search | dense (tests-dropped) | file Acc@5 | 0.781 | 0.772 | +0.009 [-0.049, +0.067] | 0.8804 | post-hoc, no Holm |
| omnigraph_search | dense (tests-dropped) | module Acc@10 | 0.696 | 0.576 | +0.121 [+0.058, +0.183] | 0.0003 | post-hoc, no Holm |
| omnigraph_search | dense (tests-dropped) | function Acc@10 | 0.469 | 0.406 | +0.062 [+0.000, +0.125] | 0.0814 | post-hoc, no Holm |

## 4. Breakdowns

Each cell is `File Acc@5 / Function Acc@10`. Function-level n can be smaller than the slice n, because instances with no gold function are skipped at that level.

### Per repository

![Per repo](charts/per_repo_file_acc5.svg)

| Slice | n | omnigraph_search | omnigraph_brief | bm25 | dense | codebase_memory | graphify |
|---|---|---|---|---|---|---|---|
| django/django | 83 | 0.76 / 0.51 | 0.73 / 0.45 | 0.57 / 0.34 | 0.66 / 0.41 | 0.39 / 0.18 | 0.61 / 0.19 |
| sympy/sympy | 54 | 0.81 / 0.44 | 0.67 / 0.44 | 0.67 / 0.28 | 0.72 / 0.41 | 0.43 / 0.20 | 0.57 / 0.17 |
| matplotlib/matplotlib | 18 | 0.83 / 0.44 | 0.83 / 0.56 | 0.61 / 0.50 | 0.67 / 0.28 | 0.44 / 0.17 | 0.33 / 0.11 |
| scikit-learn/scikit-learn | 18 | 0.94 / 0.56 | 0.89 / 0.56 | 0.83 / 0.44 | 0.72 / 0.28 | 0.56 / 0.39 | 0.39 / 0.17 |
| pytest-dev/pytest | 13 | 0.69 / 0.38 | 0.62 / 0.46 | 0.46 / 0.31 | 0.54 / 0.31 | 0.31 / 0.08 | 0.38 / 0.08 |
| sphinx-doc/sphinx | 13 | 0.54 / 0.23 | 0.54 / 0.31 | 0.54 / 0.23 | 0.85 / 0.38 | 0.38 / 0.08 | 0.54 / 0.00 |
| astropy/astropy | 5 | 1.00 / 0.80 | 1.00 / 0.80 | 0.80 / 0.40 | 0.80 / 0.40 | 0.60 / 0.20 | 0.40 / 0.00 |
| psf/requests | 5 | 0.80 / 0.40 | 0.80 / 0.60 | 1.00 / 0.60 | 1.00 / 0.40 | 0.60 / 0.40 | 0.60 / 0.40 |
| pylint-dev/pylint | 5 | 0.60 / 0.60 | 0.60 / 0.60 | 0.60 / 0.60 | 0.40 / 0.40 | 0.00 / 0.00 | 0.60 / 0.20 |
| pydata/xarray | 4 | 0.75 / 0.25 | 0.75 / 0.50 | 0.50 / 0.25 | 0.50 / 0.00 | 0.50 / 0.25 | 0.50 / 0.00 |
| mwaskom/seaborn | 3 | 0.67 / 0.00 | 0.67 / 0.00 | 1.00 / 0.67 | 0.33 / 0.00 | 0.67 / 0.00 | 1.00 / 0.33 |
| pallets/flask | 3 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 0.33 | 0.67 / 0.67 | 0.67 / 0.67 | 1.00 / 0.67 |

### Gold patches touching one function versus several

SWE-bench Lite admits only patches that touch exactly one file, so all 224 gold patches here are single-file and a single- versus multi-file slice would be empty. The slice below splits instead on how many gold functions the patch touches. With 2 or more gold functions, strict Function Acc@10 needs every one of them in the top 10.

| Slice | n | omnigraph_search | omnigraph_brief | bm25 | dense | codebase_memory | graphify |
|---|---|---|---|---|---|---|---|
| 1 gold function | 196 | 0.79 / 0.51 | 0.73 / 0.52 | 0.62 / 0.38 | 0.68 / 0.41 | 0.42 / 0.21 | 0.55 / 0.19 |
| 2+ gold functions | 28 | 0.75 / 0.18 | 0.68 / 0.18 | 0.71 / 0.14 | 0.71 / 0.11 | 0.43 / 0.11 | 0.54 / 0.00 |

## 5. Failure taxonomy: omnigraph_search misses at File Acc@5

omnigraph_search failed File Acc@5 on 49 of 224 instances.

**Method:** each miss is categorised by rule, not by hand:
- **Near miss:** the gold file is ranked 6–20.
- **Not retrieved:** the gold file is not in the top 20. These are split by whether the issue text names the gold file, or a gold function or class (4 or more characters, as a whole word).

| Category | Misses | Share |
|---|---|---|
| not retrieved, no lexical anchor | 28 | 57% |
| near miss (rank 6-20) | 14 | 29% |
| not retrieved, issue names the location | 7 | 14% |

The table below lists 20 misses drawn at random with seed 42, and which baselines did get File Acc@5 on each.

| Instance | Gold files | First gold file rank | Issue names file/symbol | Baselines with File Acc@5 | Category |
|---|---|---|---|---|---|
| django__django-12125 | 1 | >20 | yes | - | not retrieved, issue names the location |
| django__django-12308 | 1 | >20 | yes | - | not retrieved, issue names the location |
| django__django-13158 | 1 | 6 | no | - | near miss (rank 6-20) |
| django__django-13265 | 1 | >20 | no | bm25 | not retrieved, no lexical anchor |
| django__django-13590 | 1 | >20 | yes | bm25, dense, graphify | not retrieved, issue names the location |
| django__django-13710 | 1 | 7 | no | bm25, dense, graphify | near miss (rank 6-20) |
| django__django-15388 | 1 | >20 | no | - | not retrieved, no lexical anchor |
| django__django-15814 | 1 | >20 | yes | - | not retrieved, issue names the location |
| django__django-16046 | 1 | >20 | yes | dense, graphify | not retrieved, issue names the location |
| django__django-16400 | 1 | >20 | no | - | not retrieved, no lexical anchor |
| pylint-dev__pylint-7080 | 1 | >20 | no | - | not retrieved, no lexical anchor |
| sphinx-doc__sphinx-7738 | 1 | >20 | no | dense | not retrieved, no lexical anchor |
| sphinx-doc__sphinx-7975 | 1 | >20 | no | bm25, dense | not retrieved, no lexical anchor |
| sphinx-doc__sphinx-8435 | 1 | 9 | no | bm25, dense, graphify | near miss (rank 6-20) |
| sympy__sympy-11897 | 1 | 9 | no | bm25, dense | near miss (rank 6-20) |
| sympy__sympy-12236 | 1 | >20 | no | - | not retrieved, no lexical anchor |
| sympy__sympy-12419 | 1 | 7 | no | graphify | near miss (rank 6-20) |
| sympy__sympy-13895 | 1 | >20 | no | graphify | not retrieved, no lexical anchor |
| sympy__sympy-18087 | 1 | >20 | no | - | not retrieved, no lexical anchor |
| sympy__sympy-20322 | 1 | >20 | no | - | not retrieved, no lexical anchor |

## Reproduce

```powershell
uv run python -m bench.run --dataset swe_lite --exclude results\swe_lite\dev_split.txt --report                # stats_official.*
uv run python -m bench.run --dataset swe_lite --exclude results\swe_lite\dev_split.txt --report --gold patch   # stats_patch.*
uv run python -m bench.stats --dataset swe_lite --exclude results\swe_lite\dev_split.txt --max-chars 8000 --out results\swe_lite\stats_official_le8000.md --rows bm25=results\swe_lite\bm25.jsonl dense=results\swe_lite\dense.jsonl codebase_memory=results\swe_lite\codebase_memory.jsonl graphify=results\swe_lite\graphify.jsonl omnigraph_brief=results\swe_lite\omnigraph_brief.jsonl omnigraph_search=results\swe_lite\omnigraph_search.jsonl
$env:PYTHONPATH = "."; uv run python scripts\cbm_ram_check.py
uv run python -m bench.exp1                                                                                     # this report and its charts
```
