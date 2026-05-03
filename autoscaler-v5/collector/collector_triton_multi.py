from __future__ import annotations
from datetime import datetime, timezone
from typing import Dict, Any, List

from collector.triton_metrics_parser import fetch_triton_metrics


def _safe_get(d: Dict[str, Any], key: str, default: float = 0.0) -> float:
    value = d.get(key, default)
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def collect_one_model_metrics(metrics_url: str, model_name: str) -> Dict[str, Any]:
    triton_data = fetch_triton_metrics(metrics_url)
    models = triton_data["models"]
    gpu = triton_data["gpu"]
    system = triton_data["system"]

    model_metrics = models.get(model_name, {})

    record: Dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model_name": model_name,
        "request_success_total": _safe_get(model_metrics, "nv_inference_request_success"),
        "request_duration_us_total": _safe_get(model_metrics, "nv_inference_request_duration_us"),
        "queue_duration_us_total": _safe_get(model_metrics, "nv_inference_queue_duration_us"),
        "compute_input_us_total": _safe_get(model_metrics, "nv_inference_compute_input_duration_us"),
        "compute_infer_us_total": _safe_get(model_metrics, "nv_inference_compute_infer_duration_us"),
        "compute_output_us_total": _safe_get(model_metrics, "nv_inference_compute_output_duration_us"),
        "pending_request_count": _safe_get(model_metrics, "nv_inference_pending_request_count"),
        "model_load_duration_secs": _safe_get(model_metrics, "nv_model_load_duration_secs"),
    }

    if gpu:
        first_gpu = next(iter(gpu.values()))
        record["gpu_util"] = _safe_get(first_gpu, "nv_gpu_utilization")
        record["gpu_memory_used_mb"] = _safe_get(first_gpu, "nv_gpu_memory_used_bytes") / (1024 * 1024)
        record["gpu_power_w"] = _safe_get(first_gpu, "nv_gpu_power_usage")
    else:
        record["gpu_util"] = 0.0
        record["gpu_memory_used_mb"] = 0.0
        record["gpu_power_w"] = 0.0

    record["cpu_util"] = _safe_get(system, "nv_cpu_utilization")
    record["cpu_memory_used_mb"] = _safe_get(system, "nv_cpu_memory_used_bytes") / (1024 * 1024)

    return record


def collect_all_models_metrics(models_cfg: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for model in models_cfg:
        name = model["name"]
        out[name] = collect_one_model_metrics(
            metrics_url=model["metrics_url"],
            model_name=name,
        )
    return out