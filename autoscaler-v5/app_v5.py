from __future__ import annotations
import argparse
import copy
import json
import time
from pathlib import Path
from typing import Dict, Any

from utils.config_loader_v5 import load_config_v5
from collector.collector_triton_multi import collect_all_models_metrics
from storage.csv_store import append_metrics_row
from storage.v4_store import append_jsonl, append_global_summary, read_recent_csv_rows
from storage.state_store import load_state, save_state, utc_now_iso
from predictor.predict_main import predict_qps
from decision.feature_builder import build_features
from decision.rules_v4 import decide_actions_v4
from executor.k8s_scale import K8sScaler


def build_local_predict_config(global_cfg: Dict[str, Any], model_cfg: Dict[str, Any]) -> Dict[str, Any]:
    # 策略驱动的预测器类型：strategy 字段覆盖每个模型的 predictor.type
    strategy = global_cfg.get("strategy", "lstm")
    if strategy == "static":
        predictor_type = "static"
    elif strategy == "threshold":
        predictor_type = "threshold"
    elif strategy == "moving_average":
        predictor_type = "moving_average"
    else:
        predictor_type = model_cfg.get("predictor", {}).get(
            "type", global_cfg["predictor"]["default_type"]
        )

    cfg = {
        "app": {
            "loop_interval_seconds": global_cfg["app"]["loop_interval_seconds"],
            "metrics_history_size": global_cfg["app"]["metrics_history_size"],
            "run_id": global_cfg["app"]["run_id"],
        },
        "predictor": {
            "type": predictor_type,
            "moving_average_window": global_cfg["predictor"].get("moving_average_window", 3),
        },
        "model": {
            "model_path": model_cfg.get("predictor", {}).get("model_path", ""),
            "sequence_length": global_cfg["model_defaults"]["sequence_length"],
            "hidden_size": global_cfg["model_defaults"]["hidden_size"],
            "num_layers": global_cfg["model_defaults"]["num_layers"],
        },
    }
    return cfg


