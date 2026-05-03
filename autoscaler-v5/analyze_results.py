from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import List, Dict, Any

import pandas as pd
import matplotlib.pyplot as plt

from utils.config_loader import load_config


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", type=str, default=None, help="run_id to analyze")
    return parser.parse_args()


def load_metrics(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    if df.empty:
        raise RuntimeError(f"{csv_path} is empty")

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def derive_metrics(df: pd.DataFrame, interval_seconds: int = 5) -> pd.DataFrame:
    out = df.copy()

    for col in [
        "request_success_total",
        "request_duration_us_total",
        "queue_duration_us_total",
        "gpu_util",
        "gpu_memory_used_mb",
        "cpu_util",
        "pending_request_count",
        "replicas",
    ]:
        out[col] = pd.to_numeric(out[col], errors="coerce").fillna(0.0)

    out["delta_success"] = out["request_success_total"].diff().fillna(0.0).clip(lower=0.0)
    out["delta_req_us"] = out["request_duration_us_total"].diff().fillna(0.0).clip(lower=0.0)
    out["delta_queue_us"] = out["queue_duration_us_total"].diff().fillna(0.0).clip(lower=0.0)

    out["qps"] = out["delta_success"] / interval_seconds

    out["avg_latency_ms"] = 0.0
    mask = out["delta_success"] > 0
    out.loc[mask, "avg_latency_ms"] = (out.loc[mask, "delta_req_us"] / out.loc[mask, "delta_success"]) / 1000.0

    out["avg_queue_ms"] = 0.0
    out.loc[mask, "avg_queue_ms"] = (out.loc[mask, "delta_queue_us"] / out.loc[mask, "delta_success"]) / 1000.0

    return out


def load_actions_jsonl(path: str) -> pd.DataFrame:
    p = Path(path)
    if not p.exists():
        return pd.DataFrame(columns=["timestamp", "predicted_qps", "current_replicas", "target_replicas", "action", "reason"])

    rows: List[Dict[str, Any]] = []
    with p.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue

            decision = obj.get("decision", {})
            rows.append({
                "timestamp": obj.get("timestamp"),
                "predicted_qps": decision.get("predicted_qps"),
                "current_replicas": decision.get("current_replicas"),
                "target_replicas": decision.get("target_replicas"),
                "action": decision.get("action"),
                "reason": decision.get("reason"),
            })

    if not rows:
        return pd.DataFrame(columns=["timestamp", "predicted_qps", "current_replicas", "target_replicas", "action", "reason"])

    df = pd.DataFrame(rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["predicted_qps"] = pd.to_numeric(df["predicted_qps"], errors="coerce").fillna(0.0)
    df["current_replicas"] = pd.to_numeric(df["current_replicas"], errors="coerce").fillna(0.0)
    df["target_replicas"] = pd.to_numeric(df["target_replicas"], errors="coerce").fillna(0.0)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def merge_predicted_qps(metrics_df: pd.DataFrame, actions_df: pd.DataFrame) -> pd.DataFrame:
    if actions_df.empty:
        metrics_df["predicted_qps"] = 0.0
        metrics_df["action"] = "none"
        metrics_df["reason"] = ""
        return metrics_df

    merged = pd.merge_asof(
        metrics_df.sort_values("timestamp"),
        actions_df[["timestamp", "predicted_qps", "action", "reason"]].sort_values("timestamp"),
        on="timestamp",
        direction="nearest",
        tolerance=pd.Timedelta(seconds=10),
    )

    merged["predicted_qps"] = merged["predicted_qps"].fillna(0.0)
    merged["action"] = merged["action"].fillna("none")
    merged["reason"] = merged["reason"].fillna("")
    return merged


def plot_qps_and_predicted(df: pd.DataFrame, out_dir: Path) -> None:
    plt.figure(figsize=(12, 5))
    plt.plot(df["timestamp"], df["qps"], label="actual_qps")
    plt.plot(df["timestamp"], df["predicted_qps"], label="predicted_qps")
    plt.xlabel("time")
    plt.ylabel("qps")
    plt.title("Actual QPS vs Predicted QPS")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "qps_and_predicted.png", dpi=150)
    plt.close()


def plot_replicas(df: pd.DataFrame, out_dir: Path) -> None:
    plt.figure(figsize=(12, 4))
    plt.step(df["timestamp"], df["replicas"], where="post", label="replicas")
    plt.xlabel("time")
    plt.ylabel("replicas")
    plt.title("Replicas Over Time")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "replicas.png", dpi=150)
    plt.close()


