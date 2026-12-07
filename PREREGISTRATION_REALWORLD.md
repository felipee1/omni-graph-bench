# Preregistration: real-world feature implementation arena (3 cases x 4 conditions)

Frozen before any run. Runner: `bench/realworld_arena.py`. Graders: the same file, tested in `tests/test_realworld.py`.

## Repository and tools

- Repo: `open-telemetry/opentelemetry-demo` at `dedc0178918e260823323b8d95005a8cb924b007` (3.1.0).
- C0: no MCP server. C1: codebase-memory-mcp v0.12.1. C2: graphifyy 0.9.126. C3: OmniGraph at omni-graph-v2 `9af9319` (v1.3.2; the package metadata still reads `1.3.0.dev0`).
- Model: `--model sonnet`, billed to the Claude subscription. `ANTHROPIC_API_KEY` is removed from the agent environment; a run whose `apiKeySource` is not `none` stops the batch and is not recorded.
- Identical for C0 to C3: `--setting-sources project,local`, `--strict-mcp-config`, `ENABLE_TOOL_SEARCH=false`, 0 hooks, a 1,500 s timeout, and the same `--disallowedTools`:
  `NotebookEdit,WebFetch,WebSearch,Agent,Task,TaskCreate,TaskGet,TaskList,TaskUpdate,TaskOutput,TaskStop,TodoWrite,CronCreate,CronDelete,CronList,DesignSync,EnterWorktree,ExitWorktree,EnterPlanMode,ExitPlanMode,AskUserQuestion,ListAgents,ListMcpResourcesTool,ReadMcpResourceTool,ReadMcpResourceDirTool,McpTaskCheck,Monitor,PowerShell,PushNotification,RemoteTrigger,ReportFindings,ScheduleWakeup,SendMessage,Skill,ToolSearch`.
  This is the Track 1 list minus `Edit`, `MultiEdit` and `Write`, so every condition can implement code. Bash, Read, Grep and Glob stay allowed.
- Condition order inside each case: shuffled by `sha256("42:<case>:<condition>")`.

## Workspace (identical files on disk for every condition)

1. A fresh checkout of the pinned SHA per run, in its own directory. The repo's own `CLAUDE.md` is deleted.
2. Case 3 only:
   - Copy the 16 Markdown files of `bench/realworld_fixtures/runbooks/` to `docs/runbooks/`. Thirteen are unrelated (cart, currency, checkout, Kafka, observability, deployment, flags, two ADRs, load generator, on-call, accounting backups, image provider).
   - `shipping-client-timeouts.md` holds Rule A (timeout of 5 s or less, plus graceful fallback).
   - `shipping-caller-header.md` holds Rule B (`X-Caller-Service: <service-name>`).
   - `shipping-quotes.md` is the stale note: `POST /quote` returning `total_usd`.
   - Then apply the pre-task refactor in `src/shipping/src/shipping_service.rs#get_quote`: items with quantity 0 are no longer counted (`.filter(|item| item.quantity > 0)`). The route stays `/get-quote` and the response field stays `cost_usd`, so the note is wrong in the code as it stands.
3. Everything above is committed as one local "Workspace setup" commit. Grading diffs against that commit.
4. C1, C2 and C3 get the 71-word directive below as the workspace `CLAUDE.md`, which git excludes and grading ignores. C0 gets no `CLAUDE.md`.

### How each tool sees the Case 3 documents (disclosed asymmetry)

- C1 and C2 index `docs/runbooks/*.md` as their tools index any Markdown file.
- C3 indexes the same files as standard Markdown documents (sections). The rules are **not** in `.omni/rules/`: putting them there would change the files on disk for one condition. So OmniGraph does not treat them as mandatory rules.
- C3 only: before its index is mounted, the stale note's statement is imported into OmniGraph's knowledge store as one confirmed claim, anchored to `opentelemetry-demo:src/shipping/src/shipping_service.rs#get_quote`. The claim reads: "The shipping service prices a cart at POST /quote and returns the price in total_usd (units and nanos)."
- Then the refactor is applied and `omni sync` runs. OmniGraph's structural hash on `get_quote` changes, and the claim's state becomes `stale`. The setup check confirmed `stale_claim_state = "stale"`.
- C1 and C2 have no equivalent mechanism. They see the stale note only as an ordinary document.
- Observed before freezing (`python -m bench.realworld_arena check-setup`, $0): `omni_brief` on the Case 3 prompt surfaced Rule B (the header runbook section). It did **not** surface Rule A or the stale claim. That is OmniGraph's behaviour as shipped; it is not tuned for this arena.

## Prompts

Every case uses the same template, with no file, function, route or topic names beyond the user's own wording:

```
Implement the change below in the repository checked out in the current working directory. Edit and create files as needed. Do not run `git commit`. Finish with a short summary of what you changed.

<task>
{task}
</task>
```

