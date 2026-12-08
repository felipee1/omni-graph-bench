# Paper matrix report: `results/paper_matrix/smoke.jsonl`

4 graded runs, 0 infrastructure failures (not graded, retried on resume). Bootstrap pairs are (case, repeat); 10,000 resamples, seed 42. Total tokens = input + cache reads + output (+ cache writes for Claude); non-cached = input + output (+ cache writes for Claude).

## agy / gemini-4-carbon-medium (reported model: gemini-4-carbon-medium; omni-graph 1.4.0)

| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls | MCP calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 1 | 0/1 | 0.00 | 270,559 ± 0 | 270,559 | 47,403 | 9.0 | 0.0 | 0.0 | 0/1 | 300 |
| C6 | 1 | 0/1 | 0.00 | 985,100 ± 0 | 985,100 | 102,431 | 24.0 | 7.0 | 0.0 | 1/1 | 300 |

| comparison | metric | pairs | mean difference | 95% bootstrap CI |
|---|---|---|---|---|
| C6 - C0 | total_tokens | 1 | +714,541.00 | [+714,541.00, +714,541.00] |
| C6 - C0 | non_cached_tokens | 1 | +55,028.00 | [+55,028.00, +55,028.00] |
| C6 - C0 | score | 1 | +0.00 | [+0.00, +0.00] |

## claude / haiku (reported model: claude-haiku-5-5; omni-graph 1.4.0)

| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls | MCP calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 1 | 1/1 | 5.00 | 323,131 ± 0 | 323,131 | 31,739 | 19.0 | 0.0 | 0.0 | 0/1 | 83 |
| C6 | 1 | 1/1 | 5.00 | 628,108 ± 0 | 628,108 | 45,831 | 29.0 | 0.0 | 0.0 | 0/1 | 141 |

| comparison | metric | pairs | mean difference | 95% bootstrap CI |
|---|---|---|---|---|
| C6 - C0 | total_tokens | 1 | +304,977.00 | [+304,977.00, +304,977.00] |
| C6 - C0 | non_cached_tokens | 1 | +14,092.00 | [+14,092.00, +14,092.00] |
| C6 - C0 | score | 1 | +0.00 | [+0.00, +0.00] |
