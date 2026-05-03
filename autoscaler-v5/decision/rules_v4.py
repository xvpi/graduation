from __future__ import annotations
import math
from datetime import datetime, timezone
from typing import Dict, Any, Tuple, List


def _parse_iso(ts):
    if not ts:
        return None
    return datetime.fromisoformat(ts)


def _in_cooldown(last_scale_time: str | None, cooldown_seconds: int) -> bool:
    ts = _parse_iso(last_scale_time)
    if ts is None:
        return False
    return (datetime.now(timezone.utc) - ts).total_seconds() < cooldown_seconds


def _local_desired(
    model_cfg: Dict[str, Any],
    predicted_qps: float,
    features: Dict[str, Any],
    current: int,
    ablation: Dict[str, Any] | None = None,
) -> Tuple[int, float]:
    thresholds = model_cfg["thresholds"]
    qps_per_pod = float(model_cfg["qps_per_pod"])
    abl = ablation or {}

    multi_signal = abl.get("multi_signal_enabled", True)
    queue_trigger = abl.get("queue_trigger_enabled", True)

    r_qps = math.ceil(predicted_qps / max(qps_per_pod, 1e-6))

    if multi_signal:
        r_queue = current + 1 if queue_trigger and features["avg_queue_ms"] > thresholds["queue_ms_high"] else current
        r_pending = current + 1 if features["pending_requests"] > thresholds["pending_high"] else current
        r_gpu = current + 1 if features["gpu_util"] > thresholds["gpu_high"] else current
    else:
        r_queue = current
        r_pending = current
        r_gpu = current

    desired = max(r_qps, r_queue, r_pending, r_gpu)
    desired = max(int(model_cfg["min_replicas"]), min(int(model_cfg["max_replicas"]), desired))

    pressure_score = (
        float(model_cfg["priority"]) * 100.0
        + predicted_qps * 10.0
        + features["avg_queue_ms"] * 50.0
        + features["pending_requests"] * 20.0
        + features["gpu_util"] * 10.0
    )
    return desired, pressure_score


def _local_desired_threshold(
    model_cfg: Dict[str, Any],
    features: Dict[str, Any],
    current: int,
) -> int:
    """Reactive threshold-based scaling: uses current QPS, no prediction."""
    qps_per_pod = float(model_cfg["qps_per_pod"])
    actual_qps = float(features.get("actual_qps", 0.0))
    thresholds = model_cfg["thresholds"]

    # Scale out when current QPS/pod exceeds capacity
    desired_qps = math.ceil(actual_qps / max(qps_per_pod, 1e-6))

    # Queue-driven burst trigger (reactive, not predictive)
    queue_burst = current + 1 if features["avg_queue_ms"] > thresholds["queue_ms_high"] else current

    desired = max(desired_qps, queue_burst)
    desired = max(int(model_cfg["min_replicas"]), min(int(model_cfg["max_replicas"]), desired))
    return desired


def _allow_scale_in(
    model_cfg: Dict[str, Any],
    features: Dict[str, Any],
    predicted_qps: float,
    current: int,
    state: Dict[str, Any],
) -> bool:
    thresholds = model_cfg["thresholds"]
    low_count = int(state.get("low_load_count", 0))

    low_qps = predicted_qps <= thresholds["low_load_qps_per_pod"] * max(current, 1)
    low_queue = features["avg_queue_ms"] <= thresholds["low_queue_ms"]
    low_gpu = features["gpu_util"] <= thresholds["gpu_low"]
    no_pending = features["pending_requests"] <= 0.0

    if low_qps and low_queue and low_gpu and no_pending:
        low_count += 1
    else:
        low_count = 0

    state["low_load_count"] = low_count
    return low_count >= int(model_cfg.get("scale_in_consecutive_low_windows", 3))


