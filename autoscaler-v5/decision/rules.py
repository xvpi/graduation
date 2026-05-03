from __future__ import annotations
import math
from datetime import datetime, timezone
from typing import Dict, Any, Tuple


def _parse_iso(ts):
    if not ts:
        return None
    return datetime.fromisoformat(ts)


def decide_action(
    config: Dict[str, Any],
    predicted_qps: float,
    features: Dict[str, Any],
    current_replicas: int,
    state: Dict[str, Any],
) -> Tuple[str, int, str, Dict[str, Any]]:

    scaling = config["scaling"]
    thresholds = config["thresholds"]
    capacity_cfg = config["capacity"]

    min_replicas = int(scaling["min_replicas"])
    max_replicas = int(scaling["max_replicas"])

    # ===== 1️⃣ QPS驱动 =====
    capacity_per_pod = float(capacity_cfg["qps_per_pod"])
    R_qps = math.ceil(predicted_qps / max(capacity_per_pod, 1e-6))

    # ===== 2️⃣ Queue保护 =====
    if features["avg_queue_ms"] > thresholds["queue_ms_high"]:
        R_queue = current_replicas + 1
    else:
        R_queue = current_replicas

    # ===== 3️⃣ Pending保护 =====
    if features["pending_requests"] > thresholds["pending_high"]:
        R_pending = current_replicas + 1
    else:
        R_pending = current_replicas

    # ===== 4️⃣ GPU控制 =====
    if features["gpu_util"] > thresholds["gpu_high"]:
        R_gpu = current_replicas + 1
    elif features["gpu_util"] < thresholds["gpu_low"]:
        R_gpu = current_replicas - 1
    else:
        R_gpu = current_replicas

    # ===== 5️⃣ 融合 =====
    target = max(R_qps, R_queue, R_pending, R_gpu)

    target = max(min_replicas, min(max_replicas, target))

    # ===== 6️⃣ step控制 =====
    if target > current_replicas:
        final_target = current_replicas + 1
        action = "scale_out"
        reason = "scale_out_multi_signal"
        state["low_load_count"] = 0

    elif target < current_replicas:
        state["low_load_count"] = state.get("low_load_count", 0) + 1

        if state["low_load_count"] >= scaling["scale_in_consecutive_low_windows"]:
            final_target = current_replicas - 1
            action = "scale_in"
            reason = "scale_in_stable_low_load"
        else:
            final_target = current_replicas
            action = "none"
            reason = "waiting_scale_in_confirmation"

    else:
        final_target = current_replicas
        action = "none"
        reason = "stable"

    return action, final_target, reason, state