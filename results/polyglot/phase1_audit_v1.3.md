# Polyglot arena, Phase 1: cross-service indexing and contract audit

Repo `https://github.com/open-telemetry/opentelemetry-demo` at tag `3.1.0`, commit `dedc0178918e260823323b8d95005a8cb924b007`. One shared index per tool over the whole repo. LLM tokens: 0.

| tool | index wall s | peak child-tree MB | symbols (all) | symbols in src/ services | languages with symbols |
|---|---|---|---|---|---|
| OmniGraph v1.3 | 62.4 | 1085.5 | 2714 | 2637 | C#, C++, Go, Java, Kotlin, Python, Rust, TS/JS |
| codebase-memory 0.12.1 | 7.5 | 336.6 | 4129 | 3953 | C#, C++, Elixir, Go, Java, Kotlin, PHP, Python, Ruby, Rust, TS/JS, proto |
| Graphify 0.9.126 | 4.9 | 577.1 | 5925 | 3776 | C#, C++, Elixir, Go, Java, Kotlin, PHP, Python, Ruby, Rust, TS/JS |

## Services: language and symbols indexed

| service | language | OmniGraph | codebase-memory | Graphify (code nodes) |
|---|---|---|---|---|
| accounting | C# | 41 | 48 | 57 |
| ad | Java | 31 | 40 | 45 |
| agent | Python | 32 | 28 | 77 |
| cart | C# | 56 | 92 | 95 |
| chatbot | Python | 35 | 25 | 30 |
| checkout | Go | 550 | 343 | 634 |
| currency | C++ | 28 | 2291 | 38 |
| email | Ruby | 0 | 1 | 2 |
| flagd-ui | Elixir | 3 | 146 | 199 |
| fraud-detection | Kotlin | 2 | 11 | 9 |
| frontend | TS/JS | 684 | 222 | 698 |
| load-generator | Python | 15 | 18 | 19 |
| mcp | Python | 5 | 5 | 7 |
| payment | TS/JS | 29 | 5 | 49 |
| product-catalog | Go | 519 | 311 | 597 |
| quote | PHP | 0 | 6 | 50 |
| react-native-app | TS/JS | 457 | 144 | 357 |
| recommendation | Python | 104 | 101 | 106 |
| shared | Python | 12 | 10 | 11 |
| shipping | Rust | 34 | 38 | 46 |

## OmniGraph contracts (`grpc:`, `http:`, `kafka:`)

Contract nodes by family: {'grpc': 21, 'http': 14}. Kafka contracts: 0.

| contract | provider services | consumer services | cross-service link |
|---|---|---|---|
| `grpc:Health/Check` | cart, currency | checkout | checkout -> cart, checkout -> currency |
| `grpc:oteldemo.AdService/GetAds` | ad | - | **none** |
| `grpc:oteldemo.CartService/AddItem` | cart | - | **none** |
| `grpc:oteldemo.CartService/EmptyCart` | cart | - | **none** |
| `grpc:oteldemo.CartService/GetCart` | cart | - | **none** |
| `grpc:oteldemo.CheckoutService/PlaceOrder` | checkout | - | **none** |
| `grpc:oteldemo.CurrencyService/Convert` | currency | - | **none** |
| `grpc:oteldemo.CurrencyService/GetSupportedCurrencies` | currency | - | **none** |
| `grpc:oteldemo.EmailService/SendOrderConfirmation` | - | checkout | **none** |
| `grpc:oteldemo.PaymentService/Charge` | - | checkout | **none** |
| `grpc:oteldemo.ProductCatalogService/GetProduct` | product-catalog | - | **none** |
| `grpc:oteldemo.ProductCatalogService/ListProducts` | product-catalog | - | **none** |
| `grpc:oteldemo.ProductCatalogService/SearchProducts` | product-catalog | - | **none** |
| `grpc:oteldemo.RecommendationService/ListRecommendations` | recommendation | - | **none** |
| `grpc:oteldemo.ShippingService/ShipOrder` | - | checkout | **none** |
| `http:GET:/api/v1/query` | - | test | **none** |
| `http:GET:/health` | shipping | - | **none** |
| `http:GET:/jaeger/ui/api/services` | - | test | **none** |
| `http:GET:/jaeger/ui/api/traces` | - | test | **none** |
| `http:GET:/otel-logs*/_count` | - | test | **none** |
| `http:POST:/_plugins/_ppl` | - | test | **none** |
| `http:POST:/api/cart` | - | test | **none** |
| `http:POST:/api/checkout` | - | test | **none** |
| `http:POST:/get-quote` | shipping | checkout, frontend | checkout -> shipping, frontend -> shipping |
| `http:POST:/gradio_api/call/respond` | - | test | **none** |
| `http:POST:/mcp` | - | test | **none** |
| `http:POST:/prompt` | - | test | **none** |
| `http:POST:/send_order_confirmation` | - | checkout | **none** |
| `http:POST:/ship-order` | shipping | checkout | checkout -> shipping |

