# Track 1 report: SWE-bench Lite localization arena, 5 conditions

100 runs = 20 instances x 5 conditions; errors 0, timeouts 0. Model claude-sonnet-5-5, subscription auth, one attempt per cell. Generated from `results/arena/swe_lite_track1.jsonl` by `uv run python -m bench.arena_report --out results/arena/swe_lite_track1.jsonl` (full per-run audit: `swe_lite_track1_audit.md`).

## Condition means (n = 20 each)

| metric | C0 no tool | C1 codebase-memory-mcp | C2 graphify (MCP) | C3 OmniGraph MCP | C6 OmniGraph CLI skill |
|---|---|---|---|---|---|
| total tokens | 37,939 | 102,329 | 62,189 | 58,475 | 46,832 |
| non-cached tokens | 12,717 | 15,439 | 15,323 | 12,525 | 13,643 |
| 1st-turn prompt | 8,538 | 17,444 | 12,238 | 14,112 | 8,904 |
| turns | 4.40 | 5.85 | 5.10 | 4.40 | 3.95 |
| whole-file reads | 0.30 | 0.20 | 0.25 | 0.10 | 0.00 |
| File@5 | 1.00 | 1.00 | 1.00 | 1.00 | 0.95 |
| Fn@5 | 1.00 | 0.95 | 0.95 | 0.90 | 0.90 |

## Preregistered tests with Holm adjustment (verbatim from the audit)

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| C1 | C0 | total_tokens | 20 | 1.023e+05 | 3.794e+04 | +6.439e+04 [+5.549e+04, +7.495e+04] | wilcoxon | 0.0000 | 0.0000 |
| C1 | C0 | turns | 20 | 5.85 | 4.4 | +1.45 [+0.6, +2.3] | wilcoxon | 0.0057 | 0.0514 |
| C1 | C0 | file_acc@5 | 20 | 1 | 1 | +0 [+0, +0] | mcnemar_exact | 1.0000 | 1.0000 |
| C1 | C0 | func_acc@5 | 20 | 0.95 | 1 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | 1.0000 |
| C2 | C0 | total_tokens | 20 | 6.219e+04 | 3.794e+04 | +2.425e+04 [+2.04e+04, +2.839e+04] | wilcoxon | 0.0000 | 0.0000 |
| C2 | C0 | turns | 20 | 5.1 | 4.4 | +0.7 [+0.2, +1.25] | wilcoxon | 0.0183 | 0.1461 |
| C2 | C0 | file_acc@5 | 20 | 1 | 1 | +0 [+0, +0] | mcnemar_exact | 1.0000 | 1.0000 |
| C2 | C0 | func_acc@5 | 20 | 0.95 | 1 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | 1.0000 |
| C3 | C0 | total_tokens | 20 | 5.848e+04 | 3.794e+04 | +2.054e+04 [+1.545e+04, +2.543e+04] | wilcoxon | 0.0000 | 0.0001 |
| C3 | C0 | turns | 20 | 4.4 | 4.4 | +0 [-0.7, +0.75] | wilcoxon | 0.9233 | 1.0000 |
| C3 | C0 | file_acc@5 | 20 | 1 | 1 | +0 [+0, +0] | mcnemar_exact | 1.0000 | 1.0000 |
| C3 | C0 | func_acc@5 | 20 | 0.9 | 1 | -0.1 [-0.25, +0] | mcnemar_exact | 0.5000 | 1.0000 |
| C3 | C1 | total_tokens | 20 | 5.848e+04 | 1.023e+05 | -4.385e+04 [-5.367e+04, -3.516e+04] | wilcoxon | 0.0000 | secondary |
| C3 | C1 | turns | 20 | 4.4 | 5.85 | -1.45 [-2.2, -0.65] | wilcoxon | 0.0027 | secondary |
| C3 | C1 | file_acc@5 | 20 | 1 | 1 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C3 | C1 | func_acc@5 | 20 | 0.9 | 0.95 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | secondary |
| C3 | C2 | total_tokens | 20 | 5.848e+04 | 6.219e+04 | -3714 [-8828, +1422] | wilcoxon | 0.3884 | secondary |
| C3 | C2 | turns | 20 | 4.4 | 5.1 | -0.7 [-1.35, +0.1] | wilcoxon | 0.0201 | secondary |
| C3 | C2 | file_acc@5 | 20 | 1 | 1 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C3 | C2 | func_acc@5 | 20 | 0.9 | 0.95 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | secondary |
| C1 | C0 | non_cached_tokens | 20 | 1.544e+04 | 1.272e+04 | +2722 [+1505, +3922] | wilcoxon | 0.0007 | secondary |
| C1 | C0 | first_turn_prompt_tokens | 20 | 1.744e+04 | 8538 | +8905 [+8903, +8908] | wilcoxon | 0.0001 | secondary |
| C1 | C0 | wall_seconds | 20 | 19.08 | 13.71 | +5.365 [+4.06, +6.84] | wilcoxon | 0.0001 | secondary |
| C1 | C0 | file_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C1 | C0 | func_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C2 | C0 | non_cached_tokens | 20 | 1.532e+04 | 1.272e+04 | +2606 [+1203, +3879] | wilcoxon | 0.0037 | secondary |
| C2 | C0 | first_turn_prompt_tokens | 20 | 1.224e+04 | 8538 | +3700 [+3698, +3703] | wilcoxon | 0.0001 | secondary |
| C2 | C0 | wall_seconds | 20 | 17.57 | 13.71 | +3.85 [+2.945, +4.81] | wilcoxon | 0.0000 | secondary |
| C2 | C0 | file_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C2 | C0 | func_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C3 | C0 | non_cached_tokens | 20 | 1.253e+04 | 1.272e+04 | -191.8 [-1550, +1372] | wilcoxon | 0.3488 | secondary |
| C3 | C0 | first_turn_prompt_tokens | 20 | 1.411e+04 | 8538 | +5574 [+5572, +5577] | wilcoxon | 0.0001 | secondary |
| C3 | C0 | wall_seconds | 20 | 16.68 | 13.71 | +2.965 [+1.395, +4.94] | wilcoxon | 0.0010 | secondary |
| C3 | C0 | file_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C3 | C0 | func_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |

