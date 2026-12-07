# Real-world implementation arena: 3 cases x 4 conditions (sonnet, subscription, n=1 per cell)

Preregistration: `PREREGISTRATION_REALWORLD.md` (frozen at 99bbbac). OmniGraph 9af9319 (v1.3.2). Patches in `patches/`.

| case | cond | score | total tokens | non-cached | turns | wall s | MCP (err) | Grep/Glob | Read | Edit/Write | files | diff lines |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| case1 | C0 | 5/5 | 217,553 | 31,125 | 10 | 99 | 0 (0) | 0 | 0 | 0 | 2 | 90 |
| case1 | C1 | 5/5 | 254,484 | 48,584 | 10 | 40 | 3 (0) | 1 | 0 | 0 | 3 | 86 |
| case1 | C2 | 5/5 | 200,022 | 40,062 | 8 | 32 | 2 (0) | 0 | 0 | 0 | 3 | 83 |
| case1 | C3 | 5/5 | 121,357 | 35,165 | 6 | 28 | 1 (0) | 0 | 0 | 0 | 2 | 91 |
| case2 | C0 | 5/5 | 555,997 | 81,264 | 13 | 268 | 0 (0) | 1 | 0 | 0 | 13 | 765 |
| case2 | C1 | 5/5 | 1,475,310 | 93,273 | 26 | 331 | 3 (0) | 2 | 0 | 0 | 13 | 813 |
| case2 | C2 | 5/5 | 706,804 | 72,589 | 20 | 187 | 1 (0) | 1 | 5 | 0 | 13 | 765 |
| case2 | C3 | 5/5 | 823,143 | 82,498 | 17 | 294 | 1 (0) | 1 | 0 | 0 | 16 | 827 |
| case3 | C0 | 5/5 | 161,670 | 40,466 | 10 | 44 | 0 (0) | 1 | 0 | 0 | 2 | 46 |
| case3 | C1 | 5/5 | 223,098 | 40,359 | 10 | 46 | 3 (0) | 0 | 0 | 0 | 3 | 51 |
| case3 | C2 | 5/5 | 177,751 | 43,423 | 11 | 48 | 2 (0) | 1 | 0 | 0 | 2 | 44 |
| case3 | C3 | 5/5 | 191,584 | 34,796 | 10 | 46 | 1 (0) | 0 | 0 | 0 | 2 | 52 |

Notes:

- 12/12 strict passes: a ceiling; the graders do not separate the conditions.
- All conditions did most reading and every edit through Bash (no Edit/Write calls in any run), so the Grep/Read/Edit columns undercount real tool work; Bash arguments are not recorded.
- Case 2: every run regenerated the protobuf stubs (Go, C++, TS, Python), hence ~765-827 diff lines; the hand-written changes are near-identical across conditions (`optional string promo_code = 6` on OrderResult, `= 7` on PlaceOrderRequest, except C3 used plain `string`).
- Case 3: every condition found the runbooks, avoided the stale `/quote`/`total_usd` note, used a 5 s timeout and the `X-Caller-Service: recommendation` header. C3's seeded claim was in state `stale`.
- Single runs; C0 token noise between identical runs was about +/-20-24% in earlier tracks.
