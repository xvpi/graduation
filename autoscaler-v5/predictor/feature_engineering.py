from __future__ import annotations
from typing import Dict, Any, List


def _to_float(row: Dict[str, Any], key: str) -> float:
    try:
        return float(row.get(key, 0.0))
    except (TypeError, ValueError):
        return 0.0


def build_window_features(prev_row: Dict[str, Any], curr_row: Dict[str, Any], interval_seconds: int) -> Dict[str, float]:
    prev_success = _to_float(prev_row, "request_success_total")
    curr_success = _to_float(curr_row, "request_success_total")

    prev_req_dur = _to_float(prev_row, "request_duration_us_total")
    curr_req_dur = _to_float(curr_row, "request_duration_us_total")

    prev_queue_dur = _to_float(prev_row, "queue_duration_us_total")
    curr_queue_dur = _to_float(curr_row, "queue_duration_us_total")

    delta_success = max(0.0, curr_success - prev_success)
    delta_req_dur = max(0.0, curr_req_dur - prev_req_dur)
    delta_queue_dur = max(0.0, curr_queue_dur - prev_queue_dur)

    qps = delta_success / interval_seconds if interval_seconds > 0 else 0.0

    avg_latency_ms = 0.0
    if delta_success > 0:
        avg_latency_ms = (delta_req_dur / delta_success) / 1000.0

    avg_queue_ms = 0.0
    if delta_success > 0:
        avg_queue_ms = (delta_queue_dur / delta_success) / 1000.0

    return {
        "qps": qps,
        "avg_latency_ms": avg_latency_ms,
        "avg_queue_ms": avg_queue_ms,
        "gpu_util": _to_float(curr_row, "gpu_util"),
        "gpu_memory_used_mb": _to_float(curr_row, "gpu_memory_used_mb"),
        "cpu_util": _to_float(curr_row, "cpu_util"),
        "pending_request_count": _to_float(curr_row, "pending_request_count"),
        "replicas": _to_float(curr_row, "replicas"),
    }


def build_feature_series(rows: List[Dict[str, Any]], interval_seconds: int) -> List[Dict[str, float]]:
    if len(rows) < 2:
        return []

    features: List[Dict[str, float]] = []
    for i in range(1, len(rows)):
        feat = build_window_features(rows[i - 1], rows[i], interval_seconds)
        features.append(feat)
    return features