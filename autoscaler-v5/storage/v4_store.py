from __future__ import annotations
import csv
import json
from pathlib import Path
from typing import Dict, Any, List


GLOBAL_FIELDS = [
    "timestamp",
    "run_id",
    "total_replicas",
    "total_target_replicas",
    "total_predicted_qps",
    "avg_gpu_util",
    "avg_cpu_util",
    "budget",
]


def append_jsonl(path: str, row: Dict[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def append_global_summary(path: str, row: Dict[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    exists = p.exists()
    with p.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=GLOBAL_FIELDS)
        if not exists:
            writer.writeheader()
        writer.writerow({k: row.get(k, "") for k in GLOBAL_FIELDS})


def read_recent_csv_rows(csv_path: str, limit: int) -> List[Dict[str, Any]]:
    p = Path(csv_path)
    if not p.exists():
        return []
    with p.open("r", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows[-limit:] if rows else []