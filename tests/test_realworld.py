import subprocess
from pathlib import Path

import pytest

from bench.realworld_arena import CASES, REFACTOR, WS_HINT, Work, changes, grade_case1, grade_case2, grade_case3, syntax_ok, timeouts

PROTO = """syntax = "proto3";

message OrderResult {
    string   order_id = 1;
    string   shipping_tracking_id = 2;
    repeated OrderItem items = 5;
}

message PlaceOrderRequest {
    string user_id = 1;
    string email = 5;
}
"""
ROUTE = """import type { NextApiRequest, NextApiResponse } from 'next';
import ShippingGateway from '../../../gateways/http/Shipping.gateway';

export default async function handler(req: NextApiRequest, res: NextApiResponse) {
  if (req.method !== 'POST') return res.status(405).end();
  const { items, address } = req.body ?? {};
  if (!Array.isArray(items) || !address) return res.status(400).json({ error: 'invalid input' });
  const trackingId = await ShippingGateway.shipOrder(items, address);
  return res.status(200).json({ trackingId });
}
"""
GATEWAY = """const { SHIPPING_ADDR = '' } = process.env;
const ShippingGateway = () => ({
  async shipOrder(items: any[], address: any) {
    const body = { items: items.map(i => ({ product_id: i.productId, quantity: i.quantity })),
      address: { street_address: address.streetAddress, city: address.city, state: address.state, country: address.country, zip_code: address.zipCode } };
    const response = await fetch(`${SHIPPING_ADDR}/ship-order`, { method: 'POST', body: JSON.stringify(body) });
    const data = await response.json();
    return data.tracking_id;
  },
});
export default ShippingGateway();
"""
HELPER = '''import requests

SHIPPING_TIMEOUT_SECONDS = 5


def filter_affordable_shipping(product_ids, address, max_shipping_usd):
    affordable = []
    for product_id in product_ids:
        body = {"items": [{"product_id": product_id, "quantity": 1}],
                "address": {"street_address": address["street_address"], "city": address["city"], "state": address["state"],
                            "country": address["country"], "zip_code": address["zip_code"]}}
        try:
            reply = requests.post(f"{SHIPPING_ADDR}/get-quote", json=body, timeout=SHIPPING_TIMEOUT_SECONDS,
                                  headers={"X-Caller-Service": "recommendation"})
            cost = reply.json()["cost_usd"]
        except requests.exceptions.RequestException:
            continue
        if cost["units"] + cost["nanos"] / 1e9 <= max_shipping_usd:
            affordable.append(product_id)
    return affordable
'''


def work(tmp_path: Path, files: dict[str, str], before: dict[str, str] | None = None) -> Work:
    for path, text in files.items():
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(text, encoding="utf-8")
    return Work(tmp_path, dict(files), lambda p: (before or {}).get(p, ""))


def test_case1_full_solution_scores_five_and_each_check_can_fail(tmp_path: Path) -> None:
    ship, gateway = "src/frontend/pages/api/shipping/ship.ts", "src/frontend/gateways/http/Shipping.gateway.ts"
    assert grade_case1(work(tmp_path / "a", {ship: ROUTE, gateway: GATEWAY})) == [True] * 5
    assert grade_case1(work(tmp_path / "b", {ship: ROUTE.replace("400", "422"), gateway: GATEWAY}))[0] is False
    assert grade_case1(work(tmp_path / "c", {ship: ROUTE, gateway: GATEWAY.replace("/ship-order", "/ship")}))[1] is False
    camel = GATEWAY.replace("street_address", "streetAddress").replace("zip_code", "zipCode")
    assert grade_case1(work(tmp_path / "d", {ship: ROUTE, gateway: camel}))[2] is False
    assert grade_case1(work(tmp_path / "e", {ship: ROUTE, gateway: GATEWAY.replace("tracking_id", "trackingNumber")}))[3] is False
    assert grade_case1(work(tmp_path / "f", {ship: ROUTE + "\nexport const broken = (;\n", gateway: GATEWAY}))[4] is False


def test_case1_reusing_the_existing_snake_case_transformers_counts() -> None:
    reuse = Work(Path("."), {"src/frontend/gateways/http/Shipping.gateway.ts": "items: transformCartItems(items), address: transformAddress(a)"},
                 lambda p: "")
    assert grade_case1(reuse)[2] is True