def _allow_scale_in_threshold(
    model_cfg: Dict[str, Any],
    features: Dict[str, Any],
    current: int,
    state: Dict[str, Any],
) -> bool:
    """Scale-in check for threshold strategy — uses current QPS, not predicted."""
    thresholds = model_cfg["thresholds"]
    low_count = int(state.get("low_load_count", 0))

    actual_qps = float(features.get("actual_qps", 0.0))
    low_qps = actual_qps <= thresholds["low_load_qps_per_pod"] * max(current, 1)
    low_queue = features["avg_queue_ms"] <= thresholds["low_queue_ms"]
    low_gpu = features["gpu_util"] <= thresholds["gpu_low"]
    no_pending = features["pending_requests"] <= 0.0

    if low_qps and low_queue and low_gpu and no_pending:
        low_count += 1
    else:
        low_count = 0

    state["low_load_count"] = low_count
    return low_count >= int(model_cfg.get("scale_in_consecutive_low_windows", 3))


# ---------------------------------------------------------------------------
#  strategy: static
# ---------------------------------------------------------------------------
def _decide_static(
    model_runtime: Dict[str, Dict[str, Any]],
) -> Dict[str, Dict[str, Any]]:
    decisions: Dict[str, Dict[str, Any]] = {}
    for name, rt in model_runtime.items():
        current = int(rt["current_replicas"])
        decisions[name] = {
            "current_replicas": current,
            "target_replicas": current,
            "allocated_target": current,
            "action": "none",
            "reason": "static_strategy",
            "updated_state": rt["state"],
            "pressure_score": 0.0,
            "local_target": current,
        }
    return decisions


# ---------------------------------------------------------------------------
#  strategy: threshold (reactive, no prediction)
# ---------------------------------------------------------------------------
def _decide_threshold(
    config: Dict[str, Any],
    model_runtime: Dict[str, Dict[str, Any]],
) -> Dict[str, Dict[str, Any]]:
    cooldown = int(config["global"]["rebalance_cooldown_seconds"])
    max_actions = int(config["global"]["max_scale_actions_per_loop"])
    decisions: Dict[str, Dict[str, Any]] = {}
    action_count = 0

    # Sort by priority (lower number = higher priority)
    ranked = sorted(
        model_runtime.items(),
        key=lambda kv: int(kv[1]["model_cfg"].get("priority", 99)),
    )

    for name, rt in ranked:
        model_cfg = rt["model_cfg"]
        features = rt["features"]
        current = int(rt["current_replicas"])
        state = rt["state"]

        desired = _local_desired_threshold(model_cfg, features, current)
        allow_down = _allow_scale_in_threshold(model_cfg, features, current, state)

        if action_count >= max_actions:
            final_target = current
            action = "none"
            reason = "max_scale_actions_per_loop_reached"
        elif desired > current:
            if _in_cooldown(state.get("last_scale_time"), cooldown):
                final_target = current
                action = "none"
                reason = "cooldown_active"
            else:
                final_target = current + 1
                action = "scale_out"
                reason = "threshold_qps_high"
                action_count += 1
                state["low_load_count"] = 0
        elif desired < current and allow_down:
            if _in_cooldown(state.get("last_scale_time"), cooldown):
                final_target = current
                action = "none"
                reason = "cooldown_active"
            else:
                final_target = current - 1
                action = "scale_in"
                reason = "threshold_qps_low"
                action_count += 1
        else:
            final_target = current
            action = "none"
            reason = "stable"

        final_target = max(
            int(model_cfg["min_replicas"]),
            min(int(model_cfg["max_replicas"]), final_target),
        )

        decisions[name] = {
            "current_replicas": current,
            "target_replicas": final_target,
            "allocated_target": desired,
            "action": action,
            "reason": reason,
            "updated_state": state,
            "pressure_score": float(features.get("actual_qps", 0.0)),
            "local_target": desired,
        }

    return decisions


