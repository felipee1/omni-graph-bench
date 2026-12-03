import math
from collections.abc import Sequence
from dataclasses import dataclass

from bench.dataset import Gold, strip_init, unique

ACC_K = {"file": (1, 3, 5, 10), "module": (5, 10), "function": (5, 10)}
RECALL_K = {"file": (), "module": (), "function": (10, 20)}
# LocAgent's recall denominator is min(|gold|, max_k) where max_k is the largest k of its default list per level
LOCAGENT_MAX_K = {"file": 5, "module": 10, "function": 10}


@dataclass
class Prediction:
    files: list[str]
    modules: list[str]
    functions: list[str]


def predicted(files: Sequence[str], symbols: Sequence[str]) -> Prediction:
    pairs = [(s.split(":")[0], s.split(":")[-1]) for s in symbols if ":" in s]
    return Prediction(
        files=unique(files),
        modules=unique(f"{f}:{q.split('.')[0]}" for f, q in pairs),
        functions=unique(f"{f}:{strip_init(q)}" for f, q in pairs),
    )


def hits(pred: Sequence[str], gold: Sequence[str], k: int) -> int:
    wanted = set(gold)
    return sum(1 for item in pred[:k] if item in wanted)


def acc_at(pred: Sequence[str], gold: Sequence[str], k: int) -> bool:
    return hits(pred, gold, k) == min(len(set(gold)), k)


def hit_at(pred: Sequence[str], gold: Sequence[str], k: int) -> bool:
    return hits(pred, gold, k) > 0


def recall_at(pred: Sequence[str], gold: Sequence[str], k: int, cap: int) -> float:
    return hits(pred, gold, k) / min(len(set(gold)), max(cap, k))


def reciprocal_rank(pred: Sequence[str], gold: Sequence[str], k: int = 20) -> float:
    wanted = set(gold)
    return next((1.0 / rank for rank, item in enumerate(pred[:k], 1) if item in wanted), 0.0)


def level_scores(level: str, pred: Sequence[str], gold: Sequence[str]) -> dict[str, float]:
    scores: dict[str, float] = {}
    for k in ACC_K[level]:
        scores[f"Acc@{k}"] = float(acc_at(pred, gold, k))
        scores[f"Hit@{k}"] = float(hit_at(pred, gold, k))
    for k in RECALL_K[level]:
        scores[f"Recall@{k}"] = recall_at(pred, gold, k, LOCAGENT_MAX_K[level])
    if level == "function":
        scores["MRR"] = reciprocal_rank(pred, gold)
    return scores


def evaluate(pairs: Sequence[tuple[Prediction, Gold]]) -> dict[str, dict[str, float]]:
    report: dict[str, dict[str, float]] = {}
    for level in ACC_K:
        rows = [level_scores(level, getattr(p, level + "s"), getattr(g, level + "s"))
                for p, g in pairs if getattr(g, level + "s")]
        names = list(rows[0]) if rows else []
        report[level] = {name: round(sum(r[name] for r in rows) / len(rows), 4) for name in names}
        report[level]["n"] = len(rows)
    return report


def percentile(values: Sequence[float], q: float) -> float:
    if not values:
        return math.nan
    ordered = sorted(values)
    position = (len(ordered) - 1) * q / 100
    low, high = math.floor(position), math.ceil(position)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)
