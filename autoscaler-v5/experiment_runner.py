"""
实验编排器 — 自动运行所有对比实验和消融实验

用法：
  cd /sdb/TrainingPlatform/ScheduleTest/autoscaler-v5
  python experiment_runner.py                 # 运行全部实验
  python experiment_runner.py --dry-run       # 预览实验计划
  python experiment_runner.py --only comparison  # 只跑对比实验
  python experiment_runner.py --only ablation    # 只跑消融实验
  python experiment_runner.py --resume-from 5    # 从第5个实验续跑

前置条件：
  - 3 个 port-forward 已在终端开启
  - conda activate triton-autoscaler
  - deploy/pod/svc 正常运行
"""
from __future__ import annotations
import argparse
import csv
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Any

import yaml


# ---- Config ----
BASE_DIR = Path("/sdb/TrainingPlatform/ScheduleTest/autoscaler-v5")
CONFIG_TEMPLATE = BASE_DIR / "config" / "config_v5.yaml"
SEND_SCRIPT = Path("/sdb/TrainingPlatform/ScheduleTest/exp_yaml/send_multi_model_schedule_experiment.py")
MANIFEST_PATH = BASE_DIR / "storage" / "experiment_manifest.csv"

LOAD_PATTERNS = ["staircase", "sine", "burst"]
MODELS = ["vit", "eb7", "fasterrcnn"]


def build_experiment_matrix() -> List[Dict[str, Any]]:
    """Return list of dicts: {strategy, load_pattern, ablation_name, ablation_cfg}"""
    runs = []

    # ---- 对比实验：4 策略 × 3 负载模式 ----
    for strategy in ["static", "threshold", "moving_average", "lstm"]:
        for pattern in LOAD_PATTERNS:
            runs.append({
                "strategy": strategy,
                "load_pattern": pattern,
                "experiment_type": "comparison",
                "ablation_name": "none",
                "ablation_cfg": {},  # full features
            })

    # ---- 消融实验：仅 burst 负载 ----
    ablation_variants = [
        {
            "ablation_name": "single_signal",
            "ablation_cfg": {"multi_signal_enabled": False, "queue_trigger_enabled": True, "gpu_budget_enabled": True},
            "description": "仅用 QPS 信号决策，关闭 queue/pending/GPU 多信号融合",
        },
        {
            "ablation_name": "no_queue_trigger",
            "ablation_cfg": {"multi_signal_enabled": True, "queue_trigger_enabled": False, "gpu_budget_enabled": True},
            "description": "关闭队列强触发扩容",
        },
        {
            "ablation_name": "no_gpu_budget",
            "ablation_cfg": {"multi_signal_enabled": True, "queue_trigger_enabled": True, "gpu_budget_enabled": False},
            "description": "关闭全局 GPU 预算约束，各模型独立扩缩容",
        },
    ]
    for av in ablation_variants:
        runs.append({
            "strategy": "lstm",
            "load_pattern": "burst",
            "experiment_type": "ablation",
            "ablation_name": av["ablation_name"],
            "ablation_cfg": av["ablation_cfg"],
            "description": av["description"],
        })

    return runs


