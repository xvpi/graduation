from __future__ import annotations
from typing import List, Dict, Any


def _safe_float(x, default=0.0):
    try:
        return float(x)
    except Exception:
        return default


def build_features(rows: List[Dict[str, Any]], interval_seconds: int) -> Dict[str, float]:
    """
    从 recent metrics 构造决策特征
    """
    if len(rows) < 2:
        return {
            "actual_qps": 0.0,
            "avg_latency_ms": 0.0,
            "avg_queue_ms": 0.0,
            "pending_requests": 0.0,
            "gpu_util": 0.0,
            "cpu_util": 0.0,
            "qps_per_replica": 0.0,
        }

    # 取最后 N 条
    window = rows[-5:]

    qps_list = []
    latency_list = []
    queue_list = []
    pending_list = []
    gpu_list = []
    cpu_list = []
    replica_list = []

    for i in range(1, len(window)):
        prev = window[i - 1]
        curr = window[i]

        delta_success = _safe_float(curr["request_success_total"]) - _safe_float(prev["request_success_total"])
        delta_req_us = _safe_float(curr["request_duration_us_total"]) - _safe_float(prev["request_duration_us_total"])
        delta_queue_us = _safe_float(curr["queue_duration_us_total"]) - _safe_float(prev["queue_duration_us_total"])

        delta_success = max(delta_success, 0.0)

        qps = delta_success / interval_seconds
        qps_list.append(qps)

        if delta_success > 0:
            latency_ms = (delta_req_us / delta_success) / 1000.0
            queue_ms = (delta_queue_us / delta_success) / 1000.0
        else:
            latency_ms = 0.0
            queue_ms = 0.0

        latency_list.append(latency_ms)
        queue_list.append(queue_ms)

        pending_list.append(_safe_float(curr.get("pending_request_count", 0.0)))
        gpu_list.append(_safe_float(curr.get("gpu_util", 0.0)))
        cpu_list.append(_safe_float(curr.get("cpu_util", 0.0)))
        replica_list.append(_safe_float(curr.get("replicas", 1.0)))

    def avg(lst):
        return sum(lst) / len(lst) if lst else 0.0

    actual_qps = avg(qps_list)
    replicas = max(1.0, avg(replica_list))

    return {
        "actual_qps": actual_qps,
        "avg_latency_ms": avg(latency_list),
        "avg_queue_ms": avg(queue_list),
        "pending_requests": avg(pending_list),
        "gpu_util": avg(gpu_list),
        "cpu_util": avg(cpu_list),
        "qps_per_replica": actual_qps / replicas,
    }