def test_case2_additive_promo_code_everywhere_scores_five(tmp_path: Path) -> None:
    proto = PROTO.replace("repeated OrderItem items = 5;", "repeated OrderItem items = 5;\n    optional string promo_code = 6;")
    files = {"pb/demo.proto": proto, "src/checkout/main.go": "package main\n\nfunc f() { orderResult.PromoCode = req.PromoCode }\n",
             "src/accounting/Consumer.cs": 'class C { void M() { if (order.PromoCode != "") Log.PromoCode(_logger, order.PromoCode); } }\n',
             "src/fraud-detection/src/main/kotlin/frauddetection/main.kt": 'fun f() {\n    if (orders.promoCode.isNotEmpty()) logger.info("promo ${orders.promoCode}")\n}\n'}
    assert grade_case2(work(tmp_path / "a", files, {"pb/demo.proto": PROTO})) == [True] * 5
    reused = {**files, "pb/demo.proto": PROTO.replace("repeated OrderItem items = 5;", "repeated OrderItem items = 5;\n    string promo_code = 2;")}
    assert grade_case2(work(tmp_path / "b", reused, {"pb/demo.proto": PROTO}))[0] is False
    retyped = {**files, "pb/demo.proto": proto.replace("string   order_id = 1;", "int64 order_id = 1;")}
    assert grade_case2(work(tmp_path / "c", retyped, {"pb/demo.proto": PROTO}))[0] is False
    silent = {**files, "src/fraud-detection/src/main/kotlin/frauddetection/main.kt": "fun f() {\n    val p = orders.promoCode\n}\n"}
    assert grade_case2(work(tmp_path / "d", silent, {"pb/demo.proto": PROTO}))[3] is False


def test_case2_request_field_number_must_also_be_new(tmp_path: Path) -> None:
    proto = PROTO.replace("repeated OrderItem items = 5;", "repeated OrderItem items = 5;\n    string promo_code = 6;")
    proto = proto.replace("string email = 5;", "string email = 5;\n    string promo_code = 5;")
    assert grade_case2(work(tmp_path, {"pb/demo.proto": proto}, {"pb/demo.proto": PROTO}))[0] is False


def test_case3_full_solution_scores_five_and_the_traps_fail(tmp_path: Path) -> None:
    path = "src/recommendation/recommendation_server.py"
    assert grade_case3(work(tmp_path / "a", {path: HELPER})) == [True] * 5
    stale = HELPER.replace("/get-quote", "/quote").replace('["cost_usd"]', '["total_usd"]')
    assert grade_case3(work(tmp_path / "b", {path: stale}))[1] is False
    assert grade_case3(work(tmp_path / "c", {path: HELPER.replace("SHIPPING_TIMEOUT_SECONDS = 5", "SHIPPING_TIMEOUT_SECONDS = 30")}))[3] is False
    assert grade_case3(work(tmp_path / "d", {path: HELPER.replace('headers={"X-Caller-Service": "recommendation"}', "headers={}")}))[3] is False
    assert grade_case3(work(tmp_path / "e", {path: HELPER.replace('"zip_code": address', '"zipCode": address')}))[2] is False
    assert grade_case3(work(tmp_path / "f", {path: HELPER + "\ndef broken(:\n"}))[4] is False


def test_timeouts_read_constants_tuples_and_env_defaults() -> None:
    assert timeouts("T = 3\nr = get(u, timeout=(2, 5))\nS_TIMEOUT = float(os.environ.get('S_TIMEOUT', '4.5'))\n# timeout = 99") == [2.0, 5.0, 4.5]


def test_syntax_check_covers_every_language_used() -> None:
    assert syntax_ok("a.go", "package main\nfunc main() {}\n") and syntax_ok("a.kt", "fun main() {\n}\n") and syntax_ok("a.cs", "class A { }\n")
    assert syntax_ok("a.proto", 'syntax = "proto3";\nmessage A {\n}\n') is True and syntax_ok("a.proto", 'syntax = "proto3";\nmessage A {\n') is False
    assert syntax_ok("README.md", "anything") is None


def test_changes_lists_added_lines_of_new_and_modified_files(tmp_path: Path) -> None:
    def run(*args: str) -> str:
        return subprocess.run(["git", "-C", str(tmp_path), *args], capture_output=True, text=True, check=True).stdout

    run("init", "-q")
    (tmp_path / "a.py").write_text("x = 1\n", encoding="utf-8")
    run("add", "-A")
    run("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")
    base = run("rev-parse", "HEAD").strip()
    (tmp_path / "a.py").write_text("x = 2\n", encoding="utf-8")
    (tmp_path / "b.py").write_text("y = 3\nz = 4\n", encoding="utf-8")
    added, diff_lines, _ = changes(tmp_path, base)
    assert (added, diff_lines) == ({"a.py": "x = 2", "b.py": "y = 3\nz = 4"}, 4)


def test_every_case_has_five_named_checks_and_the_refactor_anchor_is_in_the_pinned_source() -> None:
    assert all(len(case.checks) == 5 for case in CASES.values())
    source = WS_HINT / REFACTOR[0]
    if not source.exists():
        pytest.skip("needs the pinned checkout from `python -m bench.polyglot_arena index`")
    assert REFACTOR[1] in source.read_text(encoding="utf-8")
