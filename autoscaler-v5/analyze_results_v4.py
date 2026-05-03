from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import List, Dict, Any

import pandas as pd
import matplotlib.pyplot as plt


MODEL_NAMES = ["resnet50", "yolov5s", "unet"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", type=str, required=True, help="run_id to analyze")
    parser.add_argument(
        "--runs-base-dir",
        type=str,
        default="storage/runs",
        help="base directory for all runs",
    )
    return parser.parse_args()


def load_metrics(csv_path: Path) -> pd.DataFrame:
    if not csv_path.exists():
        raise FileNotFoundError(f"metrics file not found: {csv_path}")

    df = pd.read_csv(csv_path)
    if df.empty:
        raise RuntimeError(f"{csv_path} is empty")

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def derive_metrics(df: pd.DataFrame, interval_seconds: int = 5) -> pd.DataFrame:
    out = df.copy()

    numeric_cols = [
        "request_success_total",
        "request_duration_us_total",
        "queue_duration_us_total",
        "gpu_util",
        "gpu_memory_used_mb",
        "cpu_util",
        "pending_request_count",
        "replicas",
    ]
    for col in numeric_cols:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce").fillna(0.0)
        else:
            out[col] = 0.0

    out["delta_success"] = out["request_success_total"].diff().fillna(0.0).clip(lower=0.0)
    out["delta_req_us"] = out["request_duration_us_total"].diff().fillna(0.0).clip(lower=0.0)
    out["delta_queue_us"] = out["queue_duration_us_total"].diff().fillna(0.0).clip(lower=0.0)

    out["qps"] = out["delta_success"] / float(interval_seconds)

    out["avg_latency_ms"] = 0.0
    out["avg_queue_ms"] = 0.0

    mask = out["delta_success"] > 0
    out.loc[mask, "avg_latency_ms"] = (
        out.loc[mask, "delta_req_us"] / out.loc[mask, "delta_success"]
    ) / 1000.0
    out.loc[mask, "avg_queue_ms"] = (
        out.loc[mask, "delta_queue_us"] / out.loc[mask, "delta_success"]
    ) / 1000.0

    out["qps_per_replica"] = 0.0
    replica_mask = out["replicas"] > 0
    out.loc[replica_mask, "qps_per_replica"] = (
        out.loc[replica_mask, "qps"] / out.loc[replica_mask, "replicas"]
    )

    return out


def load_actions_jsonl(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(
            columns=[
                "timestamp",
                "predicted_qps",
                "current_replicas",
                "local_target",
                "allocated_target",
                "target_replicas",
                "action",
                "reason",
                "pressure_score",
            ]
        )

    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue

            decision = obj.get("decision", {})
            rows.append(
                {
                    "timestamp": obj.get("timestamp"),
                    "predicted_qps": decision.get("predicted_qps"),
                    "current_replicas": decision.get("current_replicas"),
                    "local_target": decision.get("local_target"),
                    "allocated_target": decision.get("allocated_target"),
                    "target_replicas": decision.get("target_replicas"),
                    "action": decision.get("action"),
                    "reason": decision.get("reason"),
                    "pressure_score": decision.get("pressure_score"),
                }
            )

    if not rows:
        return pd.DataFrame(
            columns=[
                "timestamp",
                "predicted_qps",
                "current_replicas",
                "local_target",
                "allocated_target",
                "target_replicas",
                "action",
                "reason",
                "pressure_score",
            ]
        )

    df = pd.DataFrame(rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    for col in [
        "predicted_qps",
        "current_replicas",
        "local_target",
        "allocated_target",
        "target_replicas",
        "pressure_score",
    ]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    df["action"] = df["action"].fillna("none")
    df["reason"] = df["reason"].fillna("")
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def merge_actions(metrics_df: pd.DataFrame, actions_df: pd.DataFrame) -> pd.DataFrame:
    if actions_df.empty:
        out = metrics_df.copy()
        out["predicted_qps"] = 0.0
        out["action"] = "none"
        out["reason"] = ""
        out["local_target"] = out["replicas"]
        out["allocated_target"] = out["replicas"]
        out["target_replicas"] = out["replicas"]
        out["pressure_score"] = 0.0
        return out

    merged = pd.merge_asof(
        metrics_df.sort_values("timestamp"),
        actions_df[
            [
                "timestamp",
                "predicted_qps",
                "action",
                "reason",
                "local_target",
                "allocated_target",
                "target_replicas",
                "pressure_score",
            ]
        ].sort_values("timestamp"),
        on="timestamp",
        direction="nearest",
        tolerance=pd.Timedelta(seconds=10),
    )

    merged["predicted_qps"] = merged["predicted_qps"].fillna(0.0)
    merged["action"] = merged["action"].fillna("none")
    merged["reason"] = merged["reason"].fillna("")
    merged["local_target"] = merged["local_target"].fillna(merged["replicas"])
    merged["allocated_target"] = merged["allocated_target"].fillna(merged["replicas"])
    merged["target_replicas"] = merged["target_replicas"].fillna(merged["replicas"])
    merged["pressure_score"] = merged["pressure_score"].fillna(0.0)
    return merged


def load_global_summary(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(
            columns=[
                "timestamp",
                "run_id",
                "total_replicas",
                "total_target_replicas",
                "total_predicted_qps",
                "avg_gpu_util",
                "avg_cpu_util",
                "budget",
            ]
        )

    df = pd.read_csv(path)
    if df.empty:
        return df

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    for col in [
        "total_replicas",
        "total_target_replicas",
        "total_predicted_qps",
        "avg_gpu_util",
        "avg_cpu_util",
        "budget",
    ]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def plot_qps_vs_predicted(df: pd.DataFrame, out_path: Path, model_name: str) -> None:
    plt.figure(figsize=(12, 5))
    plt.plot(df["timestamp"], df["qps"], label="actual_qps")
    plt.plot(df["timestamp"], df["predicted_qps"], label="predicted_qps")
    plt.xlabel("time")
    plt.ylabel("qps")
    plt.title(f"{model_name} - Actual QPS vs Predicted QPS")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_replicas(df: pd.DataFrame, out_path: Path, model_name: str) -> None:
    plt.figure(figsize=(12, 4))
    plt.step(df["timestamp"], df["replicas"], where="post", label="actual_replicas")
    plt.step(df["timestamp"], df["target_replicas"], where="post", label="target_replicas")
    plt.step(df["timestamp"], df["allocated_target"], where="post", label="allocated_target")
    plt.xlabel("time")
    plt.ylabel("replicas")
    plt.title(f"{model_name} - Replicas")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_latency_queue(df: pd.DataFrame, out_path: Path, model_name: str) -> None:
    plt.figure(figsize=(12, 5))
    plt.plot(df["timestamp"], df["avg_latency_ms"], label="avg_latency_ms")
    plt.plot(df["timestamp"], df["avg_queue_ms"], label="avg_queue_ms")
    plt.xlabel("time")
    plt.ylabel("milliseconds")
    plt.title(f"{model_name} - Latency and Queue")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_gpu_cpu(df: pd.DataFrame, out_path: Path, model_name: str) -> None:
    plt.figure(figsize=(12, 5))
    plt.plot(df["timestamp"], df["gpu_util"], label="gpu_util")
    plt.plot(df["timestamp"], df["cpu_util"], label="cpu_util")
    plt.xlabel("time")
    plt.ylabel("utilization")
    plt.title(f"{model_name} - GPU / CPU Utilization")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_global_total_replicas(df: pd.DataFrame, out_path: Path) -> None:
    if df.empty:
        return
    plt.figure(figsize=(12, 5))
    plt.step(df["timestamp"], df["total_replicas"], where="post", label="total_replicas")
    plt.step(df["timestamp"], df["total_target_replicas"], where="post", label="total_target_replicas")
    plt.plot(df["timestamp"], df["budget"], label="budget")
    plt.xlabel("time")
    plt.ylabel("replicas")
    plt.title("Global - Total Replicas vs Budget")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_global_total_predicted_qps(df: pd.DataFrame, out_path: Path) -> None:
    if df.empty:
        return
    plt.figure(figsize=(12, 5))
    plt.plot(df["timestamp"], df["total_predicted_qps"], label="total_predicted_qps")
    plt.xlabel("time")
    plt.ylabel("qps")
    plt.title("Global - Total Predicted QPS")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_global_avg_gpu_cpu(df: pd.DataFrame, out_path: Path) -> None:
    if df.empty:
        return
    plt.figure(figsize=(12, 5))
    plt.plot(df["timestamp"], df["avg_gpu_util"], label="avg_gpu_util")
    plt.plot(df["timestamp"], df["avg_cpu_util"], label="avg_cpu_util")
    plt.xlabel("time")
    plt.ylabel("utilization")
    plt.title("Global - Average GPU / CPU Utilization")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def build_decision_summary(model_outputs: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []

    for model_name, df in model_outputs.items():
        if df.empty:
            continue

        rows.append(
            {
                "model_name": model_name,
                "rows": len(df),
                "time_start": df["timestamp"].min(),
                "time_end": df["timestamp"].max(),
                "qps_mean": df["qps"].mean(),
                "qps_max": df["qps"].max(),
                "predicted_qps_mean": df["predicted_qps"].mean(),
                "predicted_qps_max": df["predicted_qps"].max(),
                "avg_latency_ms_mean": df["avg_latency_ms"].mean(),
                "avg_latency_ms_max": df["avg_latency_ms"].max(),
                "avg_queue_ms_mean": df["avg_queue_ms"].mean(),
                "avg_queue_ms_max": df["avg_queue_ms"].max(),
                "gpu_util_mean": df["gpu_util"].mean(),
                "gpu_util_max": df["gpu_util"].max(),
                "cpu_util_mean": df["cpu_util"].mean(),
                "cpu_util_max": df["cpu_util"].max(),
                "replicas_min": df["replicas"].min(),
                "replicas_max": df["replicas"].max(),
                "scale_out_count": int((df["action"] == "scale_out").sum()),
                "scale_in_count": int((df["action"] == "scale_in").sum()),
                "stable_count": int((df["action"] == "none").sum()),
            }
        )

    return pd.DataFrame(rows)


def print_model_summary(model_name: str, df: pd.DataFrame) -> None:
    print(f"===== {model_name} =====")
    print(f"rows: {len(df)}")
    print(f"time range: {df['timestamp'].min()} -> {df['timestamp'].max()}")
    print(f"qps mean/max: {df['qps'].mean():.3f} / {df['qps'].max():.3f}")
    print(
        f"predicted_qps mean/max: "
        f"{df['predicted_qps'].mean():.3f} / {df['predicted_qps'].max():.3f}"
    )
    print(
        f"avg_latency_ms mean/max: "
        f"{df['avg_latency_ms'].mean():.3f} / {df['avg_latency_ms'].max():.3f}"
    )
    print(
        f"avg_queue_ms mean/max: "
        f"{df['avg_queue_ms'].mean():.3f} / {df['avg_queue_ms'].max():.3f}"
    )
    print(f"replicas min/max: {df['replicas'].min():.0f} / {df['replicas'].max():.0f}")
    print(f"scale_out count: {(df['action'] == 'scale_out').sum()}")
    print(f"scale_in count: {(df['action'] == 'scale_in').sum()}")


def main() -> None:
    args = parse_args()

    run_dir = Path(args.runs_base_dir) / args.run_id
    if not run_dir.exists():
        raise FileNotFoundError(f"run directory not found: {run_dir}")

    out_dir = run_dir / "analysis_output_v4"
    out_dir.mkdir(parents=True, exist_ok=True)

    model_outputs: Dict[str, pd.DataFrame] = {}

    # ===== per-model =====
    for model_name in MODEL_NAMES:
        model_dir = run_dir / "models" / model_name
        metrics_csv = model_dir / "metrics.csv"
        actions_log = model_dir / "actions.log"

        if not metrics_csv.exists():
            print(f"[WARN] skip {model_name}: metrics file not found")
            continue

        model_out_dir = out_dir / model_name
        model_out_dir.mkdir(parents=True, exist_ok=True)

        metrics_df = load_metrics(metrics_csv)
        derived_df = derive_metrics(metrics_df, interval_seconds=5)
        actions_df = load_actions_jsonl(actions_log)
        final_df = merge_actions(derived_df, actions_df)

        final_df.to_csv(model_out_dir / "derived_metrics.csv", index=False)

        plot_qps_vs_predicted(final_df, model_out_dir / "qps_vs_predicted.png", model_name)
        plot_replicas(final_df, model_out_dir / "replicas.png", model_name)
        plot_latency_queue(final_df, model_out_dir / "latency_queue.png", model_name)
        plot_gpu_cpu(final_df, model_out_dir / "gpu_cpu.png", model_name)

        model_outputs[model_name] = final_df
        print_model_summary(model_name, final_df)

    # ===== global =====
    global_summary_csv = run_dir / "global_summary.csv"
    global_df = load_global_summary(global_summary_csv)

    if not global_df.empty:
        plot_global_total_replicas(global_df, out_dir / "global_total_replicas.png")
        plot_global_total_predicted_qps(global_df, out_dir / "global_total_predicted_qps.png")
        plot_global_avg_gpu_cpu(global_df, out_dir / "global_avg_gpu_cpu.png")

    # ===== summary table =====
    summary_df = build_decision_summary(model_outputs)
    if not summary_df.empty:
        summary_df.to_csv(out_dir / "decision_summary.csv", index=False)

    print(f"\nrun_id: {args.run_id}")
    print(f"saved to: {out_dir.resolve()}")


if __name__ == "__main__":
    main()