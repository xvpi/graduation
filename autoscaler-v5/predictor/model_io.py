from __future__ import annotations
import json
from pathlib import Path
import torch
from predictor.lstm_model import QpsLSTM


def save_model(model: QpsLSTM, model_path: str, meta: dict) -> None:
    path = Path(model_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    torch.save(model.state_dict(), model_path)

    meta_path = path.with_suffix(".json")
    with meta_path.open("w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


def load_model(model_path: str, device: str = "cpu") -> tuple[QpsLSTM, dict]:
    path = Path(model_path)
    meta_path = path.with_suffix(".json")

    with meta_path.open("r", encoding="utf-8") as f:
        meta = json.load(f)

    model = QpsLSTM(
        input_size=meta["input_size"],
        hidden_size=meta["hidden_size"],
        num_layers=meta["num_layers"],
    )
    state_dict = torch.load(model_path, map_location=device)
    model.load_state_dict(state_dict)
    model.eval()
    return model, meta