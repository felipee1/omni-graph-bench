# Experiment 4: Code-STALE report

50 real commits (25 logic changes, 13 format-only, 12 other-symbol); 0 candidates replaced because OmniGraph did not index the anchor at base. Preregistration: `PREREGISTRATION_CODE_STALE.md`. Raw rows: `results/code_stale/results.jsonl`. Rates with Wilson 95% intervals; positive = invalidated.

| system | TP/FN/FP/TN | precision | recall | F1 | FIR overall | FIR format_only | FIR other_symbol |
|---|---|---|---|---|---|---|---|
| Static memory (CLAUDE.md) | 0/25/0/25 | n/a (no invalidations) | 0.00 [0.00, 0.13] | 0.00 | 0.00 [0.00, 0.13] | 0.00 [0.00, 0.23] | 0.00 [0.00, 0.24] |
| File SHA-256 | 25/0/25/0 | 0.50 | 1.00 [0.87, 1.00] | 0.67 | 1.00 [0.87, 1.00] | 1.00 [0.77, 1.00] | 1.00 [0.76, 1.00] |
| OmniGraph v1.4.0 AST anchor | 25/0/0/25 | 1.00 | 1.00 [0.87, 1.00] | 1.00 | 0.00 [0.00, 0.13] | 0.00 [0.00, 0.23] | 0.00 [0.00, 0.24] |

OmniGraph per-case sync (one-file project): median 0.053 s, P95 0.128 s.

## Disagreements with the ground truth (OmniGraph)

| case | repo | category | file#symbol | state | head |
|---|---|---|---|---|---|
| none | | | | | |

## Provenance

- deviation: one OmniGraph environment per case instead of one shared environment: in the first attempt the write-time contradiction check (NLI) flagged the 50 near-identical template claims against each other and refused the commit before any outcome was measured; the manifest is unchanged
- omni_graph_version: 1.4.0
- mirror_heads: {'django/django': '5b0c26e7f6165433e212b27939e6e7940e0eb471', 'psf/requests': '3c7baaa05ab4aa49cc819ce3a819d260de19c157', 'pallets/flask': '49943b5a94413a530761350f04e896f76e8d620e', 'pytest-dev/pytest': 'f0b067d1921ab1fcb96aa484aa9ce0574e1fe8c0', 'sphinx-doc/sphinx': '5aff16e012d07a738c4590c9da01d9118dc27eaa'}

## Caveats

- Python only (the ground truth is Python's own `ast`, independent of OmniGraph's tree-sitter hashing).
- Each case is a one-file project in its own environment: this isolates the anchoring mechanism; the sync time is
  not a full-repository sync time.
- File SHA-256 invalidates every case by construction, because every sampled commit changes the anchored file.
- n = 25 per class: a perfect OmniGraph score bounds the true recall and FIR only to the Wilson intervals above
  (recall at least 0.87, FIR at most 0.13).