OmniGraph code edges (calls/imports/inherits) crossing service folders:

- calls: react-native-app -> frontend (1)

## codebase-memory cross-service edges

25237 edges read.

| edge type | from service | to service | an endpoint in generated stubs | count |
|---|---|---|---|---|
| DEPENDS_ON | mcp | agent | no | 158 |
| OVERRIDE | product-catalog | checkout | yes | 63 |
| OVERRIDE | checkout | product-catalog | yes | 61 |
| SIMILAR_TO (fuzzy) | checkout | product-catalog | yes | 57 |
| DEPENDS_ON | product-catalog | checkout | no | 54 |
| DEPENDS_ON | chatbot | agent | no | 45 |
| IMPLEMENTS | checkout | product-catalog | yes | 42 |
| IMPLEMENTS | product-catalog | checkout | yes | 42 |
| DEPENDS_ON | load-generator | agent | no | 30 |
| CALLS | checkout | product-catalog | no | 24 |
| DEPENDS_ON | recommendation | agent | no | 24 |
| CALLS | checkout | product-catalog | yes | 21 |
| USAGE | react-native-app | frontend | yes | 19 |
| USAGE | frontend | payment | no | 14 |
| TESTS | checkout | product-catalog | no | 13 |
| USAGE | react-native-app | frontend | no | 13 |
| DEPENDS_ON | telemetry-docs | agent | no | 13 |
| USAGE | cart | accounting | no | 8 |
| WRITES | cart | accounting | no | 8 |
| IMPORTS | frontend | flagd-ui | no | 6 |
| USAGE | mcp | shared | no | 6 |
| IMPORTS | ad | flagd-ui | no | 4 |
| USAGE | mcp | load-generator | no | 4 |
| IMPORTS | react-native-app | pb | no | 4 |
| IMPORTS | ad | pb | no | 3 |
| CALLS | frontend | flagd-ui | no | 3 |
| CALLS | react-native-app | pb | no | 3 |
| USAGE | react-native-app | payment | no | 3 |
| DEPENDS_ON | recommendation | agent | yes | 3 |
| IMPORTS | ad | grafana | no | 2 |
| IMPORTS | cart | currency | yes | 2 |
| WRITES | chatbot | load-generator | no | 2 |
| DEPENDS_ON | load-generator | chatbot | no | 2 |
| USAGE | payment | frontend | no | 2 |
| USAGE | recommendation | load-generator | no | 2 |
| WRITES | recommendation | load-generator | no | 2 |
| DEPENDS_ON | recommendation | load-generator | no | 2 |
| IMPORTS | shipping | flagd-ui | no | 2 |
| DEPENDS_ON | telemetry-docs | chatbot | no | 2 |
| IMPORTS | ad | currency | no | 1 |

HTTP_CALLS routes and the services calling them (no route is linked to a handler in another service):

- `/api/cart`: frontend, react-native-app
- `/api/checkout`: frontend, react-native-app
- `/api/currency`: frontend, react-native-app
- `/api/data`: frontend, react-native-app
- `/api/products`: frontend, react-native-app
- `/api/products/{}`: frontend, react-native-app
- `/api/recommendations`: frontend, react-native-app
- `/api/shipping`: frontend, react-native-app
- `/feature/api/read`: frontend
- `/feature/api/write`: frontend
- `/get-quote`: frontend
- `/otlp-http/v1/traces`: react-native-app

HANDLES edges: 21, all `pb/demo.proto` rpc -> Route node in the same file (20 from pb/), so no implementation is attached.

CONNECTS_TO (docker compose `depends_on`/env topology, service level, not code): 67 pairs, e.g. Service/accounting -> Service/kafka, Service/accounting -> Service/otel-collector, Service/ad -> Service/flagd, Service/ad -> Service/otel-collector, Service/agent -> Service/mcp, Service/cart -> Service/flagd, Service/cart -> Service/opamp-server, Service/cart -> Service/otel-collector, Service/cart -> Service/valkey-cart, Service/chatbot -> Service/agent, Service/checkout -> Service/cart, Service/checkout -> Service/currency

