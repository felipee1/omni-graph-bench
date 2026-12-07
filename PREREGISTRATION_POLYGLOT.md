# Preregistration: Polyglot Cross-Repo Arena, Phase 2

This file is frozen at the commit that adds it, before the first of the 28 confirmatory runs. Any later change is a deviation and is logged in the last section.

Question: on a real polyglot microservice repository, when Claude Code must find the blast radius of a cross-service contract change (gRPC, HTTP, Kafka), does a code-graph MCP server (C1–C3) find more of the affected services, files and functions, or find them with fewer tokens and turns, than vanilla Claude Code (C0)?

## 1. Systems under test

| Component | Pin |
|---|---|
| Repository | `open-telemetry/opentelemetry-demo`, tag `3.1.0`, commit `dedc0178918e260823323b8d95005a8cb924b007` |
| Agent | headless `claude -p`, `--model sonnet`, billed to the Claude subscription. `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `CLAUDECODE` and `CLAUDE_CODE_ENTRYPOINT` are removed from the environment. A run whose init event reports `apiKeySource` other than `none` stops the run and writes no row. The CLI version is logged per row (`claude_code_version`) |
| C0 | vanilla: no MCP server, no CLAUDE.md |
| C1 | codebase-memory-mcp v0.12.1 (the binary pinned in `PREREGISTRATION.md`), isolated HOME/APPDATA, indexed with `cli index_repository` |
| C2 | graphifyy 0.9.126, `graphify extract <ws> --code-only`, served by `python -m graphify.serve graphify-out/graph.json` |
| C3 | OmniGraph v1.3.1: `omni-graph` at `7b4946b6baf672037a659a1e549cc2b10d58760e` (package version string still `1.3.0.dev0`), installed non-editable from `../omni-graph-v2` with the `langs` extra; `omni mcp` with a private `OMNI_HOME` |
| Harness | `bench/polyglot_arena.py` (`run`, `report`, `verify`), reusing `bench/arena.py` (`agent`, `MOUNTS`, `tool_audit`, `answer`) at the commit that adds this file |

All indexing is local and uses 0 LLM tokens. Each (task, condition) run gets its own fresh checkout of the pinned commit (HEAD only), is indexed from scratch, and is deleted afterwards together with the MCP server and any daemon. Phase 1 (`results/polyglot/phase1_audit.md`, commit `8cd8d84`) measured what each index links before any agent runs.

## 2. Identical settings for every condition

The Track 1 sandbox (`PREREGISTRATION_ARENA.md` section 2), unchanged:

- CLI flags: `-p --output-format stream-json --verbose --dangerously-skip-permissions --strict-mcp-config --mcp-config <run>/<cond>-mcp.json --setting-sources project,local --model sonnet`. No hooks.
- `ENABLE_TOOL_SEARCH=false`, so every MCP schema is loaded up front and its prompt cost is measured.
- One `--disallowedTools` list for C0–C3 (`bench.arena.DISALLOWED`, logged per row). The model keeps Bash, Glob, Grep, Read and its own MCP tools.
- 10-minute wall-clock timeout per run, one run at a time, one run per (task, condition), no reruns of finished rows.
- Condition order is shuffled per task by `sha256(seed:task_id:condition)`, seed 42.
- The repository's own root `CLAUDE.md` (one line, `@AGENTS.md`) is deleted in every condition before indexing. Otherwise C0 would read `AGENTS.md` while C1–C3, whose directive replaces `CLAUDE.md`, would not.

## 3. Instructions (CLAUDE.md written into the checkout after indexing)

C1, C2 and C3 get the same imperative template, 114–120 words. Only the tool names differ: a first call, a blast-radius call, a multi-hop call and a symbol reader.

| Cond | File | Bytes | Tools named | sha256 |
|---|---|---|---|---|
| C1 | `bench/polyglot_instructions/C1.md` | 755 | `search_graph`, `trace_path`, `query_graph`, `get_code_snippet` | `4582d66e90f2…` |
| C2 | `bench/polyglot_instructions/C2.md` | 746 | `query_graph`, `get_neighbors`, `shortest_path`, `get_node` | `3066d0c75ff2…` |
| C3 | `bench/polyglot_instructions/C3.md` | 797 | `omni_brief` (`intent="edit"`), `omni_impact`, `omni_trace`, `omni_read_symbol` | `616367dbea0d…` |

None of the three texts names a contract-key syntax, a service or a file. codebase-memory-mcp also sends its own MCP `instructions` at initialize; that upstream behaviour is left in place, as in Track 1.

## 4. Tasks and ground truth

`results/polyglot/tasks.json` (sha256 `e081ab9e3a7b2c2dd08163c171af7abacdcbeb8c05bc110a2fe1a2a663908c9a`, logged per row as `tasks_sha256`) holds 7 tasks:

| Task | Change | Gold services | Gold functions (repo-relative path:name) |
|---|---|---|---|
| T1 | required field in `GetCartRequest` (`CartService.GetCart`) | cart (C#), checkout (Go), frontend (TS) | `src/cart/src/services/CartService.cs:CartService.GetCart`; `src/checkout/main.go:checkout.getUserCart`; `src/frontend/gateways/rpc/Cart.gateway.ts:CartGateway.getCart` |
| T2 | `Product` schema of `GetProduct` and `ListProducts` | product-catalog (Go), checkout (Go), frontend (TS), recommendation (Python) | `src/product-catalog/main.go:productCatalog.GetProduct`, `…:productCatalog.ListProducts`; `src/checkout/main.go:checkout.prepOrderItems`; `src/frontend/gateways/rpc/ProductCatalog.gateway.ts:ProductCatalogGateway.getProduct`, `…:ProductCatalogGateway.listProducts`; `src/recommendation/recommendation_server.py:get_product_list` |
| T3 | new field in the `orders` Kafka message | checkout (Go), accounting (C#), fraud-detection (Kotlin) | `src/checkout/main.go:checkout.sendToPostProcessor`; `src/accounting/Consumer.cs:Consumer.ExecuteAsync`, `…:Consumer.ProcessMessage`; `src/fraud-detection/src/main/kotlin/frauddetection/main.kt:main` |
| T4 | JSON contract of `POST /get-quote` and `POST /ship-order` | shipping (Rust), checkout (Go), frontend (TS) | `src/shipping/src/shipping_service.rs:get_quote`, `…:ship_order`; `src/checkout/main.go:checkout.quoteShipping`, `…:checkout.shipOrder`; `src/frontend/gateways/http/Shipping.gateway.ts:ShippingGateway.getShippingCost` |
| T5 | refactor `CurrencyService.Convert` and `GetSupportedCurrencies` | currency (C++), checkout (Go), frontend (TS) | `src/currency/src/server.cpp:CurrencyService.Convert`, `…:CurrencyService.GetSupportedCurrencies`; `src/checkout/main.go:checkout.convertCurrency`; `src/frontend/gateways/rpc/Currency.gateway.ts:CurrencyGateway.convert`, `…:CurrencyGateway.getSupportedCurrencies` |
| T6 | downstream blast radius of `CheckoutService.PlaceOrder`, 1–2 hops | cart (C#), product-catalog (Go), currency (C++), shipping (Rust), payment (JS), email (Ruby), accounting (C#), fraud-detection (Kotlin), quote (PHP) | `CartService.GetCart`, `CartService.EmptyCart`; `productCatalog.GetProduct`; `CurrencyService.Convert`; `get_quote`, `ship_order`; `src/payment/index.js:chargeServiceHandler`; `Consumer.ExecuteAsync`, `Consumer.ProcessMessage`; fraud-detection `main`. The email and quote handlers are anonymous route blocks, so those two services count at the service and file level only |
| T7 | gap control: new field in `ChargeRequest` (`PaymentService.Charge`, JS gRPC server) | payment (JS), checkout (Go) | `src/payment/index.js:chargeServiceHandler`; `src/payment/charge.js:charge`; `src/checkout/main.go:checkout.chargeCard` |

Gold files are the files of the gold functions. They also include `pb/demo.proto` when the task changes a message defined there (T1, T2, T3, T5, T7), and `src/shipping/src/shipping_service/shipping_types.rs` for T4 (the JSON structs). The `evidence` field gives the definition and call line of every gold function.

**How the ground truth was built.** `git grep` for every RPC method name (both cases), route, topic and constant across `src/`. Generated stubs, tests, docs, YAML/JSON and the React Native app were excluded. Every hit was then read in context to find the enclosing function. `PlaceOrder`'s call graph was read function by function. `python -m bench.polyglot_arena verify` (and the test `test_gold_entries_exist_at_the_pinned_commit`) checks that every gold and neutral file is tracked at the pinned commit, every gold function name occurs in its file, and no gold file is generated or a test.

**Deviation from the requested task list, decided before any run.** The request listed T6's downstream set as cart, product-catalog, currency, shipping, accounting and fraud-detection. The source shows that `PlaceOrder` also calls payment over gRPC (`chargeCard`) and email over HTTP (`sendOrderConfirmation`), and that shipping calls quote over HTTP (`request_quote`, the second hop). Those three services are in the gold because the task asks for every downstream service. As a result, T6, like T7, depends on code OmniGraph v1.3.1 does not index (Ruby, PHP) or does not link (the JS gRPC server).

**Neutral entries.** Each task also lists neutral services, files and functions, which are neither credited nor penalised:
- callers of the direct callers, such as the frontend API routes;
- helpers inside gold files;
- the start service of T6;
- the Kafka topic constant's file;
- `pb` as a service name.

`path:*` makes every function in that file neutral.

## 5. Prompt, answer and scoring

- The prompt is `bench.polyglot_arena.PROMPT` (sha256 `a6d46f66222837abcd39d6af6fd6e48aaac138f9044c1d5718eab02646ff28b8`), with the task text substituted. It is byte-identical across conditions, and `prompt_sha256` is logged per row. It states the gold rule in plain words: implementing or handling functions, plus direct callers, producers and consumers, but not their callers; application code only. The model may not edit files. It must end with a fenced JSON block `{"services": [...], "files": [...], "functions": ["path:Class.method"]}`. There is no cap on the list lengths.
- The last valid JSON fence is parsed (`bench.arena.answer`). An unparsable or missing answer scores 0 on every accuracy metric and stays in the analysis.
- **Services.** Lower-cased, with the last path segment kept, non-alphanumerics removed and a trailing `service` stripped. So `ProductCatalogService`, `src/product-catalog` and `product catalog` are all `productcatalog`.
- **Files.** Made repo-relative and normalised (`bench.dataset.normalize_path`), then compared exactly.
- **Functions.** Split at the first `:` that follows a file extension. Go receivers `(cs *checkout).X` and `(*checkout).X` become `checkout.X`; `::`, `#` and `->` become `.`; and a trailing `()` is dropped. A prediction matches a gold function in the same file:
  1. exactly; or
  2. if not, when the last name part (case-insensitive) equals that of exactly one gold function in the file.

  This is "tolerant to receiver/class qualification when unambiguous". `getCart`, `CartGateway.getCart` and `Foo.getCart` all match `CartGateway.getCart`. A bare `Load` matches nothing when two gold functions in the file end in `Load`. Several predictions that resolve to the same gold function count once. Unit tests: `tests/test_polyglot.py`.
