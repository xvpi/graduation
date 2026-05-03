"""
跨策略对比分析 — 生成论文实验章节所需的全部对比图表

用法：
  # 从 manifest CSV 批量分析
  python analyze_comparison.py --manifest storage/experiment_manifest.csv

  # 手动指定 run_id 列表
  python analyze_comparison.py --run-ids 20260412_xxx_static_staircase 20260412_xxx_threshold_staircase ...

  # 分组对比
  python analyze_comparison.py --run-ids <ids> --group-by strategy

输出：storage/comparison_output/
  - strategy_comparison/     (按策略对比)
  - load_comparison/         (按负载模式对比)
  - ablation/                (消融实验对比)
  - summary_metrics.csv      (全部指标汇总表)
"""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
from typing import Dict, List, Any

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


MODEL_NAMES = ["vit", "eb7", "fasterrcnn"]
STRATEGY_LABELS = {
    "static": "Static (No Scaling)",
    "threshold": "Threshold (Reactive)",
    "moving_average": "Moving Average",
    "lstm": "LSTM (Proposed)",
}
LOAD_LABELS = {
    "staircase": "Staircase Load",
    "sine": "Sine Wave Load",
    "burst": "Random Burst Load",
}
COLORS = {
    "static": "#d62728",        # red
    "threshold": "#ff7f0e",     # orange
    "moving_average": "#2ca02c", # green
    "lstm": "#1f77b4",          # blue (proposed)
}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", type=str, default="",
                   help="Path to experiment_manifest.csv")
    p.add_argument("--run-ids", type=str, nargs="*", default=[],
                   help="List of run_id values")
    p.add_argument("--label", type=str, nargs="*", default=[],
                   help="Custom labels for run-ids (same order)")
    p.add_argument("--runs-base-dir", type=str, default="storage/runs")
    p.add_argument("--output-dir", type=str, default="storage/comparison_output")
    p.add_argument("--group-by", type=str, default="strategy",
                   choices=["strategy", "load_pattern", "ablation"])
    return p.parse_args()