### Addendum: C6 (PREREGISTRATION_ARENA.md section 9)

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| C6 | C3 | total_tokens | 20 | 4.683e+04 | 5.848e+04 | -1.164e+04 [-1.477e+04, -8331] | wilcoxon | 0.0000 | 0.0001 |
| C6 | C3 | non_cached_tokens | 20 | 1.364e+04 | 1.253e+04 | +1118 [+36.25, +2400] | wilcoxon | 0.1327 | 0.2655 |
| C6 | C0 | total_tokens | 20 | 4.683e+04 | 3.794e+04 | +8893 [+3425, +1.439e+04] | wilcoxon | 0.0083 | 0.0249 |
| C6 | C0 | non_cached_tokens | 20 | 1.364e+04 | 1.272e+04 | +926.1 [-332.4, +2285] | wilcoxon | 0.1429 | 0.2655 |
| C6 | C3 | file_acc@5 | 20 | 0.95 | 1 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | secondary |
| C6 | C3 | func_acc@5 | 20 | 0.9 | 0.9 | +0 [-0.15, +0.15] | mcnemar_exact | 1.0000 | secondary |
| C6 | C3 | turns | 20 | 3.95 | 4.4 | -0.45 [-1.35, +0.25] | wilcoxon | 0.3359 | secondary |
| C6 | C3 | first_turn_prompt_tokens | 20 | 8904 | 1.411e+04 | -5208 [-5208, -5208] | wilcoxon | 0.0000 | secondary |
| C6 | C0 | file_acc@5 | 20 | 0.95 | 1 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | secondary |
| C6 | C0 | func_acc@5 | 20 | 0.9 | 1 | -0.1 [-0.25, +0] | mcnemar_exact | 0.5000 | secondary |
| C6 | C0 | turns | 20 | 3.95 | 4.4 | -0.45 [-1.1, +0.2] | wilcoxon | 0.1733 | secondary |
| C6 | C0 | first_turn_prompt_tokens | 20 | 8904 | 8538 | +366.3 [+363.8, +369] | wilcoxon | 0.0001 | secondary |

## Caveats

- OmniGraph commit differs by condition: C3 ran on 81d5d58 (v1.3), C6 on 9af9319 (v1.3.2), so C6 vs C3 mixes the interface change (CLI skill vs MCP) with v1.3 -> v1.3.2 retrieval changes.
- Localization is near ceiling for every condition (File@5 0.95-1.00), so accuracy tests have no power; the token comparisons are the informative ones.
- One attempt per cell; `p_holm` is reported only for the preregistered primary families, others are secondary.
