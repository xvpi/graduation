from __future__ import annotations
from datetime import datetime, timezone
from typing import Dict, Any

from collector.prometheus_client import PrometheusClient


def collect_metrics(config: Dict[str, Any]) -> Dict[str, Any]:
    prom = PrometheusClient(config["prometheus"]["base_url"])
    queries = config["queries"]

    metrics = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "qps": prom.query(queries["qps"]),
        "p95_latency_ms": prom.query(queries["p95_latency_ms"]),
        "gpu_util": prom.query(queries["gpu_util"]),
        "replicas": int(round(prom.query(queries["replicas"]))),
    }
    return metrics