# ---------------------------------------------------------------------------
#  data loading (reuse from analyze_results_v5)
# ---------------------------------------------------------------------------
def load_metrics(csv_path: Path) -> pd.DataFrame:
    if not csv_path.exists():
        return pd.DataFrame()
    df = pd.read_csv(csv_path)
    if df.empty:
        return df
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def derive_metrics(df: pd.DataFrame, interval_seconds: int = 5) -> pd.DataFrame:
    if df.empty:
        return df
    out = df.copy()
    numeric_cols = [
        "request_success_total", "request_duration_us_total",
        "queue_duration_us_total", "gpu_util", "gpu_memory_used_mb",
        "cpu_util", "pending_request_count", "replicas",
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
    out.loc[mask, "avg_latency_ms"] = (out.loc[mask, "delta_req_us"] / out.loc[mask, "delta_success"]) / 1000.0
    out.loc[mask, "avg_queue_ms"] = (out.loc[mask, "delta_queue_us"] / out.loc[mask, "delta_success"]) / 1000.0

    out["qps_per_replica"] = 0.0
    replica_mask = out["replicas"] > 0
    out.loc[replica_mask, "qps_per_replica"] = out.loc[replica_mask, "qps"] / out.loc[replica_mask, "replicas"]
    return out


def load_actions_jsonl(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(columns=["timestamp", "predicted_qps", "action", "reason",
                                      "current_replicas", "target_replicas"])
    rows = []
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
            rows.append({
                "timestamp": obj.get("timestamp"),
                "predicted_qps": decision.get("predicted_qps"),
                "current_replicas": decision.get("current_replicas"),
                "target_replicas": decision.get("target_replicas"),
                "action": decision.get("action"),
                "reason": decision.get("reason"),
            })
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    for col in ["predicted_qps", "current_replicas", "target_replicas"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
    df["action"] = df["action"].fillna("none")
    return df.sort_values("timestamp").reset_index(drop=True)


def load_run_data(run_id: str, runs_base_dir: str, model_name: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (merged_metrics_df, actions_df) for a model in a run."""
    model_dir = Path(runs_base_dir) / run_id / "models" / model_name
    metrics_csv = model_dir / "metrics.csv"
    actions_log = model_dir / "actions.log"

    metrics_df = load_metrics(metrics_csv)
    if metrics_df.empty:
        return pd.DataFrame(), pd.DataFrame()

    derived = derive_metrics(metrics_df)
    actions_df = load_actions_jsonl(actions_log)
    return derived, actions_df


# ---------------------------------------------------------------------------
#  metric computation
# ---------------------------------------------------------------------------
def compute_run_metrics(derived: pd.DataFrame, actions_df: pd.DataFrame) -> Dict[str, float]:
    """Compute summary metrics for a single run."""
    if derived.empty:
        return {}

    m = {}
    m["qps_mean"] = float(derived["qps"].mean())
    m["qps_max"] = float(derived["qps"].max())
    m["latency_mean_ms"] = float(derived["avg_latency_ms"].mean())
    m["latency_p99_ms"] = float(derived["avg_latency_ms"].quantile(0.99))
    m["queue_mean_ms"] = float(derived["avg_queue_ms"].mean())
    m["queue_max_ms"] = float(derived["avg_queue_ms"].max())
    m["gpu_util_mean"] = float(derived["gpu_util"].mean())
    m["cpu_util_mean"] = float(derived["cpu_util"].mean())
    m["replicas_mean"] = float(derived["replicas"].mean())
    m["replicas_max"] = float(derived["replicas"].max())
    m["pending_mean"] = float(derived["pending_request_count"].mean())

    if not actions_df.empty:
        m["scale_out_count"] = int((actions_df["action"] == "scale_out").sum())
        m["scale_in_count"] = int((actions_df["action"] == "scale_in").sum())

    # QPS prediction MAE/RMSE (only for prediction-based strategies)
    if not actions_df.empty and "predicted_qps" in actions_df.columns:
        merged = pd.merge_asof(
            derived[["timestamp", "qps"]].sort_values("timestamp"),
            actions_df[["timestamp", "predicted_qps"]].sort_values("timestamp"),
            on="timestamp", direction="nearest", tolerance=pd.Timedelta(seconds=10),
        )
        merged = merged.dropna(subset=["predicted_qps"])
        if len(merged) > 0:
            errors = merged["qps"].values - merged["predicted_qps"].values
            m["pred_mae"] = float(np.mean(np.abs(errors)))
            m["pred_rmse"] = float(np.sqrt(np.mean(errors ** 2)))

    return m


# ---------------------------------------------------------------------------
#  plots
# ---------------------------------------------------------------------------
def plot_qps_comparison(
    data_map: Dict[str, Dict[str, pd.DataFrame]],
    out_path: Path,
    title: str,
) -> None:
    """Plot actual QPS across strategies for one model."""
    fig, ax = plt.subplots(figsize=(14, 5))
    for label, df in data_map.items():
        if df.empty:
            continue
        color = COLORS.get(label, "#333333")
        ax.plot(df["timestamp"], df["qps"], label=STRATEGY_LABELS.get(label, label),
                color=color, alpha=0.8, linewidth=1.2)
    ax.set_xlabel("Time")
    ax.set_ylabel("QPS")
    ax.set_title(title)
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_replicas_comparison(
    data_map: Dict[str, Dict[str, pd.DataFrame]],
    out_path: Path,
    title: str,
) -> None:
    """Plot replica count across strategies."""
    fig, ax = plt.subplots(figsize=(14, 4))
    for label, df in data_map.items():
        if df.empty:
            continue
        color = COLORS.get(label, "#333333")
        ax.step(df["timestamp"], df["replicas"], where="post",
                label=STRATEGY_LABELS.get(label, label), color=color, linewidth=1.5)
    ax.set_xlabel("Time")
    ax.set_ylabel("Replicas")
    ax.set_title(title)
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_latency_boxplot(
    data_map: Dict[str, Dict[str, pd.DataFrame]],
    out_path: Path,
    title: str,
) -> None:
    """Box plot of latency distributions across strategies."""
    fig, ax = plt.subplots(figsize=(10, 5))
    labels = []
    data = []
    for label, df in data_map.items():
        if df.empty:
            continue
        labels.append(STRATEGY_LABELS.get(label, label))
        lat = df["avg_latency_ms"].dropna().values
        # Filter outliers for better visualization
        data.append(lat[lat < np.percentile(lat, 99)] if len(lat) > 0 else lat)

    if not data:
        plt.close(fig)
        return

    bp = ax.boxplot(data, labels=labels, patch_artist=True, showfliers=False)
    for patch, label in zip(bp["boxes"], data_map.keys()):
        patch.set_facecolor(COLORS.get(label, "#333333"))
        patch.set_alpha(0.6)
    ax.set_ylabel("Latency (ms)")
    ax.set_title(title)
    ax.grid(True, alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_gpu_comparison(
    data_map: Dict[str, Dict[str, pd.DataFrame]],
    out_path: Path,
    title: str,
) -> None:
    """Plot GPU utilization across strategies."""
    fig, ax = plt.subplots(figsize=(14, 5))
    for label, df in data_map.items():
        if df.empty:
            continue
        color = COLORS.get(label, "#333333")
        ax.plot(df["timestamp"], df["gpu_util"], label=STRATEGY_LABELS.get(label, label),
                color=color, alpha=0.8, linewidth=1.2)
    ax.set_xlabel("Time")
    ax.set_ylabel("GPU Utilization")
    ax.set_title(title)
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_metrics_bar(
    metrics_table: pd.DataFrame,
    out_path: Path,
    metric: str,
    title: str,
    ylabel: str,
) -> None:
    """Bar chart comparing a single metric across strategies."""
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = metrics_table[["strategy", metric]].dropna()
    if bars.empty:
        plt.close(fig)
        return

    colors = [COLORS.get(s, "#333333") for s in bars["strategy"]]
    labels = [STRATEGY_LABELS.get(s, s) for s in bars["strategy"]]
    ax.bar(range(len(bars)), bars[metric].values, color=colors, alpha=0.8)
    ax.set_xticks(range(len(bars)))
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(True, alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_scaling_ops_bars(
    metrics_table: pd.DataFrame,
    out_path: Path,
    title: str,
) -> None:
    """Grouped bar chart of scale_out / scale_in counts."""
    fig, ax = plt.subplots(figsize=(8, 5))
    strategies = metrics_table["strategy"].values
    x = np.arange(len(strategies))
    width = 0.35

    out_vals = [metrics_table[metrics_table["strategy"] == s]["scale_out_count"].sum()
                for s in strategies]
    in_vals = [metrics_table[metrics_table["strategy"] == s]["scale_in_count"].sum()
               for s in strategies]

    ax.bar(x - width/2, out_vals, width, label="Scale Out", color="#e74c3c", alpha=0.8)
    ax.bar(x + width/2, in_vals, width, label="Scale In", color="#3498db", alpha=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([STRATEGY_LABELS.get(s, s) for s in strategies], rotation=20, ha="right")
    ax.set_ylabel("Count")
    ax.set_title(title)
    ax.legend()
    ax.grid(True, alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------------------
#  main
# ---------------------------------------------------------------------------
def main() -> None:
    args = parse_args()

    # --- Resolve run_ids ---
    run_entries: List[Dict[str, str]] = []

    if args.manifest:
        mpath = Path(args.manifest)
        if mpath.exists():
            with open(mpath, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get("status", "done") == "done":
                        run_entries.append(row)

    if args.run_ids:
        for i, rid in enumerate(args.run_ids):
            label = args.label[i] if i < len(args.label) else f"run_{i}"
            run_entries.append({"run_id": rid, "strategy": label, "load_pattern": "", "ablation_name": "none"})

    if not run_entries:
        print("No runs specified. Use --manifest or --run-ids.")
        return

    print(f"Loading {len(run_entries)} runs ...")

    # --- Collect data ---
    # structure: run_data[run_id][model_name] = (derived_df, actions_df)
    run_data: Dict[str, Dict[str, tuple]] = {}

    for entry in run_entries:
        rid = entry["run_id"]
        run_data[rid] = {}
        for model in MODEL_NAMES:
            derived, actions = load_run_data(rid, args.runs_base_dir, model)
            run_data[rid][model] = (derived, actions)
            if not derived.empty:
                print(f"  {rid}/{model}: {len(derived)} rows")

    # --- Output dirs ---
    out_base = Path(args.output_dir)
    out_base.mkdir(parents=True, exist_ok=True)

    # --- Per-model comparison plots ---
    # Group by load_pattern, compare strategies
    by_pattern: Dict[str, List[str]] = {}
    for entry in run_entries:
        lp = entry.get("load_pattern", "unknown")
        if lp not in by_pattern:
            by_pattern[lp] = []
        by_pattern[lp].append(entry["run_id"])

    for pattern, rids in by_pattern.items():
        pattern_dir = out_base / "by_load_pattern" / pattern
        pattern_dir.mkdir(parents=True, exist_ok=True)

        for model in MODEL_NAMES:
            # Collect data for this model across strategies
            qps_map = {}
            replica_map = {}
            latency_map = {}
            gpu_map = {}

            strategy_order = []
            for entry in run_entries:
                if entry["run_id"] not in rids:
                    continue
                strat = entry.get("strategy", "unknown")
                strategy_order.append(strat)
                derived, _ = run_data[entry["run_id"]].get(model, (pd.DataFrame(), pd.DataFrame()))
                qps_map[strat] = derived
                replica_map[strat] = derived
                latency_map[strat] = derived
                gpu_map[strat] = derived

            if qps_map:
                plot_qps_comparison(qps_map,
                    pattern_dir / f"qps_{model}.png",
                    f"{model} — QPS Comparison ({LOAD_LABELS.get(pattern, pattern)})")
                plot_replicas_comparison(replica_map,
                    pattern_dir / f"replicas_{model}.png",
                    f"{model} — Replica Count ({LOAD_LABELS.get(pattern, pattern)})")
                plot_latency_boxplot(latency_map,
                    pattern_dir / f"latency_{model}.png",
                    f"{model} — Latency Distribution ({LOAD_LABELS.get(pattern, pattern)})")
                plot_gpu_comparison(gpu_map,
                    pattern_dir / f"gpu_{model}.png",
                    f"{model} — GPU Utilization ({LOAD_LABELS.get(pattern, pattern)})")

    # --- Aggregate metrics table ---
    all_metrics = []
    for entry in run_entries:
        rid = entry["run_id"]
        for model in MODEL_NAMES:
            derived, actions = run_data[rid].get(model, (pd.DataFrame(), pd.DataFrame()))
            m = compute_run_metrics(derived, actions)
            if not m:
                continue
            m["run_id"] = rid
            m["model"] = model
            m["strategy"] = entry.get("strategy", "")
            m["load_pattern"] = entry.get("load_pattern", "")
            m["ablation_name"] = entry.get("ablation_name", "none")
            all_metrics.append(m)

    if all_metrics:
        metrics_df = pd.DataFrame(all_metrics)
        metrics_df.to_csv(out_base / "summary_metrics.csv", index=False)
        print(f"\nSummary metrics: {len(metrics_df)} rows → {out_base / 'summary_metrics.csv'}")

        # --- Aggregate bar charts (average across all models and load patterns) ---
        agg_dir = out_base / "aggregate"
        agg_dir.mkdir(parents=True, exist_ok=True)

        # Compute per-strategy averages (excluding ablation runs)
        comparison_df = metrics_df[metrics_df["ablation_name"] == "none"]
        if not comparison_df.empty:
            strat_agg = comparison_df.groupby("strategy").agg(
                latency_mean_ms=("latency_mean_ms", "mean"),
                gpu_util_mean=("gpu_util_mean", "mean"),
                replicas_mean=("replicas_mean", "mean"),
                scale_out_count=("scale_out_count", "sum"),
                scale_in_count=("scale_in_count", "sum"),
            ).reset_index()

            plot_metrics_bar(strat_agg, agg_dir / "avg_latency.png",
                             "latency_mean_ms", "Average Latency by Strategy", "Latency (ms)")
            plot_metrics_bar(strat_agg, agg_dir / "avg_gpu.png",
                             "gpu_util_mean", "Average GPU Utilization by Strategy", "GPU Utilization")
            plot_scaling_ops_bars(strat_agg, agg_dir / "scaling_ops.png",
                                  "Scaling Operations by Strategy")

            if "pred_mae" in comparison_df.columns:
                pred_agg = comparison_df.groupby("strategy").agg(
                    pred_mae=("pred_mae", "mean"),
                    pred_rmse=("pred_rmse", "mean"),
                ).reset_index()
                plot_metrics_bar(pred_agg, agg_dir / "pred_mae.png",
                                 "pred_mae", "QPS Prediction MAE by Strategy", "MAE")
                plot_metrics_bar(pred_agg, agg_dir / "pred_rmse.png",
                                 "pred_rmse", "QPS Prediction RMSE by Strategy", "RMSE")

        # --- Ablation comparison ---
        ablation_df = metrics_df[metrics_df["ablation_name"] != "none"]
        if not ablation_df.empty:
            abl_dir = out_base / "ablation"
            abl_dir.mkdir(parents=True, exist_ok=True)
            # Compare full LSTM vs ablated variants
            full_lstm = metrics_df[(metrics_df["strategy"] == "lstm") & (metrics_df["ablation_name"] == "none")]
            for _, row in ablation_df.iterrows():
                pass  # Individual plots already handled above

            # Create ablation summary
            ablation_summary = ablation_df.groupby("ablation_name").agg(
                latency_mean_ms=("latency_mean_ms", "mean"),
                gpu_util_mean=("gpu_util_mean", "mean"),
            ).reset_index()
            ablation_summary.to_csv(abl_dir / "ablation_summary.csv", index=False)

        # --- Print summary ---
        print("\n" + "=" * 70)
        print("PER-STRATEGY SUMMARY")
        print("=" * 70)
        if not comparison_df.empty:
            for strat in ["static", "threshold", "moving_average", "lstm"]:
                sub = comparison_df[comparison_df["strategy"] == strat]
                if sub.empty:
                    continue
                print(f"\n  [{STRATEGY_LABELS.get(strat, strat)}]")
                print(f"    avg latency: {sub['latency_mean_ms'].mean():.3f} ms")
                print(f"    avg GPU:     {sub['gpu_util_mean'].mean():.3f}")
                print(f"    avg replicas:{sub['replicas_mean'].mean():.2f}")
                if "pred_mae" in sub.columns:
                    print(f"    pred MAE:    {sub['pred_mae'].mean():.3f}")
                    print(f"    pred RMSE:   {sub['pred_rmse'].mean():.3f}")

    print(f"\nAll outputs saved to: {out_base.resolve()}")


if __name__ == "__main__":
    main()
