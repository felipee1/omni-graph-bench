from typing import Any

import pytest

from bench.polyglot_arena import PROMPT, WS, function_key, load_tasks, score_task, service_key, verify_gold

TASK: dict[str, Any] = {"id": "X", "gold": {"services": ["cart", "checkout", "fraud-detection"],
                            "files": ["src/checkout/main.go", "src/cart/CartService.cs"],
                            "functions": ["src/checkout/main.go:checkout.getUserCart", "src/cart/CartService.cs:CartService.GetCart",
                                          "src/cart/CartService.cs:Store.Load", "src/cart/CartService.cs:Cache.Load"]},
        "neutral": {"services": ["pb"], "files": ["src/web/api.ts"], "functions": ["src/web/api.ts:*"]}}


def funcs(*names: str) -> dict[str, list[str]]:
    return {"services": [], "files": [], "functions": list(names)}


@pytest.mark.parametrize("entry", ["src/checkout/main.go:checkout.getUserCart", "src/checkout/main.go:(cs *checkout).getUserCart",
                                   "src/checkout/main.go:(*checkout).getUserCart", "src/checkout/main.go:getUserCart",
                                   "src/checkout/main.go:getUserCart()", "C:\\ws\\src\\checkout\\main.go:checkout.getUserCart",
                                   "./src/checkout/main.go:Other.getUserCart"])
def test_function_qualification_forms_match_the_unique_gold(entry: str) -> None:
    row = score_task(funcs(entry), "C:\\ws", TASK)
    assert (row["func_precision"], row["func_recall"]) == (1.0, 0.25)


def test_cpp_and_rust_path_separators_normalise() -> None:
    cpp = "src/currency/src/server.cpp"
    assert function_key(f"{cpp}:CurrencyService::Convert") == (cpp, "CurrencyService.Convert")
    assert function_key("src/x.rs:shipping_service::get_quote") == ("src/x.rs", "shipping_service.get_quote")


def test_an_ambiguous_leaf_is_not_credited_but_a_qualified_one_is() -> None:
    assert score_task(funcs("src/cart/CartService.cs:Load"), "", TASK)["func_precision"] == 0.0
    assert score_task(funcs("src/cart/CartService.cs:Store.Load"), "", TASK)["func_precision"] == 1.0


def test_wrong_file_duplicates_and_neutral_entries() -> None:
    cart = "src/cart/CartService.cs"
    row = score_task(funcs("src/cart/Other.cs:GetCart", f"{cart}:GetCart", f"{cart}:CartService.GetCart", "src/web/api.ts:handler",
                           "no path at all"), "", TASK)
    assert (row["func_precision"], row["func_recall"]) == (0.3333, 0.25)
    assert row["extra_functions"] == [":no path at all", "src/cart/Other.cs:GetCart"]


def test_services_normalise_and_complete_impact_needs_every_service_and_file() -> None:
    assert {service_key(s) for s in ("productcatalogservice", "src/product-catalog/", "Product Catalog")} == {"productcatalog"}
    answer = {"services": ["CartService", "checkout", "src/fraud-detection", "pb"], "functions": [],
              "files": [*TASK["gold"]["files"], "src/web/api.ts"]}
    row = score_task(answer, "", TASK)
    assert (row["service_precision"], row["service_recall"], row["file_precision"], row["complete_impact"]) == (1.0, 1.0, 1.0, True)
    row = score_task({**answer, "services": ["cart", "checkout"]}, "", TASK)
    assert (row["missed_services"], row["complete_impact"]) == (["frauddetection"], False)


def test_no_answer_scores_zero() -> None:
    row = score_task(None, "", TASK)
    assert (row["answer_parsed"], row["func_f1"], row["service_recall"], row["complete_impact"]) == (False, 0.0, 0.0, False)


def test_every_task_gold_scores_perfect_against_itself_and_the_prompt_is_well_formed() -> None:
    for task in load_tasks():
        row = score_task(task["gold"], "", task)
        assert [row[f"{m}_f1"] for m in ("service", "file", "func")] == [1.0, 1.0, 1.0], task["id"]
        assert '{"services": [' in PROMPT.format(task=task["prompt"])


@pytest.mark.skipif(not (WS / ".git").exists(), reason="needs the pinned checkout from `python -m bench.polyglot_arena index`")
def test_gold_entries_exist_at_the_pinned_commit() -> None:
    assert verify_gold() == []