def append_model_action_log(path: str, record: Dict[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=str, default="config/config_v5.yaml",
                   help="Path to config YAML")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config_v5(path=args.config)
    scaler = K8sScaler(namespace=config["global"]["namespace"])

    loop_interval = int(config["app"]["loop_interval_seconds"])
    history_size = int(config["app"]["metrics_history_size"])

    print(f"Autoscaler v5 started. run_id={config['app']['run_id']}")
    print(f"run_dir={config['storage']['run_dir']}")
    print(f"strategy={config.get('strategy', 'lstm')}  ablation={config.get('ablation', {})}")

    model_cfg_map = {m["name"]: m for m in config["models"]}

    while True:
        try:
            metrics_map = collect_all_models_metrics(config["models"])
            model_runtime: Dict[str, Dict[str, Any]] = {}

            # 1) 逐模型采集、存储、预测、构造features
            for name, model_cfg in model_cfg_map.items():
                metrics = metrics_map[name]
                current_replicas = scaler.get_current_replicas(model_cfg["deployment_name"])
                metrics["replicas"] = current_replicas
                metrics["run_id"] = config["app"]["run_id"]

                append_metrics_row(model_cfg["storage"]["metrics_csv_path"], metrics)

                recent_rows = read_recent_csv_rows(model_cfg["storage"]["metrics_csv_path"], history_size)
                features = build_features(
                    recent_rows,
                    interval_seconds=loop_interval,
                )

                local_predict_cfg = build_local_predict_config(config, model_cfg)
                try:
                    predicted_qps = predict_qps(local_predict_cfg, recent_rows)
                except Exception:
                    # LSTM not ready → fallback to moving_average
                    # (only relevant for lstm strategy; static/threshold never fail)
                    fallback_cfg = copy.deepcopy(local_predict_cfg)
                    fallback_cfg["predictor"]["type"] = "moving_average"
                    predicted_qps = predict_qps(fallback_cfg, recent_rows)

                state = load_state(model_cfg["storage"]["state_json_path"])
                model_runtime[name] = {
                    "model_cfg": model_cfg,
                    "predicted_qps": predicted_qps,
                    "features": features,
                    "current_replicas": current_replicas,
                    "state": state,
                }

            # 2) 统一决策
            decisions = decide_actions_v4(config, model_runtime)

            # 3) 执行 scale
            total_replicas = 0
            total_targets = 0
            total_pred_qps = 0.0
            gpu_vals = []
            cpu_vals = []

            for name, rt in model_runtime.items():
                model_cfg = rt["model_cfg"]
                decision = decisions[name]
                state = decision["updated_state"]

                current_replicas = int(decision["current_replicas"])
                target_replicas = int(decision["target_replicas"])
                action = decision["action"]

                total_replicas += current_replicas
                total_targets += target_replicas
                total_pred_qps += float(rt["predicted_qps"])
                gpu_vals.append(float(rt["features"]["gpu_util"]))
                cpu_vals.append(float(rt["features"]["cpu_util"]))

                log_record = {
                    "timestamp": utc_now_iso(),
                    "model_name": name,
                    "metrics": metrics_map[name],
                    "features": rt["features"],
                    "decision": {
                        "predicted_qps": rt["predicted_qps"],
                        "current_replicas": current_replicas,
                        "local_target": decision["local_target"],
                        "allocated_target": decision["allocated_target"],
                        "target_replicas": target_replicas,
                        "action": action,
                        "reason": decision["reason"],
                        "pressure_score": decision["pressure_score"],
                    }
                }

                if action in ("scale_out", "scale_in") and target_replicas != current_replicas:
                    scaler.scale_deployment(
                        deployment_name=model_cfg["deployment_name"],
                        replicas=target_replicas,
                    )
                    state["last_scale_time"] = utc_now_iso()
                    log_record["execution"] = {
                        "status": "scaled",
                        "new_replicas": target_replicas,
                    }
                    print(
                        f"[{name}] action={action} current={current_replicas} "
                        f"target={target_replicas} predicted_qps={rt['predicted_qps']:.2f} "
                        f"reason={decision['reason']}"
                    )
                else:
                    log_record["execution"] = {"status": "no_action"}
                    print(
                        f"[{name}] NOOP current={current_replicas} "
                        f"target={target_replicas} predicted_qps={rt['predicted_qps']:.2f} "
                        f"reason={decision['reason']}"
                    )

                save_state(state, model_cfg["storage"]["state_json_path"])
                append_model_action_log(model_cfg["storage"]["actions_log_path"], log_record)

            # 4) 记全局摘要
            avg_gpu = sum(gpu_vals) / len(gpu_vals) if gpu_vals else 0.0
            avg_cpu = sum(cpu_vals) / len(cpu_vals) if cpu_vals else 0.0

            append_global_summary(
                config["storage"]["global_summary_csv_path"],
                {
                    "timestamp": utc_now_iso(),
                    "run_id": config["app"]["run_id"],
                    "total_replicas": total_replicas,
                    "total_target_replicas": total_targets,
                    "total_predicted_qps": total_pred_qps,
                    "avg_gpu_util": avg_gpu,
                    "avg_cpu_util": avg_cpu,
                    "budget": config["global"]["total_gpu_budget"],
                }
            )

            append_jsonl(
                config["storage"]["global_actions_log_path"],
                {
                    "timestamp": utc_now_iso(),
                    "run_id": config["app"]["run_id"],
                    "budget": config["global"]["total_gpu_budget"],
                    "decisions": {
                        name: {
                            "current_replicas": decisions[name]["current_replicas"],
                            "target_replicas": decisions[name]["target_replicas"],
                            "allocated_target": decisions[name]["allocated_target"],
                            "local_target": decisions[name]["local_target"],
                            "action": decisions[name]["action"],
                            "reason": decisions[name]["reason"],
                        }
                        for name in decisions
                    }
                }
            )

        except Exception as e:
            print(f"[ERROR] {e}")

        time.sleep(loop_interval)


if __name__ == "__main__":
    main()