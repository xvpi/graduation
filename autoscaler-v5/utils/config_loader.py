from __future__ import annotations
import yaml
from pathlib import Path
from typing import Any, Dict
from datetime import datetime, timezone


def _build_run_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def load_config(path: str = "config/config.yaml") -> Dict[str, Any]:
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with config_path.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    app_cfg = config.setdefault("app", {})
    storage_cfg = config.setdefault("storage", {})

    run_id = app_cfg.get("run_id")
    if not run_id:
        run_id = _build_run_id()
        app_cfg["run_id"] = run_id

    runs_base_dir = storage_cfg.get("runs_base_dir", "storage/runs")
    run_dir = Path(runs_base_dir) / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    storage_cfg["run_dir"] = str(run_dir)
    storage_cfg["metrics_csv_path"] = str(run_dir / "metrics.csv")
    storage_cfg["actions_log_path"] = str(run_dir / "actions.log")
    storage_cfg["state_json_path"] = str(run_dir / "state.json")

    return config