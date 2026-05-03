from __future__ import annotations
import json
import time
from pathlib import Path

from utils.config_loader import load_config
from collector.collector_triton_main import collect_triton_metrics
from storage.csv_store import append_metrics_row, read_recent_metrics
from storage.state_store import load_state, save_state, utc_now_iso
from predictor.predict_main import predict_qps
from decision.decision_main import make_decision
from executor.k8s_scale import K8sScaler
from decision.feature_builder import build_features


def append_action_log(log_path: str, record: dict) -> None:
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def main() -> None:
    config = load_config()

    scaling_cfg = config["scaling"]
    storage_cfg = config["storage"]
    app_cfg = config["app"]

    scaler = K8sScaler(namespace=scaling_cfg["namespace"])

    loop_interval = int(app_cfg["loop_interval_seconds"])
    history_size = int(app_cfg["metrics_history_size"])

    print(f"Autoscaler started. run_id={config['app']['run_id']}")
    print(f"run_dir={storage_cfg['run_dir']}")

    while True:
        try:
            metrics = collect_triton_metrics(config)

            current_replicas = scaler.get_current_replicas(scaling_cfg["deployment_name"])
            metrics["replicas"] = current_replicas

            append_metrics_row(storage_cfg["metrics_csv_path"], metrics)

            recent_rows = read_recent_metrics(storage_cfg["metrics_csv_path"], history_size)
            predicted_qps = predict_qps(config, recent_rows)
            
            features = build_features(
                recent_rows,
                interval_seconds=int(config["app"]["loop_interval_seconds"])
            )


            state = load_state(storage_cfg["state_json_path"])
            decision = make_decision(
                config=config,
                predicted_qps=predicted_qps,
                features=features,   # v3新增
                current_replicas=current_replicas,
                state=state,
            )

            action = decision["action"]
            target_replicas = int(decision["target_replicas"])
            updated_state = decision["updated_state"]

            log_record = {
                "timestamp": utc_now_iso(),
                "metrics": metrics,
                "decision": {
                    "predicted_qps": predicted_qps,
                    "current_replicas": current_replicas,
                    "target_replicas": target_replicas,
                    "action": action,
                    "reason": decision["reason"],
                }
            }

            if action in ("scale_out", "scale_in") and target_replicas != current_replicas:
                scaler.scale_deployment(
                    deployment_name=scaling_cfg["deployment_name"],
                    replicas=target_replicas,
                )
                updated_state["last_scale_time"] = utc_now_iso()
                log_record["execution"] = {
                    "status": "scaled",
                    "new_replicas": target_replicas,
                }
                print(
                    f"[SCALE] action={action} current={current_replicas} "
                    f"target={target_replicas} predicted_qps={predicted_qps:.2f}"
                )
            else:
                log_record["execution"] = {"status": "no_action"}
                print(
                    f"[NOOP] current={current_replicas} target={target_replicas} "
                    f"predicted_qps={predicted_qps:.2f} reason={decision['reason']}"
                )

            save_state(updated_state, storage_cfg["state_json_path"])
            append_action_log(storage_cfg["actions_log_path"], log_record)

        except Exception as e:
            print(f"[ERROR] {e}")

        time.sleep(loop_interval)


if __name__ == "__main__":
    main()