- Neutral entries are removed from the predictions before precision is computed.
- Precision = hits / non-neutral predictions (0 when there are none). Recall = hits / gold. F1 is their harmonic mean.
- **Complete-impact match** = service recall 1 and file recall 1.

## 6. Outcomes and analysis

Per row:
- accuracy: service, file and function precision, recall and F1; complete-impact match; the missed and extra lists;
- cost: total, non-cached, cache-read and cache-creation tokens; turns; wall seconds;
- tool use: MCP calls and errors, Grep/Glob calls, Read calls, whole-file reads, the full tool sequence.

There are 7 tasks × 4 conditions = 28 runs. With n = 7 paired tasks per comparison, no hypothesis test can control error at a useful power, so **the analysis is descriptive and no significance claim will be made**:

- **Primary:**
  - per condition: the mean function F1, mean service recall, and complete-impact count (k/7);
  - for each of C1, C2 and C3 against C0: the paired per-task differences in function F1 and in `total_tokens`, listed task by task, with their mean and the number of tasks won, tied and lost.
- **Secondary:**
  - the same paired listing for file F1, service F1, non-cached tokens, turns and wall seconds;
  - C3 against C1 and against C2;
  - the share of runs whose first tool call was an MCP call;
  - MCP error counts.
- **Gap control:** T7 and the payment, email and quote parts of T6 are reported separately. On these parts a graph server can only help through Grep/Read fallback, so they show whether a server's instruction makes the agent trust an incomplete graph.

