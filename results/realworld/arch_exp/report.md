## Three real-world cases

| case | cond | score | total tokens | non-cached | turns | omni-cli | vs C0 | vs C3 |
|---|---|---|---|---|---|---|---|---|
| case1 | C0 | 5/5 | 217,553 | 31,125 | 10 | - | +0% | +79% |
| case1 | C1 | 5/5 | 254,484 | 48,584 | 10 | - | +17% | +110% |
| case1 | C2 | 5/5 | 200,022 | 40,062 | 8 | - | -8% | +65% |
| case1 | C3 | 5/5 | 121,357 | 35,165 | 6 | - | -44% | +0% |
| case1 | C6 | 5/5 | 141,862 | 27,089 | 8 | 2 | -35% | +17% |
| case2 | C0 | 5/5 | 555,997 | 81,264 | 13 | - | +0% | -32% |
| case2 | C1 | 5/5 | 1,475,310 | 93,273 | 26 | - | +165% | +79% |
| case2 | C2 | 5/5 | 706,804 | 72,589 | 20 | - | +27% | -14% |
| case2 | C3 | 5/5 | 823,143 | 82,498 | 17 | - | +48% | +0% |
| case2 | C6 | 5/5 | 407,753 | 66,934 | 12 | 2 | -27% | -50% |
| case3 | C0 | 5/5 | 161,670 | 40,466 | 10 | - | +0% | -16% |
| case3 | C1 | 5/5 | 223,098 | 40,359 | 10 | - | +38% | +16% |
| case3 | C2 | 5/5 | 177,751 | 43,423 | 11 | - | +10% | -7% |
| case3 | C3 | 5/5 | 191,584 | 34,796 | 10 | - | +19% | +0% |
| case3 | C6 | 5/5 | 151,842 | 40,149 | 9 | 4 | -6% | -21% |

| cond | score | total tokens, 3 cases | non-cached, 3 cases | vs C0 | vs C3 |
|---|---|---|---|---|---|
| C0 | 15 | 935,220 | 152,855 | +0% | -18% |
| C1 | 15 | 1,952,892 | 182,216 | +109% | +72% |
| C2 | 15 | 1,084,577 | 156,074 | +16% | -5% |
| C3 | 15 | 1,136,084 | 152,459 | +21% | +0% |
| C6 | 15 | 701,457 | 134,172 | -25% | -38% |

## Case 2 architectures

| cond | 1st-turn prompt | score | strict | total tokens | non-cached | turns | wall s | diff lines | hand-written | regenerated | vs C0 | vs C3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | 10049 | 5/5 | True | 555,997 | 81,264 | 13 | 268 | 765 | 23 | True | +0% | -32% |
| C1 | 17468 | 5/5 | True | 1,475,310 | 93,273 | 26 | 331 | 813 | 23 | True | +165% | +79% |
| C2 | 12255 | 5/5 | True | 706,804 | 72,589 | 20 | 187 | 765 | 23 | True | +27% | -14% |
| C3 | 14113 | 5/5 | True | 823,143 | 82,498 | 17 | 294 | 827 | 28 | True | +48% | +0% |
| C6 | [9018] | 5/5 | True | 407,753 | 66,934 | 12 | 340 | 763 | 21 | True | -27% | -50% |
| C5a | [13674, 10522] | 5/5 | True | 557,869 | 103,788 | 21 | 137 | 761 | 19 | True | +0% | -32% |
| C5b | [13674, 10085, 10094, 10156, 10126] | 3/5 | False | 310,317 | 78,394 | 28 | 94 | 13 | 13 | False | -44% | -62% |

Per-agent breakdown:

| cond | agent | 1st-turn | total | non-cached | turns | wall s | MCP | omni-cli | files touched | tools |
|---|---|---|---|---|---|---|---|---|---|---|
| case2 C6 | agent | 9,018 | 407,753 | 66,934 | 12 | 340 | 0 | 2 | 13 | Bash > Bash > Bash > Bash > Bash > Bash > Bash > Bash > Bash > Bash > Bash |
| case2 C5a | scout | 13,674 | 184,629 | 51,391 | 10 | 41 | 1 | 0 | 0 | omni__omni_brief > Bash > Bash > Bash > Bash > Bash > Bash > Bash > Bash |
| case2 C5a | builder | 10,522 | 373,240 | 52,397 | 11 | 96 | 0 | 0 | 13 | Bash > Bash > Read(whole) > Bash > Bash > Bash > Bash > Bash > Bash > Bash |
| case2 C5b | scout | 13,674 | 131,832 | 38,006 | 15 | 43 | 1 | 0 | 0 | omni__omni_brief > Grep > Grep > Read(L195+48) > Read(L300+130) > Read(L585+145) > Read(whole) > Read(whole) > Read(whole) > Grep > Bash > Read(whole) > Read(L30+35) > Bash |
| case2 C5b | proto | 10,085 | 24,671 | 9,074 | 2 | 8 | 0 | 0 | 0 | Read(whole) |
| case2 C5b | service-checkout | 10,094 | 41,951 | 10,633 | 3 | 13 | 0 | 0 | 0 | Bash > Bash |
| case2 C5b | service-accounting | 10,156 | 57,417 | 11,193 | 4 | 17 | 0 | 0 | 2 | Bash > Bash > Bash |
| case2 C5b | service-fraud-detection | 10,126 | 54,446 | 9,488 | 4 | 14 | 0 | 0 | 1 | Bash > Bash > Bash |
| case1 C6 | agent | 9,115 | 141,862 | 27,089 | 8 | 37 | 0 | 2 | 2 | Bash > Bash > Bash > Bash > Bash > Bash > Bash |
| case3 C6 | agent | 9,047 | 151,842 | 40,149 | 9 | 45 | 0 | 4 | 2 | Bash > Bash > Bash > Bash > Bash > Read(whole) > Bash > Bash |