## Graphify cross-service links

| relation | from service | to service | an endpoint in generated stubs | count |
|---|---|---|---|---|
| dispatches_to | checkout | product-catalog | yes | 44 |
| dispatches_to | product-catalog | checkout | yes | 42 |
| imports | react-native-app | frontend | no | 12 |
| declares | react-native-app | frontend | no | 12 |
| indirect_call | agent | shared | no | 6 |
| imports | frontend | payment | no | 5 |
| declares | frontend | payment | no | 5 |
| imports | react-native-app | payment | no | 2 |
| imports_from | shipping | quote | no | 2 |
| declares | react-native-app | payment | no | 2 |
| references | accounting | cart | no | 1 |
| references | cart | accounting | no | 1 |

## Impact on two real RPCs

### `grpc:oteldemo.CartService/GetCart`

Reference (git grep of call sites): provider cart (C#); consumers checkout (Go) main.go:528; frontend (TS) gateways/rpc/Cart.gateway.ts:14.

- OmniGraph `omni_impact(target='grpc:oteldemo.CartService/GetCart')`: verdict **no known dependents**; known: none; contracts: []; unresolved sites: 0
- OmniGraph `omni_impact(target='opentelemetry-demo:src/cart/src/services/CartService.cs#CartService.GetCart')`: verdict **no known dependents**; known: none; contracts: []; unresolved sites: 0

### `grpc:oteldemo.ProductCatalogService/GetProduct`

Reference (git grep of call sites): provider product-catalog (Go); consumers checkout (Go) main.go:546; frontend (TS) gateways/rpc/ProductCatalog.gateway.ts:19.

- OmniGraph `omni_impact(target='grpc:oteldemo.ProductCatalogService/GetProduct')`: verdict **no known dependents**; known: none; contracts: []; unresolved sites: 0
- OmniGraph `omni_impact(target='opentelemetry-demo:src/product-catalog/main.go#productCatalog.GetProduct')`: verdict **no known dependents**; known: none; contracts: []; unresolved sites: 0

### codebase-memory `trace_path(direction=inbound)`

- `src.cart.src.services.CartService.CartService.GetCart`: `{"function": "C-Users-felipe-omni-graph-bench-.cache-polyglot-opentelemetry-demo.src.cart.src.services.CartService.CartService.GetCart", "direction": "inbound", "callers_total": 0, "callers_total_relation": "eq", "callers": {"qn_rule": "qn = qn_prefix == \"\" ? name : qn_prefix + \".\" + name", "cols": ["name", "hop"], "groups": []}, "rows": []}`
- `__grpc__CartService/GetCart`: `{"function": "__grpc__CartService/GetCart", "direction": "inbound", "callers_total": 0, "callers_total_relation": "eq", "callers": {"qn_rule": "qn = qn_prefix == \"\" ? name : qn_prefix + \".\" + name", "cols": ["name", "hop"], "groups": []}, "rows": []}`
- `src.product-catalog.main.productCatalog.GetProduct`: `error: Command '['C:\\Users\\felipe\\omni-graph-bench\\.cache\\tools\\codebase-memory-mcp\\v0.12.1\\bin\\codebase-memory-mcp.exe', 'cli', '--quiet', 'trace_path', '{"project": "C-Users-felipe-omni-graph-bench-.cache-polyglot-opentelemetry-demo", "format": "json", "function_name": "C-Users-felipe-omni-graph-bench-.cache-polyglot-opentelemetry-demo.src.product-catalog.main.productCatalog.GetProduct", "direction": "inbound", "depth": 3}']' returned non-zero exit status 1.`
- `__grpc__ProductCatalogService/GetProduct`: `{"function": "__grpc__ProductCatalogService/GetProduct", "direction": "inbound", "callers_total": 0, "callers_total_relation": "eq", "callers": {"qn_rule": "qn = qn_prefix == \"\" ? name : qn_prefix + \".\" + name", "cols": ["name", "hop"], "groups": []}, "rows": []}`

### Graphify neighbours of the RPC-named nodes

- cart getcart (0 node): none
- product-catalog getproduct (1 node): ['None:', 'checkout:src/checkout/genproto/oteldemo/demo_grpc.pb.go', 'product-catalog:src/product-catalog/genproto/oteldemo/demo.pb.go', 'product-catalog:src/product-catalog/genproto/oteldemo/demo_grpc.pb.go', 'product-catalog:src/product-catalog/main.go']
