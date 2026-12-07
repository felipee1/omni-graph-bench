# Polyglot arena, Phase 2 results

28 runs from `phase2.jsonl`. Means per condition.

| condition | n | service_precision | service_recall | service_f1 | file_precision | file_recall | file_f1 | func_precision | func_recall | func_f1 | complete_impact |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 7 | 1.0 | 1.0 | 1.0 | 1.0 | 0.893 | 0.939 | 0.98 | 1.0 | 0.989 | 4/7 |
| C1 | 7 | 1.0 | 1.0 | 1.0 | 1.0 | 0.929 | 0.959 | 0.967 | 1.0 | 0.982 | 5/7 |
| C2 | 7 | 1.0 | 1.0 | 1.0 | 1.0 | 0.9 | 0.943 | 1.0 | 1.0 | 1.0 | 4/7 |
| C3 | 7 | 1.0 | 1.0 | 1.0 | 1.0 | 0.829 | 0.902 | 1.0 | 1.0 | 1.0 | 2/7 |

| condition | total_tokens | non_cached_tokens | turns | grep_glob_calls | read_calls | mcp_calls | mcp_errors | wall_seconds |
|---|---|---|---|---|---|---|---|---|
| C0 | 70104 | 23255 | 6 | 2 | 1 | 0 | 0 | 19 |
| C1 | 173254 | 30205 | 10 | 2 | 3 | 2 | 0 | 28 |
| C2 | 98664 | 24869 | 7 | 2 | 2 | 1 | 0 | 20 |
| C3 | 91933 | 18646 | 6 | 1 | 1 | 2 | 0 | 22 |

## Function F1 / complete impact per task

| task | C0 | C1 | C2 | C3 |
|---|---|---|---|---|
| T1 | 1.00 / no | 1.00 / no | 1.00 / no | 1.00 / no |
| T2 | 0.92 / yes | 0.92 / yes | 1.00 / no | 1.00 / no |
| T3 | 1.00 / yes | 1.00 / yes | 1.00 / yes | 1.00 / no |
| T4 | 1.00 / yes | 1.00 / yes | 1.00 / yes | 1.00 / yes |
| T5 | 1.00 / no | 1.00 / no | 1.00 / no | 1.00 / no |
| T6 | 1.00 / yes | 0.95 / yes | 1.00 / yes | 1.00 / yes |
| T7 | 1.00 / no | 1.00 / yes | 1.00 / yes | 1.00 / no |

## Missed services per run

- T1 C0: none
- T1 C1: none
- T1 C2: none
- T1 C3: none
- T2 C0: none
- T2 C1: none
- T2 C2: none
- T2 C3: none
- T3 C0: none
- T3 C1: none
- T3 C2: none
- T3 C3: none
- T4 C0: none
- T4 C1: none
- T4 C2: none
- T4 C3: none
- T5 C0: none
- T5 C1: none
- T5 C2: none
- T5 C3: none
- T6 C0: none
- T6 C1: none
- T6 C2: none
- T6 C3: none
- T7 C0: none
- T7 C1: none
- T7 C2: none
- T7 C3: none