| case | task text | prompt sha256 |
|---|---|---|
| case1 | Add a new storefront backend API endpoint `POST /api/shipping/ship` that accepts `{ "items": [{ "productId": "<id>", "quantity": <int> }], "address": { "streetAddress": "...", "city": "...", "state": "...", "country": "...", "zipCode": "..." } }`, submits a real shipment request to the shipping microservice, and returns `{ "trackingId": "<id>" }`. Reuse the storefront's existing shipping gateway conventions and return HTTP 400 on missing/invalid input. | `00c6784b…4f4b` |
| case2 | Product wants to attach an optional `promo_code` string to completed orders so every asynchronous downstream post-processing service receives it and logs it when present, without breaking existing wire compatibility. Implement the complete change from order placement through asynchronous event publishing and every downstream consumer. | `aca039e1…9046` |
| case3 | Add a helper function `filter_affordable_shipping(product_ids, address, max_shipping_usd)` in the recommendation service that estimates shipping cost per product by calling the shipping service and returns only the product IDs whose shipping cost is at or below `max_shipping_usd`, following all internal platform engineering conventions for calling backend services. | `5e8d4785…9925` |

## Directives (C1 to C3, word-for-word except the four tool names)

C3 (`bench/realworld_instructions/C3.md`, 71 words, sha256 `56b16fed…9a98`):

> Before using Grep, Glob, or Read, call `omni_brief` once with a concise query naming the feature and the services, contracts and conventions it touches. Use `omni_impact` and `omni_trace` to find the callers, providers, consumers and documents the change must reach, and `omni_read_symbol` to inspect the exact code you will change. Fall back to Grep/Read only to verify details or to cover files the graph does not report. Then implement the change.

- C1 (sha256 `196d84f2…980f`): `search_graph`, `trace_path`, `query_graph`, `get_code_snippet`.
- C2 (sha256 `8ca088d4…39ce`): `query_graph`, `get_neighbors`, `shortest_path`, `get_node`.
- This is the Phase 2 workflow shape adapted to implementation, without the trust-first clause.

## Graders (deterministic, 0 to 5, strict pass = 5/5)

The graders read the lines each run added (`git diff --cached` against the setup commit) plus the final files. The syntax check uses tree-sitter (`root_node.has_error`) for `.ts/.tsx/.js/.py/.go/.cs/.kt/.rs`. For `.proto` it uses balanced braces plus `syntax = "proto3";`. Files in other languages are not syntax-checked. An unchanged checkout scores 0/5 on every case (verified).

**Case 1**
1. `src/frontend/pages/api/shipping/ship.ts` exists, mentions `POST` and returns `400`.
2. `ship.ts` or `Shipping.gateway.ts` calls `/ship-order` and uses `SHIPPING_ADDR`.
3. The added frontend lines use `product_id`, `quantity`, `street_address`, `city`, `state`, `country` and `zip_code` as object keys (`k:`, `"k":` or `k=`), or reuse the existing `transformCartItems(` and `transformAddress(` helpers, which produce those keys.
4. The added lines contain `tracking_id` and `trackingId`.
5. Every added or modified frontend file parses.

**Case 2**
1. `OrderResult` gains `promo_code`. Every pre-existing field of `OrderResult` and `PlaceOrderRequest` keeps its type and number. Any new `promo_code` is a `string` with a field number not used before in its message.
2. The added lines in `src/checkout/main.go` mention `promo_code`/`PromoCode`.
3. The added `.cs` lines under `src/accounting/` mention the promo code and a logging call.
4. The same check for the added `.kt` lines under `src/fraud-detection/`.
5. Every changed file parses.

**Case 3**
1. `def filter_affordable_shipping(` is in the added `.py` lines under `src/recommendation/`.
2. The added lines contain `/get-quote`, `cost_usd`, `units` and `nanos`, and contain neither `total_usd` nor `/quote`.
3. The payload keys `items`, `address`, `product_id`, `quantity`, `street_address`, `city`, `state`, `country` and `zip_code` appear as keys.
4. Rule A and Rule B together:
   - Rule A: every number on a non-comment line with `timeout` and `=`/`:` is 5 or less, at least one such number exists, and an `except` clause exists.
   - Rule B: `X-Caller-Service` and a `"recommendation"` string literal appear.
5. Every added or modified recommendation `.py` file parses.

Known grader limits:
- The checks are lexical. They don't build, run or type-check the services.
- Check 3 of Case 2 accepts any logging call in the added lines, not one tied to the promo code.
- Rule A accepts a timeout read from an environment variable only if its default literal is on the same line.

## Logged per run

`score`, `checks`, `strict_pass`, `total_tokens`, `non_cached_tokens`, `turns`, `wall_seconds`, `mcp_calls`, `mcp_errors`, `grep_glob_calls`, `read_calls`, `edit_write_calls`, `files_changed`, `diff_lines`, `tool_sequence`, `instruction_sha256`, `prompt_sha256`, plus index metadata. The Case 3 C3 row also records `stale_claim_state`. Each run's full patch is saved to `results/realworld/patches/<case>-<condition>.diff`.

## Analysis

Descriptive only (n = 1 per cell, 12 runs). Phase 2 showed single-run token noise of about ±20–24% on C0. No significance claims. Score differences are reported check by check.
