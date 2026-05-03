from __future__ import annotations
from typing import Dict, Any, List

from predictor.baseline import (
    naive_predict,
    moving_average_predict,
    static_predict,
    threshold_predict,
)
from predictor.feature_engineering import build_feature_series
from predictor.inference import predict_qps_with_lstm


def predict_qps(config: Dict[str, Any], recent_rows: List[Dict[str, Any]]) -> float:
    predictor_type = config["predictor"]["type"]

    if predictor_type == "static":
        return static_predict()

    if predictor_type == "lstm":
        return predict_qps_with_lstm(config, recent_rows)

    interval_seconds = int(config["app"]["loop_interval_seconds"])
    feature_series = build_feature_series(recent_rows, interval_seconds)
    qps_series = [item["qps"] for item in feature_series if "qps" in item]

    if predictor_type == "threshold":
        return threshold_predict(qps_series)

    if predictor_type == "naive":
        return naive_predict(qps_series)

    if predictor_type == "moving_average":
        window = int(config["predictor"].get("moving_average_window", 3))
        return moving_average_predict(qps_series, window=window)

    raise ValueError(f"Unsupported predictor type: {predictor_type}")