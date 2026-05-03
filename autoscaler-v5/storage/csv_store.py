from __future__ import annotations
import csv
from pathlib import Path
from typing import Dict, Any, List


METRICS_FIELDS = [
    "run_id",
    "timestamp",
    "model_name",
    "request_success_total",
    "request_duration_us_total",
    "queue_duration_us_total",
    "compute_input_us_total",
    "compute_infer_us_total",
    "compute_output_us_total",
    "pending_request_count",
    "model_load_duration_secs",
    "gpu_util",
    "gpu_memory_used_mb",
    "gpu_power_w",
    "cpu_util",
    "cpu_memory_used_mb",
    "replicas",
]


def append_metrics_row(csv_path: str, row: Dict[str, Any]) -> None:
    path = Path(csv_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    file_exists = path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=METRICS_FIELDS)
        if not file_exists:
            writer.writeheader()
        writer.writerow({field: row.get(field, "") for field in METRICS_FIELDS})


def read_recent_metrics(csv_path: str, limit: int) -> List[Dict[str, Any]]:
    path = Path(csv_path)
    if not path.exists():
        return []

    with path.open("r", newline="", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
        if not reader:
            return []
        return reader[-limit:]
    
def read_all_metrics(csv_path: str) -> List[Dict[str, Any]]:
    path = Path(csv_path)
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))