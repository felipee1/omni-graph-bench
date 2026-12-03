import random

from bench.dataset import Gold
from bench.metrics import acc_at, evaluate, hit_at, percentile, predicted, recall_at, reciprocal_rank


def locagent_labels(pred: list[str], gold: list[str], max_k: int) -> tuple[list[int], list[int]]:
    gt = [1 if i < len(gold) else 0 for i in range(max_k)]
    pr = [1 if i < len(pred[:max_k]) and pred[i] in gold else 0 for i in range(max_k)]
    return pr, gt


def locagent_acc(pred: list[str], gold: list[str], k: int, max_k: int) -> bool:
    pr, gt = locagent_labels(pred, gold, max_k)
    return sum(pr[:k]) == sum(gt[:k])


def locagent_recall(pred: list[str], gold: list[str], k: int, max_k: int) -> float:
    pr, gt = locagent_labels(pred, gold, max_k)
    return sum(pr[:k]) / sum(gt) if sum(gt) else 0.0


def test_matches_locagent_label_arrays_on_random_cases() -> None:
    rng = random.Random(7)
    universe = [f"f{i}.py" for i in range(30)]
    for _ in range(2000):
        gold = rng.sample(universe, rng.randint(1, 12))
        pred = rng.sample(universe, rng.randint(0, 20))
        for k in (1, 3, 5, 10):
            assert acc_at(pred, gold, k) == locagent_acc(pred, gold, k, 10)
        for k in (5, 10):
            assert recall_at(pred, gold, k, 10) == locagent_recall(pred, gold, k, 10)


def test_acc_is_strict_capped_at_k_and_hit_is_lenient() -> None:
    gold = ["a.py", "b.py"]
    pred = ["a.py", "x.py", "y.py", "b.py"]
    assert acc_at(pred, gold, 1)
    assert not acc_at(pred, gold, 3)
    assert hit_at(pred, gold, 3)
    assert acc_at(pred, gold, 5)
    assert not hit_at(["x.py"], gold, 5)


def test_recall_denominator_is_capped() -> None:
    gold = [f"g{i}" for i in range(12)]
    assert recall_at(gold, gold, 10, 10) == 1.0
    assert recall_at(gold, gold, 20, 10) == 1.0
    assert recall_at(gold[:6], gold, 20, 10) == 0.5


def test_reciprocal_rank() -> None:
    assert reciprocal_rank(["x", "y", "g"], ["g"]) == 1 / 3
    assert reciprocal_rank(["x"], ["g"]) == 0.0


def test_predicted_derives_modules_and_strips_init() -> None:
    pred = predicted(["a.py", "a.py", "b.py"], ["a.py:Cls.__init__", "a.py:Cls.run", "b.py:fn", "bad"])
    assert pred.files == ["a.py", "b.py"]
    assert pred.modules == ["a.py:Cls", "b.py:fn"]
    assert pred.functions == ["a.py:Cls", "a.py:Cls.run", "b.py:fn"]


def test_evaluate_skips_empty_gold_levels_and_averages() -> None:
    hit = predicted(["a.py"], ["a.py:f"])
    miss = predicted([], [])
    gold = Gold(["a.py"], ["a.py:f"], ["a.py:f"])
    file_only = Gold(["a.py"], [], [])
    report = evaluate([(hit, gold), (miss, gold), (hit, file_only)])
    assert report["file"]["n"] == 3
    assert report["file"]["Acc@1"] == round(2 / 3, 4)
    assert report["function"]["n"] == 2
    assert report["function"]["Acc@5"] == 0.5
    assert report["function"]["MRR"] == 0.5


def test_percentile() -> None:
    assert percentile([1.0, 2.0, 3.0, 4.0], 50) == 2.5
    assert percentile([5.0], 99) == 5.0