def plot_latency_and_queue(df: pd.DataFrame, out_dir: Path) -> None:
    plt.figure(figsize=(12, 5))
    plt.plot(df["timestamp"], df["avg_latency_ms"], label="avg_latency_ms")
    plt.plot(df["timestamp"], df["avg_queue_ms"], label="avg_queue_ms")
    plt.xlabel("time")
    plt.ylabel("milliseconds")
    plt.title("Latency and Queue Time")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "latency_and_queue.png", dpi=150)
    plt.close()


def plot_gpu_cpu(df: pd.DataFrame, out_dir: Path) -> None:
    plt.figure(figsize=(12, 5))
    plt.plot(df["timestamp"], df["gpu_util"], label="gpu_util")
    plt.plot(df["timestamp"], df["cpu_util"], label="cpu_util")
    plt.xlabel("time")
    plt.ylabel("utilization")
    plt.title("GPU / CPU Utilization")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "gpu_cpu.png", dpi=150)
    plt.close()


def print_summary(df: pd.DataFrame) -> None:
    scale_out_count = int((df["action"] == "scale_out").sum())
    scale_in_count = int((df["action"] == "scale_in").sum())

    print("===== Summary =====")
    print(f"rows: {len(df)}")
    print(f"time range: {df['timestamp'].min()} -> {df['timestamp'].max()}")
    print(f"qps mean/max: {df['qps'].mean():.3f} / {df['qps'].max():.3f}")
    print(f"predicted_qps mean/max: {df['predicted_qps'].mean():.3f} / {df['predicted_qps'].max():.3f}")
    print(f"avg_latency_ms mean/max: {df['avg_latency_ms'].mean():.3f} / {df['avg_latency_ms'].max():.3f}")
    print(f"avg_queue_ms mean/max: {df['avg_queue_ms'].mean():.3f} / {df['avg_queue_ms'].max():.3f}")
    print(f"replicas min/max: {df['replicas'].min():.0f} / {df['replicas'].max():.0f}")
    print(f"scale_out count: {scale_out_count}")
    print(f"scale_in count: {scale_in_count}")


def main() -> None:
    args = parse_args()
    config = load_config()

    run_id = args.run_id if args.run_id else config["app"]["run_id"]
    run_dir = Path(config["storage"]["runs_base_dir"]) / run_id
    metrics_csv = run_dir / "metrics.csv"
    actions_log = run_dir / "actions.log"

    if not metrics_csv.exists():
        raise FileNotFoundError(f"metrics file not found: {metrics_csv}")

    out_dir = run_dir / "analysis_output"
    out_dir.mkdir(parents=True, exist_ok=True)

    metrics_df = load_metrics(str(metrics_csv))
    derived_df = derive_metrics(metrics_df, interval_seconds=int(config["app"]["loop_interval_seconds"]))

    actions_df = load_actions_jsonl(str(actions_log))
    final_df = merge_predicted_qps(derived_df, actions_df)

    final_df.to_csv(out_dir / "derived_metrics.csv", index=False)

    plot_qps_and_predicted(final_df, out_dir)
    plot_replicas(final_df, out_dir)
    plot_latency_and_queue(final_df, out_dir)
    plot_gpu_cpu(final_df, out_dir)

    print(f"run_id: {run_id}")
    print_summary(final_df)
    print(f"saved to: {out_dir.resolve()}")


if __name__ == "__main__":
    main()