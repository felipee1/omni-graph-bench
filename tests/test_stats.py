import pytest

from bench.dataset import Gold
from bench.stats import DROPPED, analyse, bootstrap_ci, drop_tests, holm, mcnemar, scores, signed_rank


def test_holm_matches_hand_computed_step_down() -> None:
    assert holm([0.01, 0.04, 0.03, 0.005]) == pytest.approx([0.03, 0.06, 0.06, 0.02])
    assert holm([0.5, 0.9]) == [1.0, 1.0]


def test_exact_mcnemar_uses_only_discordant_pairs() -> None:
    assert mcnemar([1] * 8 + [0] * 2, [0] * 10) == pytest.approx(2 * 0.5**8)
    assert mcnemar([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0
    assert mcnemar([1, 0] * 5, [0, 1] * 5) == 1.0


def test_wilcoxon_drops_zeros_and_handles_all_zero() -> None:
    assert signed_rank([0.0, 0.0]) == 1.0
    assert signed_rank([0.0] * 5 + [0.5] * 10) == pytest.approx(signed_rank([0.5] * 10))
    assert signed_rank([0.5] * 10) < 0.01


def test_bootstrap_ci_is_seeded_and_brackets_the_mean() -> None:
    diffs = [1.0, 0.0, 0.0, 1.0, -1.0, 1.0, 0.0, 1.0]
    low, high = bootstrap_ci(diffs)
    assert (low, high) == bootstrap_ci(diffs)
    assert low < sum(diffs) / len(diffs) < high
    assert bootstrap_ci([0.5] * 4) == (0.5, 0.5)


def test_tests_dropped_and_intent_to_treat() -> None:
    row = {"instance_id": "a", "files": ["tests/test_x.py", "pkg/x.py"], "symbols": ["tests/test_x.py:test_f", "pkg/x.py:f"]}
    assert drop_tests(row)["files"] == ["pkg/x.py"]
    assert drop_tests(row)["symbols"] == ["pkg/x.py:f"]
    golds = {"a": Gold(["pkg/x.py"], ["pkg/x.py:f"], ["pkg/x.py:f"]), "b": Gold(["pkg/y.py"], [], [])}
    got = scores([row], golds)
    assert got["a"]["file Acc@1"] == 0.0 and got["a"]["file Acc@3"] == 1.0
    assert got["b"]["file Acc@5"] == 0.0 and "function MRR" not in got["b"]


def test_analyse_holm_covers_only_preregistered_primary_rows() -> None:
    golds = {str(i): Gold([f"m{i}.py"], [f"m{i}.py:f"], [f"m{i}.py:f"]) for i in range(6)}
    good = [{"instance_id": str(i), "files": [f"m{i}.py"], "symbols": [f"m{i}.py:f"]} for i in range(6)]
    bad = [{"instance_id": str(i), "files": ["tests/test_a.py", f"m{i}.py"], "symbols": [f"m{i}.py:f"]} for i in range(6)]
    text, found = analyse({"omnigraph_search": good, "bm25": bad}, golds)
    assert "bm25" + DROPPED in text
    primary = [r for r in found if "p_holm" in r]
    assert len(primary) == 3 and all(r["baseline"] == "bm25" for r in primary)
    dropped = next(r for r in found if r["baseline"] == "bm25" + DROPPED and r["metric"] == "file Acc@1")
    assert dropped["diff"] == 0.0 and dropped["posthoc"]
