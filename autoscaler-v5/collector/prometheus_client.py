from __future__ import annotations
import requests
from typing import Any, Dict


class PrometheusClient:
    def __init__(self, base_url: str, timeout: int = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def query(self, promql: str) -> float:
        url = f"{self.base_url}/api/v1/query"
        resp = requests.get(url, params={"query": promql}, timeout=self.timeout)
        resp.raise_for_status()
        data: Dict[str, Any] = resp.json()

        if data.get("status") != "success":
            raise RuntimeError(f"Prometheus query failed: {data}")

        results = data.get("data", {}).get("result", [])
        if not results:
            return 0.0

        value = results[0].get("value", [])
        if len(value) < 2:
            return 0.0

        try:
            return float(value[1])
        except (TypeError, ValueError):
            return 0.0