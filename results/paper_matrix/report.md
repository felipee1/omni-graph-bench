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

Per case:

| case | cond | n | strict 5/5 | total tokens mean | median | non-cached mean | turns |
|---|---|---|---|---|---|---|---|
| case1 | C0 | 3 | 3/3 | 415,666 | 356,408 | 64,457 | 17.3 |
| case1 | C3 | 3 | 3/3 | 328,978 | 328,861 | 60,265 | 13.3 |
| case1 | C6 | 3 | 3/3 | 360,954 | 325,710 | 60,815 | 14.7 |
| case2 | C0 | 3 | 3/3 | 3,196,121 | 3,569,076 | 213,097 | 62.3 |
| case2 | C3 | 3 | 3/3 | 2,855,696 | 2,974,864 | 215,281 | 45.0 |
| case2 | C6 | 3 | 3/3 | 2,735,286 | 2,817,549 | 176,950 | 44.3 |
| case3 | C0 | 3 | 3/3 | 689,894 | 665,945 | 91,528 | 23.3 |
| case3 | C3 | 3 | 3/3 | 850,876 | 864,523 | 99,196 | 21.3 |
| case3 | C6 | 3 | 3/3 | 1,046,929 | 1,009,732 | 110,945 | 19.3 |

## claude / haiku (reported model: claude-haiku-5-5; omni-graph 1.4.1)

| cond | n | strict 5/5 | mean score | total tokens mean ± sd | median | non-cached mean | turns | omni CLI calls | MCP calls | skill triggered | wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 9 | 7/9 | 4.78 | 878,861 ± 831,312 | 505,670 | 65,605 | 26.6 | 0.0 | 0.0 | 0/9 | 169 |
| C3 | 9 | 7/9 | 4.67 | 1,086,244 ± 1,093,127 | 578,065 | 68,400 | 30.0 | 0.0 | 4.4 | 0/9 | 87 |
| C6 | 9 | 6/9 | 4.67 | 609,802 ± 395,911 | 461,314 | 51,023 | 22.8 | 9.6 | 0.0 | 9/9 | 88 |

| comparison | metric | pairs | mean difference | 95% bootstrap CI |
|---|---|---|---|---|
| C6 - C0 | total_tokens | 9 | -269,059.44 | [-593,663.11, +3,072.56] |
| C6 - C0 | non_cached_tokens | 9 | -14,582.56 | [-26,931.89, -3,147.44] |
| C6 - C0 | score | 9 | -0.11 | [-0.33, +0.00] |
| C6 - C3 | total_tokens | 9 | -476,441.78 | [-1,038,130.33, -21,725.56] |
| C6 - C3 | non_cached_tokens | 9 | -17,377.22 | [-36,193.00, -2,395.22] |
| C6 - C3 | score | 9 | +0.00 | [-0.33, +0.33] |

Per case:

| case | cond | n | strict 5/5 | total tokens mean | median | non-cached mean | turns |
|---|---|---|---|---|---|---|---|
| case1 | C0 | 3 | 3/3 | 345,999 | 358,405 | 33,430 | 18.7 |
| case1 | C3 | 3 | 3/3 | 354,194 | 282,647 | 35,485 | 20.0 |
| case1 | C6 | 3 | 3/3 | 369,370 | 371,750 | 36,074 | 18.3 |
| case2 | C0 | 3 | 3/3 | 1,729,710 | 1,582,555 | 101,311 | 41.3 |
| case2 | C3 | 3 | 3/3 | 2,310,287 | 2,348,404 | 111,305 | 46.7 |
| case2 | C6 | 3 | 3/3 | 889,314 | 599,227 | 63,495 | 27.7 |
| case3 | C0 | 3 | 1/3 | 560,875 | 505,670 | 62,075 | 19.7 |
| case3 | C3 | 3 | 1/3 | 594,250 | 578,065 | 58,410 | 23.3 |
| case3 | C6 | 3 | 0/3 | 570,721 | 495,338 | 53,499 | 22.3 |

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

Per case:

| case | cond | n | strict 5/5 | total tokens mean | median | non-cached mean | turns |
|---|---|---|---|---|---|---|---|
| case1 | C0 | 3 | 3/3 | 136,330 | 147,754 | 30,599 | 7.0 |
| case1 | C3 | 3 | 3/3 | 119,669 | 128,699 | 27,736 | 5.0 |
| case1 | C6 | 3 | 3/3 | 130,471 | 149,938 | 25,188 | 7.7 |
| case2 | C0 | 3 | 3/3 | 704,673 | 666,415 | 83,712 | 16.7 |
| case2 | C3 | 3 | 3/3 | 717,251 | 741,142 | 70,843 | 16.0 |
| case2 | C6 | 3 | 3/3 | 602,024 | 484,699 | 77,975 | 17.7 |
| case3 | C0 | 3 | 3/3 | 135,924 | 131,779 | 37,283 | 8.3 |
| case3 | C3 | 3 | 2/3 | 232,642 | 236,072 | 34,599 | 11.0 |
| case3 | C6 | 3 | 1/3 | 227,305 | 236,389 | 42,311 | 11.0 |

## Corrected rows

- runs-claude-haiku-case2-C0-r3: token fields re-derived from its stream (Addendum 3); original values kept under `superseded` in the row.
