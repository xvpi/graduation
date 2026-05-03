from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, Any
from datetime import datetime, timezone


DEFAULT_STATE = {
    "last_scale_time": None,
    "low_load_count": 0
}


def load_state(path: str = "storage/state.json") -> Dict[str, Any]:
    file_path = Path(path)
    if not file_path.exists():
        return DEFAULT_STATE.copy()

    with file_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state: Dict[str, Any], path: str = "storage/state.json") -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with file_path.open("w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()