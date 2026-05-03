from __future__ import annotations
import re
import requests
from typing import Dict, Any

METRIC_LINE_RE = re.compile(
    r'^([a-zA-Z_:][a-zA-Z0-9_:]*)\{([^}]*)\}\s+([0-9eE+\-\.]+)$|^([a-zA-Z_:][a-zA-Z0-9_:]*)\s+([0-9eE+\-\.]+)$'
)


def parse_labels(label_str: str) -> Dict[str, str]:
    labels: Dict[str, str] = {}
    if not label_str:
        return labels
    parts = re.findall(r'(\w+)="([^"]*)"', label_str)
    for k, v in parts:
        labels[k] = v
    return labels


def fetch_triton_metrics(metrics_url: str) -> Dict[str, Any]:
    resp = requests.get(metrics_url, timeout=10)
    resp.raise_for_status()
    text = resp.text

    parsed: Dict[str, Any] = {
        "models": {},
        "gpu": {},
        "system": {},
    }

    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        m = METRIC_LINE_RE.match(line)
        if not m:
            continue

        if m.group(1):
            metric_name = m.group(1)
            labels = parse_labels(m.group(2))
            value = float(m.group(3))
        else:
            metric_name = m.group(4)
            labels = {}
            value = float(m.group(5))

        model = labels.get("model")

        if metric_name.startswith("nv_inference_") and model:
            parsed["models"].setdefault(model, {})
            parsed["models"][model][metric_name] = value
        elif metric_name.startswith("nv_model_") and model:
            parsed["models"].setdefault(model, {})
            parsed["models"][model][metric_name] = value
        elif metric_name.startswith("nv_gpu_") or metric_name == "nv_energy_consumption":
            gpu_uuid = labels.get("gpu_uuid", "default")
            parsed["gpu"].setdefault(gpu_uuid, {})
            parsed["gpu"][gpu_uuid][metric_name] = value
        elif metric_name.startswith("nv_cpu_") or metric_name.startswith("nv_pinned_memory_"):
            parsed["system"][metric_name] = value

    return parsed