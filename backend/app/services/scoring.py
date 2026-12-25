"""Deterministic scoring: the model judges each requirement, the code does the maths."""
from app.schemas.analysis import Match

WEIGHTS = {"must": 2, "nice": 1}
CREDIT = {"met": 1.0, "partial": 0.5, "missing": 0.0}


def score(matches: list[Match]) -> int:
    total = sum(WEIGHTS[m.importance] for m in matches)
    if not total:
        return 0
    return round(100 * sum(WEIGHTS[m.importance] * CREDIT[m.status] for m in matches) / total)