def generate_config(run_id: str, strategy: str, ablation_cfg: Dict[str, Any]) -> dict:
    """Read base config, override strategy/ablation/run_id, return dict."""
    with open(CONFIG_TEMPLATE, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    config["app"]["run_id"] = run_id
    config["strategy"] = strategy
    config["ablation"] = {
        "multi_signal_enabled": ablation_cfg.get("multi_signal_enabled", True),
        "queue_trigger_enabled": ablation_cfg.get("queue_trigger_enabled", True),
        "gpu_budget_enabled": ablation_cfg.get("gpu_budget_enabled", True),
    }

    return config


def write_temp_config(config: dict) -> Path:
    """Write config dict to a temp yaml file, return path."""
    tmp_path = BASE_DIR / "config" / "_experiment_tmp.yaml"
    with open(tmp_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    return tmp_path


def clean_storage() -> None:
    """Remove old state files under storage/runs/ for a clean start."""
    import glob
    for pattern in ["storage/runs/*/models/*/state.json",
                    "storage/runs/*/models/*/metrics.csv",
                    "storage/runs/*/models/*/actions.log"]:
        # Only clean state; keep previous run data
        pass


def wait_for_app_ready(proc: subprocess.Popen, timeout: int = 30) -> bool:
    """Wait until app prints 'started' or timeout."""
    start = time.time()
    while time.time() - start < timeout:
        line = proc.stdout.readline()
        if not line:
            if proc.poll() is not None:
                return False
            time.sleep(0.5)
            continue
        print(f"  [app] {line.rstrip()}")
        if b"started" in line.lower():
            return True
    return False


def kill_app(proc: subprocess.Popen) -> None:
    """Gracefully kill the app process."""
    if proc.poll() is not None:
        return
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def run_single_experiment(
    run_spec: Dict[str, Any],
    idx: int,
    total: int,
    dry_run: bool = False,
) -> str | None:
    """Run one experiment. Returns run_id or None if skipped."""
    strategy = run_spec["strategy"]
    load_pattern = run_spec["load_pattern"]
    exp_type = run_spec["experiment_type"]
    ablation_name = run_spec["ablation_name"]
    ablation_cfg = run_spec["ablation_cfg"]

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    run_id = f"{ts}_{strategy}_{load_pattern}"
    if ablation_name != "none":
        run_id += f"_{ablation_name}"

    label = f"{strategy}/{load_pattern}"
    if ablation_name != "none":
        label += f"/{ablation_name}"

    print(f"\n{'='*60}")
    print(f"[{idx}/{total}] {label}")
    print(f"  run_id={run_id}")
    print(f"  type={exp_type}  strategy={strategy}  pattern={load_pattern}")
    if ablation_cfg:
        print(f"  ablation={ablation_cfg}")
    print(f"{'='*60}")

    if dry_run:
        return run_id

    # 1) Generate config
    config = generate_config(run_id, strategy, ablation_cfg)
    tmp_config = write_temp_config(config)

    # 2) Clear state for clean experiment
    for model in MODELS:
        run_dir = BASE_DIR / "storage" / "runs" / run_id / "models" / model
        # config_loader creates dirs; old state from same run_id won't exist yet

    # 3) Start app
    print(f"  Starting app_v5.py ...")
    app_proc = subprocess.Popen(
        [sys.executable, str(BASE_DIR / "app_v5.py"), "--config", str(tmp_config)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=False,
        cwd=str(BASE_DIR),
    )

    # Wait for app to be ready
    if not wait_for_app_ready(app_proc, timeout=45):
        print(f"  [ERROR] App failed to start")
        kill_app(app_proc)
        tmp_config.unlink(missing_ok=True)
        return None

    # Give it a moment to start collecting
    time.sleep(10)

    # 4) Run load generator
    print(f"  Running load: {load_pattern} ...")
    send_result = subprocess.run(
        [sys.executable, str(SEND_SCRIPT), "--preset", load_pattern],
        cwd=str(SEND_SCRIPT.parent),
        capture_output=False,
    )
    print(f"  Load generator exited with code {send_result.returncode}")

    # 5) Wait a bit for final metrics to flush
    time.sleep(15)

    # 6) Kill app
    print(f"  Stopping app ...")
    kill_app(app_proc)

    # 7) Cleanup temp config
    tmp_config.unlink(missing_ok=True)

    print(f"  [OK] Experiment {run_id} complete")
    return run_id


def save_manifest(runs_meta: List[Dict[str, Any]]) -> None:
    """Save experiment manifest CSV."""
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(MANIFEST_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "index", "run_id", "strategy", "load_pattern",
            "experiment_type", "ablation_name", "status",
        ])
        writer.writeheader()
        for r in runs_meta:
            writer.writerow(r)
    print(f"\nManifest saved to {MANIFEST_PATH}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Experiment Runner")
    parser.add_argument("--dry-run", action="store_true", help="Preview without executing")
    parser.add_argument("--only", type=str, choices=["comparison", "ablation"],
                        help="Run only comparison or ablation experiments")
    parser.add_argument("--resume-from", type=int, default=0,
                        help="Resume from experiment index (1-based)")
    parser.add_argument("--start-idx", type=int, default=0,
                        help="Start from this index (0-based, overrides --resume-from)")
    args = parser.parse_args()

    matrix = build_experiment_matrix()

    if args.only == "comparison":
        matrix = [r for r in matrix if r["experiment_type"] == "comparison"]
    elif args.only == "ablation":
        matrix = [r for r in matrix if r["experiment_type"] == "ablation"]

    # Handle indexing
    if args.resume_from > 0:
        start_idx = args.resume_from - 1
    else:
        start_idx = args.start_idx

    total = len(matrix)
    print(f"Experiment Matrix: {total} runs")
    print(f"  Comparison: {sum(1 for r in matrix if r['experiment_type'] == 'comparison')}")
    print(f"  Ablation:   {sum(1 for r in matrix if r['experiment_type'] == 'ablation')}")
    print(f"  Start index: {start_idx} (0-based)")
    if args.dry_run:
        print("  DRY RUN — no experiments will be executed")

    # Print full matrix
    for i, spec in enumerate(matrix):
        marker = ">>>" if i >= start_idx else "   "
        label = f"{spec['strategy']}/{spec['load_pattern']}"
        if spec["ablation_name"] != "none":
            label += f"/{spec['ablation_name']}"
        desc = spec.get("description", "")
        print(f"  {marker} [{i+1}/{total}] {label}  {desc}")

    if args.dry_run:
        print("\nDry run complete. Remove --dry-run to execute.")
        return

    # Confirm
    if start_idx > 0:
        print(f"\nWill run {total - start_idx} experiments (skipping first {start_idx}).")
    resp = input(f"\nProceed with {total - start_idx} experiments? [y/N] ")
    if resp.lower() not in ("y", "yes"):
        print("Aborted.")
        return

    # Run
    runs_meta = []
    for i in range(start_idx, total):
        spec = matrix[i]
        run_id = run_single_experiment(spec, i + 1, total, dry_run=False)
        runs_meta.append({
            "index": i + 1,
            "run_id": run_id or "FAILED",
            "strategy": spec["strategy"],
            "load_pattern": spec["load_pattern"],
            "experiment_type": spec["experiment_type"],
            "ablation_name": spec["ablation_name"],
            "status": "done" if run_id else "failed",
        })
        save_manifest(runs_meta)

        # Brief pause between experiments
        if i < total - 1:
            print(f"\n  Cooling down 10s before next experiment ...")
            time.sleep(10)

    # Final manifest
    save_manifest(runs_meta)
    ok = sum(1 for r in runs_meta if r["status"] == "done")
    print(f"\n{'='*60}")
    print(f"All experiments complete. {ok}/{len(runs_meta)} succeeded.")
    print(f"Manifest: {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
