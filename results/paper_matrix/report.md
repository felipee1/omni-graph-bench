# Paper matrix report: `results/paper_matrix/runs.jsonl`

81 graded runs, 0 infrastructure failures (not graded, retried on resume). Bootstrap pairs are (case, repeat); 10,000 resamples, seed 42. Total tokens = input + cache reads + output (+ cache writes for Claude); non-cached = input + output (+ cache writes for Claude).

## agy / gemini-4-hydrogen-medium (reported model: gemini-4-hydrogen-medium; omni-graph 1.4.1)

| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls | MCP calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 9 | 9/9 | 5.00 | 1,433,894 ± 1,382,889 | 665,945 | 123,027 | 34.3 | 0.0 | 0.0 | 0/9 | 149 |
| C3 | 9 | 9/9 | 5.00 | 1,345,184 ± 1,268,733 | 864,523 | 124,914 | 26.6 | 0.0 | 8.9 | 0/9 | 149 |
| C6 | 9 | 9/9 | 5.00 | 1,381,056 ± 1,063,505 | 1,009,732 | 116,237 | 26.1 | 11.9 | 0.0 | 9/9 | 135 |

| comparison | metric | pairs | mean difference | 95% bootstrap CI |
|---|---|---|---|---|
| C6 - C0 | total_tokens | 9 | -52,837.44 | [-417,759.44, +266,344.00] |
| C6 - C0 | non_cached_tokens | 9 | -6,790.67 | [-25,568.89, +10,187.22] |
| C6 - C0 | score | 9 | +0.00 | [+0.00, +0.00] |
| C6 - C3 | total_tokens | 9 | +35,872.67 | [-277,508.67, +315,681.78] |
| C6 - C3 | non_cached_tokens | 9 | -8,677.11 | [-42,713.67, +14,658.89] |
| C6 - C3 | score | 9 | +0.00 | [+0.00, +0.00] |

## claude / haiku (reported model: claude-haiku-5-5; omni-graph 1.4.1)

| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls | MCP calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 9 | 7/9 | 4.78 | 711,656 ± 823,383 | 399,390 | 54,120 | 21.1 | 0.0 | 0.0 | 0/9 | 169 |
| C3 | 9 | 7/9 | 4.67 | 1,086,244 ± 1,093,127 | 578,065 | 68,400 | 30.0 | 0.0 | 4.4 | 0/9 | 87 |
| C6 | 9 | 6/9 | 4.67 | 609,802 ± 395,911 | 461,314 | 51,023 | 22.8 | 9.6 | 0.0 | 9/9 | 88 |

| comparison | metric | pairs | mean difference | 95% bootstrap CI |
|---|---|---|---|---|
| C6 - C0 | total_tokens | 9 | -101,854.44 | [-420,336.44, +145,394.89] |
| C6 - C0 | non_cached_tokens | 9 | -3,097.11 | [-17,842.11, +14,278.33] |
| C6 - C0 | score | 9 | -0.11 | [-0.33, +0.00] |
| C6 - C3 | total_tokens | 9 | -476,441.78 | [-1,038,130.33, -21,725.56] |
| C6 - C3 | non_cached_tokens | 9 | -17,377.22 | [-36,193.00, -2,395.22] |
| C6 - C3 | score | 9 | +0.00 | [-0.33, +0.33] |

## claude / sonnet (reported model: claude-sonnet-5-5; omni-graph 1.4.1)

| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls | MCP calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 9 | 9/9 | 5.00 | 325,642 ± 293,009 | 147,754 | 50,531 | 10.7 | 0.0 | 0.0 | 0/9 | 111 |
| C3 | 9 | 8/9 | 4.89 | 356,521 ± 281,607 | 236,072 | 44,393 | 10.7 | 0.0 | 1.2 | 0/9 | 67 |
| C6 | 9 | 7/9 | 4.78 | 319,933 ± 254,601 | 236,389 | 48,491 | 12.1 | 6.1 | 0.0 | 9/9 | 56 |

| comparison | metric | pairs | mean difference | 95% bootstrap CI |
|---|---|---|---|---|
| C6 - C0 | total_tokens | 9 | -5,709.33 | [-133,814.67, +99,874.11] |
| C6 - C0 | non_cached_tokens | 9 | -2,039.78 | [-5,978.33, +2,351.33] |
| C6 - C0 | score | 9 | -0.22 | [-0.56, +0.00] |
| C6 - C3 | total_tokens | 9 | -36,587.78 | [-130,144.22, +44,524.00] |
| C6 - C3 | non_cached_tokens | 9 | +4,098.67 | [-4,133.56, +12,173.56] |
| C6 - C3 | score | 9 | -0.11 | [-0.33, +0.00] |
