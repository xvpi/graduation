from __future__ import annotations
from typing import List


def naive_predict(series: List[float]) -> float:
    if not series:
        return 0.0
    return float(series[-1])


def moving_average_predict(series: List[float], window: int = 3) -> float:
    if not series:
        return 0.0
    window = max(1, min(window, len(series)))
    subset = series[-window:]
    return float(sum(subset) / len(subset))


def static_predict() -> float:
    """Always return 0 — used for static (no-scaling) strategy."""
    return 0.0


def threshold_predict(series: List[float]) -> float:
    """Return most recent QPS — used for reactive threshold-based strategy."""
    if not series:
        return 0.0
    return float(series[-1])