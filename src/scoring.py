from __future__ import annotations


def calculate_final_score(
    match_score: float,
    interest_score: float,
    weights: dict[str, float] | None = None,
) -> float:
    weights = weights or {"match": 0.6, "interest": 0.4}
    final_score = (weights["match"] * match_score) + (weights["interest"] * interest_score)
    return round(final_score, 2)
