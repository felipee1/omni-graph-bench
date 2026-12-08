# Preregistration: Experiment 4, Code-STALE (AST-anchored knowledge staleness, $0 LLM)

Frozen before sampling or running. Runner: `bench/code_stale.py`. No model calls.

## Question

When a commit changes a file, does a knowledge claim anchored to one function in that file become `stale` exactly
when that function's executable logic changed, and stay valid otherwise?

## Cases (50 real commits)

- Repositories: the cached mirrors in `.cache/repos/` of `django/django`, `psf/requests`, `pallets/flask`,
  `pytest-dev/pytest` and `sphinx-doc/sphinx` (Python). The mirror HEAD SHA of each is recorded in the manifest.
- Commits: `git log --first-parent --no-merges --since=2019-01-01 HEAD`, newest first, at most 4,000 per repository.
  Files: changed `.py` files whose path has no `test` or `migrations` segment, that parse with Python's `ast` at both
  the parent (`base_sha`) and the commit (`head_sha`), and are at most 200 kB.
- Symbols: top-level functions and methods of top-level classes (`name` or `Class.name`), present at both SHAs.
- **Ground truth (independent of OmniGraph):** for each symbol, `logic` = `ast.dump` of the definition with its
  leading docstring removed (comments are not in the `ast`); `text` = its exact source segment.
  - **Positive, `logic_change`:** exactly one symbol of the file has a different `logic` dump; that symbol is the anchor.
  - **Negative, `format_only`:** the anchor's `text` differs but its `logic` dump is equal (comment, docstring,
    whitespace or formatting edit to the anchored function).
  - **Negative, `other_symbol`:** some other symbol of the same file has a different `logic` dump and the anchor's
    `text` is byte-identical.
- Quotas: 25 `logic_change`, 13 `format_only`, 12 `other_symbol`. At most one case per (commit, category). Cases
  are drawn round-robin over the five repositories in the order above, newest commit first; within a commit the
  symbol is the first in sorted order. A repository with no candidate left is skipped in the round-robin.
- Eligibility checked before any outcome: OmniGraph must index the anchor key `<case>:<path>#<symbol>` at
  `base_sha`. A candidate whose key is not indexed is replaced by the next candidate and counted in the report.
- The manifest `results/code_stale/manifest.jsonl` is written before any evaluation.

## Systems

1. **Static memory (`CLAUDE.md`, no invalidation):** never invalidates.
2. **File hash:** invalidates when the SHA-256 of the anchor's file differs between `base_sha` and `head_sha`.
3. **OmniGraph v1.4.0** (omni-graph-v2 `aa6be3a`): one environment, one project per case holding only the anchored
   file at its repository path at `base_sha`; a confirmed claim anchored to the symbol; then the file is replaced by
   its `head_sha` version and the environment is synced. Invalidated = the claim's state is `stale` after sync.

## Metrics

Positive class = invalidated. Precision, recall, F1, false-invalidation rate (FIR = invalidated negatives /
negatives), overall and per negative category, with Wilson 95% intervals. Median and P95 wall time of the
per-case sync. No hypothesis test: systems 1 and 2 are deterministic reference points.

## Expectations stated before running

- Static memory: recall 0, FIR 0. File hash: recall 1, FIR 1 (every case changes the file).
- OmniGraph: recall at least 0.9 and FIR at most 0.1. Any miss or false invalidation is reported per case.

## Known limitations

- Python only: the labeller is Python's own `ast`, which keeps labels independent of OmniGraph's tree-sitter
  hashing. Other languages are covered only by OmniGraph's own fixture test (UC37).
- Single-file projects: they isolate the anchoring mechanism; sync latency is for a one-file project, not a full
  repository.
- `ast.dump` treats some semantics-preserving rewrites (for example a renamed local variable) as logic changes; such
  a case counts as positive.
