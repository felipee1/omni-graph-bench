# Runbook: cart store (Valkey) failover

Owner: storefront team. Pager: #oncall-storefront.

Symptoms: `AddItem` and `GetCart` latency above 500 ms, `cart` pods logging `RedisConnectionException`.

1. Check the Valkey pod: `kubectl -n otel-demo get pods -l app.kubernetes.io/component=valkey-cart`.
2. If the pod restarted, carts are empty for every user; this is expected because the demo keeps carts in memory only.
3. Do not scale `cart` above 3 replicas during recovery; the connection pool exhausts Valkey's `maxclients`.
4. Close the incident once the `app_cart_add_item_latency` P95 is back under 100 ms for 15 minutes.