# ---------------------------------------------------------------------------
#  main entry point
# ---------------------------------------------------------------------------
def decide_actions_v4(
    config: Dict[str, Any],
    model_runtime: Dict[str, Dict[str, Any]],
) -> Dict[str, Dict[str, Any]]:
    """
    model_runtime[name] = {
      model_cfg, predicted_qps, features, current_replicas, state
    }

    Reads from config:
      - strategy: "static" | "threshold" | "moving_average" | "lstm"
      - ablation: { multi_signal_enabled, queue_trigger_enabled, gpu_budget_enabled }
    """
    strategy = config.get("strategy", "lstm")
    ablation = config.get("ablation", {})
    gpu_budget_enabled = ablation.get("gpu_budget_enabled", True)

    # ---- static ----
    if strategy == "static":
        return _decide_static(model_runtime)

    # ---- threshold ----
    if strategy == "threshold":
        return _decide_threshold(config, model_runtime)

    # ---- moving_average / lstm (prediction-based with optional budget) ----
    budget = int(config["global"]["total_gpu_budget"])
    cooldown = int(config["global"]["rebalance_cooldown_seconds"])

    # 1) 每模型局部目标
    provisional: Dict[str, Dict[str, Any]] = {}
    min_total = 0

    for name, rt in model_runtime.items():
        model_cfg = rt["model_cfg"]
        predicted_qps = float(rt["predicted_qps"])
        features = rt["features"]
        current = int(rt["current_replicas"])
        state = rt["state"]

        local_target, pressure_score = _local_desired(
            model_cfg, predicted_qps, features, current, ablation
        )
        min_r = int(model_cfg["min_replicas"])
        max_r = int(model_cfg["max_replicas"])
        min_total += min_r

        allow_down = _allow_scale_in(model_cfg, features, predicted_qps, current, state)

        provisional[name] = {
            "current_replicas": current,
            "min_replicas": min_r,
            "max_replicas": max_r,
            "local_target": local_target,
            "pressure_score": pressure_score,
            "allow_scale_in": allow_down,
            "state": state,
        }

    # 2) 分配副本
    if gpu_budget_enabled:
        if min_total > budget:
            raise RuntimeError(f"sum(min_replicas)={min_total} > total_gpu_budget={budget}")

        allocated = {name: info["min_replicas"] for name, info in provisional.items()}
        remaining = budget - sum(allocated.values())

        ranked = sorted(
            provisional.items(),
            key=lambda kv: kv[1]["pressure_score"],
            reverse=True,
        )

        changed = True
        while remaining > 0 and changed:
            changed = False
            for name, info in ranked:
                if remaining <= 0:
                    break
                if allocated[name] < info["local_target"]:
                    allocated[name] += 1
                    remaining -= 1
                    changed = True
    else:
        # No global budget: each model uses its local target directly
        allocated = {
            name: info["local_target"] for name, info in provisional.items()
        }
        ranked = sorted(
            provisional.items(),
            key=lambda kv: kv[1]["pressure_score"],
            reverse=True,
        )

    # 3) 最终决策
    decisions: Dict[str, Dict[str, Any]] = {}
    action_count = 0
    max_actions = int(config["global"]["max_scale_actions_per_loop"])

    for name, info in ranked:
        current = info["current_replicas"]
        desired = allocated[name]
        state = info["state"]

        if action_count >= max_actions:
            final_target = current
            action = "none"
            reason = "max_scale_actions_per_loop_reached"
        elif desired > current:
            if _in_cooldown(state.get("last_scale_time"), cooldown):
                final_target = current
                action = "none"
                reason = "cooldown_active"
            else:
                final_target = current + 1
                action = "scale_out"
                reason = "global_budget_allocated" if gpu_budget_enabled else "local_target_exceeded"
                action_count += 1
                state["low_load_count"] = 0
        elif desired < current and info["allow_scale_in"]:
            if _in_cooldown(state.get("last_scale_time"), cooldown):
                final_target = current
                action = "none"
                reason = "cooldown_active"
            else:
                final_target = current - 1
                action = "scale_in"
                reason = "global_rebalance_scale_in" if gpu_budget_enabled else "local_target_below"
                action_count += 1
        else:
            final_target = current
            action = "none"
            reason = "stable"

        final_target = max(info["min_replicas"], min(info["max_replicas"], final_target))

        decisions[name] = {
            "current_replicas": current,
            "target_replicas": final_target,
            "allocated_target": allocated[name],
            "action": action,
            "reason": reason,
            "updated_state": state,
            "pressure_score": info["pressure_score"],
            "local_target": info["local_target"],
        }

    return decisions
