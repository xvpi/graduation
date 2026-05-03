from __future__ import annotations
import argparse
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader

from utils.config_loader import load_config
from storage.csv_store import read_all_metrics
from predictor.dataset import build_qps_sequence_dataset
from predictor.lstm_model import QpsLSTM
from predictor.model_io import save_model


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", type=str, default=None, help="run_id to train from")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config()

    if args.run_id:
        config["app"]["run_id"] = args.run_id
        run_dir = Path(config["storage"]["runs_base_dir"]) / args.run_id
        metrics_csv_path = run_dir / "metrics.csv"
    else:
        metrics_csv_path = Path(config["storage"]["metrics_csv_path"])

    if not metrics_csv_path.exists():
        raise FileNotFoundError(f"metrics file not found: {metrics_csv_path}")

    interval_seconds = int(config["app"]["loop_interval_seconds"])
    sequence_length = int(config["model"]["sequence_length"])
    hidden_size = int(config["model"]["hidden_size"])
    num_layers = int(config["model"]["num_layers"])
    learning_rate = float(config["training"]["learning_rate"])
    epochs = int(config["training"]["epochs"])
    batch_size = int(config["training"]["batch_size"])
    model_path = config["model"]["model_path"]

    rows = read_all_metrics(str(metrics_csv_path))
    xs, ys = build_qps_sequence_dataset(rows, interval_seconds, sequence_length)

    if len(xs) == 0:
        raise RuntimeError("Not enough training data. Collect more metrics first.")

    x_tensor = torch.tensor(xs, dtype=torch.float32)
    y_tensor = torch.tensor(ys, dtype=torch.float32)

    dataset = TensorDataset(x_tensor, y_tensor)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    model = QpsLSTM(input_size=1, hidden_size=hidden_size, num_layers=num_layers)
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    criterion = nn.MSELoss()

    model.train()
    for epoch in range(epochs):
        total_loss = 0.0
        for xb, yb in loader:
            optimizer.zero_grad()
            pred = model(xb)
            loss = criterion(pred, yb)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        avg_loss = total_loss / max(1, len(loader))
        print(f"epoch={epoch+1}/{epochs} loss={avg_loss:.6f}")

    save_model(
        model,
        model_path=model_path,
        meta={
            "input_size": 1,
            "hidden_size": hidden_size,
            "num_layers": num_layers,
            "sequence_length": sequence_length,
            "trained_from_run_id": args.run_id if args.run_id else config["app"]["run_id"],
            "metrics_csv_path": str(metrics_csv_path),
        },
    )
    print(f"saved model to {model_path}")


if __name__ == "__main__":
    main()