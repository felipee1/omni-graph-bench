# Paper matrix report: `results/paper_matrix/smoke_v2.jsonl`

5 graded runs, 0 infrastructure failures (not graded, retried on resume). Bootstrap pairs are (case, repeat); 10,000 resamples, seed 42. Total tokens = input + cache reads + output (+ cache writes for Claude); non-cached = input + output (+ cache writes for Claude).

## agy / gemini-4-hydrogen-medium (reported model: gemini-4-hydrogen-medium; omni-graph 1.4.0)

| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls | MCP calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 1 | 1/1 | 5.00 | 352,021 ± 0 | 352,021 | 61,611 | 15.0 | 0.0 | 0.0 | 0/1 | 68 |
| C3 | 1 | 1/1 | 5.00 | 347,187 ± 0 | 347,187 | 89,500 | 12.0 | 0.0 | 16.0 | 0/1 | 72 |
| C6 | 1 | 1/1 | 5.00 | 442,132 ± 0 | 442,132 | 68,873 | 17.0 | 2.0 | 0.0 | 1/1 | 87 |

| comparison | metric | pairs | mean difference | 95% bootstrap CI |
|---|---|---|---|---|
| C6 - C0 | total_tokens | 1 | +90,111.00 | [+90,111.00, +90,111.00] |
| C6 - C0 | non_cached_tokens | 1 | +7,262.00 | [+7,262.00, +7,262.00] |
| C6 - C0 | score | 1 | +0.00 | [+0.00, +0.00] |
| C6 - C3 | total_tokens | 1 | +94,945.00 | [+94,945.00, +94,945.00] |
| C6 - C3 | non_cached_tokens | 1 | -20,627.00 | [-20,627.00, -20,627.00] |
| C6 - C3 | score | 1 | +0.00 | [+0.00, +0.00] |

## claude / haiku (reported model: claude-haiku-5-5; omni-graph 1.4.0)

| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls | MCP calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C6 | 1 | 1/1 | 5.00 | 331,460 ± 0 | 331,460 | 33,036 | 18.0 | 2.0 | 0.0 | 1/1 | 80 |

| comparison | metric | pairs | mean difference | 95% bootstrap CI |
|---|---|---|---|---|

## claude / sonnet (reported model: claude-sonnet-5-5; omni-graph 1.4.0)

| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls | MCP calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C6 | 1 | 1/1 | 5.00 | 146,515 ± 0 | 146,515 | 32,036 | 8.0 | 3.0 | 0.0 | 1/1 | 28 |

| comparison | metric | pairs | mean difference | 95% bootstrap CI |
|---|---|---|---|---|
