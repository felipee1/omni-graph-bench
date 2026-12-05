# Experiment 1: code localization on SWE-bench Lite (blind test set)

**Set:** the 224 LocAgent-filtered SWE-bench Lite instances outside the 50-instance dev split (`czlll/SWE-bench_Lite` @ `97f9af88`). It was run once with the versions pinned in `PREREGISTRATION.md`: OmniGraph v1.3 @ `81d5d58`, codebase-memory-mcp v0.12.1, graphifyy 0.9.126.

**Gold:** the official `edit_functions`, scored as in LocAgent.

**Run health:** every driver produced 224 rows, with 0 errors and 0 LLM tokens. codebase_memory returned 3 empty predictions, which score as misses. 3 problem statements were truncated to 8,000 characters for OmniGraph.

**Integrity:** raw rows are hashed in `results/swe_lite/MANIFEST.sha256`.

## 1. Headline

![Primary endpoints](charts/primary_endpoints.svg)

Accuracy is in %. Efficiency is per `(repo, commit)` index group, on a Ryzen 5 7600X with 15.6 GB RAM.

{headline}

† The harness logged about 60 MB for codebase_memory on every repo. That figure covers only the Python worker and the two idle `codebase-memory-mcp` server processes: the binary indexes in a separate child process that exits before the harness samples memory. A direct re-measurement (`scripts/cbm_ram_check.py`, `results/swe_lite/cbm_ram_check.json`) samples that child while it runs:

| Repo | Harness figure (MB) | Indexer child peak (MB) | True peak, upper bound (MB) |
|---|---|---|---|
{cbm}

The other drivers either run in the worker process (bm25, dense, OmniGraph), or have their short-lived children sampled by the driver (graphify), so their figures stand. graphify's figure sums the peaks of its parallel AST workers, which makes it an upper bound.

### Published reference rows (not run by us; not paired; not part of any test)

These numbers are copied from the papers: LocAgent, arXiv 2503.09089, Tables 4 and 5; RepoGraph, arXiv 2410.14684, Tables 2 and 3.

They are not directly comparable to the table above:
- **Different instances:** LocAgent's N is all 274 instances, including our 50 dev instances.
- **LLM cost:** the agent rows spend LLM calls on every instance.
- **Different metric:** RepoGraph reports patch edit-location coverage, not Acc@k.
- **A consistency check:** LocAgent's own BM25 row (61.7 File Acc@5, 36.9 Function Acc@10) agrees with our BM25 on the blind 224 to within about 2 points.

{references}

## 2. Preregistered primary analysis (Holm–Bonferroni across {total} tests)

**Result:** {significant} of {total} primary comparisons are significant at family-wise α = 0.05.

**Design:**
- Comparisons: each OmniGraph mode against each baseline, on File Acc@5, Module Acc@10 and Function Acc@10.
- Test: an exact McNemar test on the paired binary outcomes.
- Effect sizes: paired mean differences, with percentile bootstrap 95% CIs (10,000 joint resamples, seed 42).

**Robustness:** the same 23/24 pattern, with the same single non-significant test, holds in both preregistered sensitivity analyses:
- patch-derived gold (`results/swe_lite/stats_patch.md`)
- the 221 instances of 8,000 characters or less (`results/swe_lite/stats_official_le8000.md`)

![Paired differences](charts/paired_differences.svg)

Filled blue: the preregistered primary tests. Hollow gray: the post-hoc tests-dropped reference rows (section 3).

{holm}

## 3. Post-hoc fairness check: baselines with test files dropped

OmniGraph v1.3 demotes test files, while the lexical and dense baselines rank them freely. To see how much of the gap comes from that one rule, every baseline was re-scored with test paths removed from its ranking. The rule used is `is_test_path`, the same one the patch gold uses.

This was not preregistered as a hypothesis (deviation 5 added it as a reference). It is outside the Holm family, and its p-values are descriptive.

OmniGraph beats the baselines as they actually run. Against baselines given the same "ignore test files" rule, it reliably wins only at module level:

- **Module level:** the lead holds. Module Acc@10 stays about +0.12 to +0.14 ahead of tests-dropped bm25 and dense, and every CI excludes 0.
- **Function level:** the lead shrinks to about +0.05 to +0.07, and every CI touches or crosses 0.
- **File level:** omnigraph_search keeps a small edge over tests-dropped bm25. It is level with tests-dropped dense, and omnigraph_brief is slightly behind dense.

Most of OmniGraph's file- and function-level lead over bm25 and dense is test demotion. codebase_memory and graphify stay well behind even with tests dropped (see `results/swe_lite/stats_official.md`).

{posthoc}

## 4. Breakdowns

Each cell is `File Acc@5 / Function Acc@10`. Function-level n can be smaller than the slice n, because instances with no gold function are skipped at that level.

### Per repository

![Per repo](charts/per_repo_file_acc5.svg)

{repos}

### Gold patches touching one function versus several

SWE-bench Lite admits only patches that touch exactly one file, so all 224 gold patches here are single-file and a single- versus multi-file slice would be empty. The slice below splits instead on how many gold functions the patch touches. With 2 or more gold functions, strict Function Acc@10 needs every one of them in the top 10.

{patch}

## 5. Failure taxonomy: omnigraph_search misses at File Acc@5

omnigraph_search failed File Acc@5 on {n_miss} of 224 instances.

**Method:** each miss is categorised by rule, not by hand:
- **Near miss:** the gold file is ranked 6–20.
- **Not retrieved:** the gold file is not in the top 20. These are split by whether the issue text names the gold file, or a gold function or class (4 or more characters, as a whole word).

| Category | Misses | Share |
|---|---|---|
{counts}

The table below lists 20 misses drawn at random with seed 42, and which baselines did get File Acc@5 on each.

{failures}

## Reproduce

```powershell
uv run python -m bench.run --dataset swe_lite --exclude results\swe_lite\dev_split.txt --report                # stats_official.*
uv run python -m bench.run --dataset swe_lite --exclude results\swe_lite\dev_split.txt --report --gold patch   # stats_patch.*
uv run python -m bench.stats --dataset swe_lite --exclude results\swe_lite\dev_split.txt --max-chars 8000 --out results\swe_lite\stats_official_le8000.md --rows bm25=results\swe_lite\bm25.jsonl dense=results\swe_lite\dense.jsonl codebase_memory=results\swe_lite\codebase_memory.jsonl graphify=results\swe_lite\graphify.jsonl omnigraph_brief=results\swe_lite\omnigraph_brief.jsonl omnigraph_search=results\swe_lite\omnigraph_search.jsonl
$env:PYTHONPATH = "."; uv run python scripts\cbm_ram_check.py
uv run python -m bench.exp1                                                                                     # this report and its charts
```
