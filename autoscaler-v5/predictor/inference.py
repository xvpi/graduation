from __future__ import annotations
from typing import List, Dict, Any
import torch
from predictor.feature_engineering import build_feature_series
from predictor.model_io import load_model


def predict_qps_with_lstm(config: Dict[str, Any], recent_rows: List[Dict[str, Any]]) -> float:
    interval_seconds = int(config["app"]["loop_interval_seconds"])
    sequence_length = int(config["model"]["sequence_length"])
    model_path = config["model"]["model_path"]

    features = build_feature_series(recent_rows, interval_seconds)
    qps_series = [item["qps"] for item in features]

    if len(qps_series) < sequence_length:
        return 0.0

    seq = qps_series[-sequence_length:]
    x = torch.tensor([[ [v] for v in seq ]], dtype=torch.float32)

    model, _ = load_model(model_path)
    with torch.no_grad():
        pred = model(x).item()

    return max(0.0, float(pred))