`python -m bench.polyglot_arena report` writes `results/polyglot/phase2_report.md` from `results/polyglot/phase2.jsonl`.

## 7. Failure and resume rules

As in `PREREGISTRATION_ARENA.md` section 7:
- **Usage limit or non-subscription auth:** the run stops and writes no row; rerunning resumes.
- **Infrastructure failure:** an `infrastructure_failure` row is written and the run is retried on the next invocation.
- **Timeout:** the row is kept with `timed_out: true` and scored on whatever answer exists.
- **Integrity:** any row with `subscription_auth` false, or with checkout changes outside the harness's own files, is reported as a protocol violation.

## 8. Pre-freeze verification and deviations

Smoke run before freezing: T3 under C0 and C3, written to a temporary folder and not part of the confirmatory data. Claude Code 2.1.337, `claude-sonnet-5-5`, `apiKeySource` none in both runs, no checkout changes.

| Cond | Tools in order | Total / non-cached tokens | Turns | Wall s | MCP calls / errors | Service R | File P / R | Function P / R | Complete |
|---|---|---|---|---|---|---|---|---|---|
| C3 | `omni_brief`, `omni_impact`, Grep, 3 Reads | 72,816 / 26,680 | 7 | 28 | 2 / 0 | 1.00 | 1.00 / 0.75 (missed `pb/demo.proto`) | 1.00 / 1.00 | no |
| C0 | 5 Greps, 5 Reads | 102,580 / 29,078 | 11 | 22 | 0 / 0 | 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | yes |

The answers parsed, the scorer credited the qualified names, and the C3 server connected. Nothing was changed after the smoke run.

Deviations: none yet.
