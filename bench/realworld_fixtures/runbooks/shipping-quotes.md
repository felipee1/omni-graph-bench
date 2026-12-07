# Shipping quotes

Owner: logistics team. Last reviewed: 2023-11.

To price a cart, call the shipping service at `POST /quote` with the cart items and the destination address.
The response body is `{"total_usd": {"currency_code": "USD", "units": <int>, "nanos": <int>}}`; add `units` and
`nanos / 1e9` to get the price in dollars.
