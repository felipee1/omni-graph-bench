# Paper matrix report: `results/paper_matrix/smoke_t1500.jsonl`

2 graded runs, 0 infrastructure failures (not graded, retried on resume). Bootstrap pairs are (case, repeat); 10,000 resamples, seed 42. Total tokens = input + cache reads + output (+ cache writes for Claude); non-cached = input + output (+ cache writes for Claude).

## agy / gemini-4-carbon-medium (reported model: gemini-4-carbon-medium; omni-graph 1.4.0)

| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls | MCP calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 1 | 1/1 | 5.00 | 1,882,877 ± 0 | 1,882,877 | 143,531 | 34.0 | 0.0 | 0.0 | 0/1 | 419 |
| C6 | 1 | 1/1 | 5.00 | 2,463,257 ± 0 | 2,463,257 | 170,173 | 39.0 | 11.0 | 0.0 | 1/1 | 441 |

| comparison | metric | pairs | mean difference | 95% bootstrap CI |
|---|---|---|---|---|
| C6 - C0 | total_tokens | 1 | +580,380.00 | [+580,380.00, +580,380.00] |
| C6 - C0 | non_cached_tokens | 1 | +26,642.00 | [+26,642.00, +26,642.00] |
| C6 - C0 | score | 1 | +0.00 | [+0.00, +0.00] |
