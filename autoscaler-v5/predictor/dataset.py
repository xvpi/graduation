from __future__ import annotations
from typing import List, Tuple
import numpy as np
from predictor.feature_engineering import build_feature_series


def build_qps_sequence_dataset(
    rows: List[dict],
    interval_seconds: int,
    sequence_length: int,
) -> Tuple[np.ndarray, np.ndarray]:
    features = build_feature_series(rows, interval_seconds)
    qps_series = [item["qps"] for item in features]

    if len(qps_series) <= sequence_length:
        return np.empty((0, sequence_length, 1), dtype=np.float32), np.empty((0,), dtype=np.float32)

    xs = []
    ys = []

    for i in range(len(qps_series) - sequence_length):
        seq = qps_series[i:i + sequence_length]
        target = qps_series[i + sequence_length]
        xs.append([[v] for v in seq])
        ys.append(target)

    return np.array(xs, dtype=np.float32), np.array(ys, dtype=np.float32)