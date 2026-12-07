# Runbook: checkout failures

Owner: checkout team.

1. Look at the `PlaceOrder` error rate in Grafana (dashboard "Checkout service").
2. The most common cause is the `paymentFailure` feature flag being left on after a game day. Turn it off in flagd-ui.
3. Second most common: the cart service is unavailable; see `cart-valkey-failover.md`.
4. Never retry `PlaceOrder` from the frontend; payments are not idempotent.
