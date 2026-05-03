"""
多模型实验负载生成器 — 论文对比实验专用
支持 3 种确定性负载模式：staircase / sine / burst
每种模式提供相同的负载给所有策略，保证公平对比。

用法：
  python send_multi_model_schedule_experiment.py --preset staircase
  python send_multi_model_schedule_experiment.py --preset sine
  python send_multi_model_schedule_experiment.py --preset burst
"""
import argparse
import concurrent.futures
import json
import math
import threading
import time
from typing import Any, Dict, List
import random
import requests
import numpy as np


# ---------- CLI ----------
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--vit-url", type=str, default="http://localhost:8000")
    parser.add_argument("--eb7-url", type=str, default="http://localhost:8010")
    parser.add_argument("--fasterrcnn-url", type=str, default="http://localhost:8020")
    parser.add_argument(
        "--preset",
        type=str,
        default="staircase",
        choices=["staircase", "sine", "burst"],
        help="Load pattern for experiment (same for all models)",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed for burst preset")
    return parser.parse_args()


# ---------- Triton helpers (reuse from original) ----------
def get_model_metadata(base_url: str, model: str, timeout: float) -> Dict[str, Any]:
    url = f"{base_url.rstrip('/')}/v2/models/{model}"
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def normalize_shape(shape: List[int]) -> List[int]:
    out = []
    for dim in shape:
        if dim in (-1, 0):
            out.append(1)
        else:
            out.append(int(dim))
    return out


def num_elements(shape: List[int]) -> int:
    total = 1
    for d in shape:
        total *= int(d)
    return total


def default_scalar_for_dtype(dtype: str) -> Any:
    dtype = dtype.upper()
    if "BOOL" in dtype:
        return False
    if "INT" in dtype or "UINT" in dtype:
        return 0
    return 0.0


def build_payload_from_metadata(meta: Dict[str, Any], model_name: str) -> Dict[str, Any]:
    inputs = []
    for item in meta.get("inputs", []):
        name = item["name"]
        datatype = item["datatype"]
        shape = normalize_shape(item["shape"])
        total = num_elements(shape)
        value = default_scalar_for_dtype(datatype)
        data = [value] * total
        inputs.append({
            "name": name, "shape": shape,
            "datatype": datatype, "data": data,
        })
    return {"inputs": inputs}


def model_requires_binary(meta: Dict[str, Any]) -> bool:
    for item in meta.get("inputs", []):
        if item["datatype"].upper() == "FP16":
            return True
    return False


def np_dtype_from_triton(datatype: str):
    datatype = datatype.upper()
    mapping = {
        "BOOL": np.bool_, "UINT8": np.uint8, "UINT16": np.uint16,
        "UINT32": np.uint32, "UINT64": np.uint64,
        "INT8": np.int8, "INT16": np.int16, "INT32": np.int32, "INT64": np.int64,
        "FP16": np.float16, "FP32": np.float32, "FP64": np.float64,
    }
    if datatype not in mapping:
        raise ValueError(f"Unsupported Triton datatype: {datatype}")
    return mapping[datatype]


def build_binary_request(meta: Dict[str, Any], model_name: str):
    inputs_json = []
    binary_chunks = []
    for item in meta.get("inputs", []):
        name = item["name"]
        datatype = item["datatype"]
        shape = normalize_shape(item["shape"])
        total = num_elements(shape)
        np_dtype = np_dtype_from_triton(datatype)
        arr = np.zeros(total, dtype=np_dtype).reshape(shape)
        raw = arr.tobytes()
        inputs_json.append({
            "name": name, "shape": shape, "datatype": datatype,
            "parameters": {"binary_data_size": len(raw)}
        })
        binary_chunks.append(raw)
    request_json = {
        "inputs": inputs_json,
        "outputs": [{"name": item["name"], "parameters": {"binary_data": True}}
                    for item in meta.get("outputs", [])]
    }
    binary_blob = b"".join(binary_chunks)
    return request_json, binary_blob


def send_one(infer_url, payload, timeout, *, use_binary=False,
             binary_request_json=None, binary_blob=None):
    if not use_binary:
        resp = requests.post(infer_url, json=payload, timeout=timeout)
    else:
        header_json = json.dumps(binary_request_json, ensure_ascii=False)
        header_bytes = header_json.encode("utf-8")
        body = header_bytes + binary_blob
        headers = {
            "Content-Type": "application/octet-stream",
            "Inference-Header-Content-Length": str(len(header_bytes)),
        }
        resp = requests.post(infer_url, data=body, headers=headers, timeout=timeout)
    return resp.status_code


# ---------- Load pattern generators ----------
def make_staircase_schedule(model_name: str, base_qps: float = 1.0) -> List[tuple]:
    """阶梯式负载：低→中→高→突发→回落，每段等长"""
    duration = 300  # 5 min per stage, 6 stages = 30 min
    if model_name == "vit":
        return [
            ("low",    duration, int(base_qps * 1),  1.0),
            ("mid",    duration, int(base_qps * 3),  1.0),
            ("high",   duration, int(base_qps * 5),  0.8),
            ("peak",   duration, int(base_qps * 8),  0.5),
            ("mid2",   duration, int(base_qps * 3),  1.0),
            ("low2",   duration, int(base_qps * 1),  1.0),
        ]
    elif model_name == "eb7":
        return [
            ("low",    duration, int(base_qps * 1),  1.0),
            ("mid",    duration, int(base_qps * 4),  1.0),
            ("high",   duration, int(base_qps * 8),  0.6),
            ("peak",   duration, int(base_qps * 12), 0.4),
            ("mid2",   duration, int(base_qps * 4),  1.0),
            ("low2",   duration, int(base_qps * 1),  1.0),
        ]
    else:  # fasterrcnn
        return [
            ("low",    duration, int(base_qps * 1),  1.0),
            ("mid",    duration, int(base_qps * 2),  1.0),
            ("high",   duration, int(base_qps * 4),  0.8),
            ("peak",   duration, int(base_qps * 6),  0.6),
            ("mid2",   duration, int(base_qps * 2),  1.0),
            ("low2",   duration, int(base_qps * 1),  1.0),
        ]


def make_sine_schedule(model_name: str) -> List[tuple]:
    """正弦波式周期性负载 — 用多个短阶段逼近正弦波形"""
    total_duration = 30 * 60  # 30 minutes
    stages = 30  # 1 min per stage
    stage_duration = total_duration // stages  # 60s each

    if model_name == "vit":
        amp = 4.0
        base = 3.0
    elif model_name == "eb7":
        amp = 6.0
        base = 4.0
    else:
        amp = 3.0
        base = 2.0

    schedule = []
    for i in range(stages):
        phase = 2 * math.pi * i / stages
        qps = max(1.0, base + amp * math.sin(phase))
        rpr = max(1, int(qps))
        slp = max(0.3, rpr / qps)
        schedule.append((f"sine_{i}", stage_duration, rpr, slp))
    return schedule


def make_burst_schedule(model_name: str, seed: int = 42) -> List[tuple]:
    """随机突发负载 — 固定种子保证可复现"""
    rng = random.Random(seed)
    total_duration = 30 * 60  # 30 minutes
    schedule = []
    elapsed = 0

    if model_name == "vit":
        qps_range = (1, 8)
    elif model_name == "eb7":
        qps_range = (2, 14)
    else:
        qps_range = (1, 7)

    stage_idx = 0
    while elapsed < total_duration:
        dur = rng.randint(40, 120)
        if elapsed + dur > total_duration:
            dur = total_duration - elapsed
        # Random load level: low/medium/high/burst
        level = rng.choices(["low", "mid", "high", "burst"], weights=[0.3, 0.3, 0.25, 0.15])[0]
        if level == "low":
            rpr = rng.randint(qps_range[0], qps_range[0] + 1)
        elif level == "mid":
            rpr = rng.randint(qps_range[0] + 1, (qps_range[0] + qps_range[1]) // 2)
        elif level == "high":
            rpr = rng.randint((qps_range[0] + qps_range[1]) // 2, qps_range[1] - 1)
        else:
            rpr = rng.randint(qps_range[1] - 1, qps_range[1] + 2)
        slp = rng.uniform(0.3, 1.2)
        schedule.append((f"burst_{stage_idx}", dur, max(1, rpr), slp))
        elapsed += dur
        stage_idx += 1
    return schedule


# ---------- Run ----------
def run_stage(model_name, infer_url, payload, timeout, stage_name,
              duration_sec, requests_per_round, sleep_sec, *,
              use_binary=False, binary_request_json=None, binary_blob=None):
    print(f"[{model_name}] {stage_name}: dur={duration_sec}s burst={requests_per_round} sleep={sleep_sec:.2f}s")
    start = time.time()
    round_idx = 0
    while time.time() - start < duration_sec:
        round_idx += 1
        ok = 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=requests_per_round) as ex:
            futures = [ex.submit(send_one, infer_url, payload, timeout,
                                 use_binary=use_binary,
                                 binary_request_json=binary_request_json,
                                 binary_blob=binary_blob)
                       for _ in range(requests_per_round)]
            for f in concurrent.futures.as_completed(futures):
                try:
                    if f.result() == 200:
                        ok += 1
                except Exception:
                    pass
        if round_idx % 5 == 0:
            print(f"[{model_name}] {stage_name} round={round_idx} ok={ok}/{requests_per_round}")
        time.sleep(sleep_sec)
    print(f"[{model_name}] {stage_name} done")


def run_model_schedule(model_name, base_url, timeout, schedule):
    infer_url = f"{base_url.rstrip('/')}/v2/models/{model_name}/infer"
    meta = get_model_metadata(base_url, model_name, timeout)
    use_binary = model_requires_binary(meta)
    payload = build_payload_from_metadata(meta, model_name)
    binary_request_json = None
    binary_blob = None
    if use_binary:
        binary_request_json, binary_blob = build_binary_request(meta, model_name)

    print(f"[{model_name}] use_binary={use_binary}, stages={len(schedule)}")
    for stage in schedule:
        run_stage(model_name, infer_url, payload, timeout, stage[0],
                  stage[1], stage[2], stage[3],
                  use_binary=use_binary,
                  binary_request_json=binary_request_json,
                  binary_blob=binary_blob)


def main():
    args = parse_args()
    random.seed(args.seed)

    base_urls = {"vit": args.vit_url, "eb7": args.eb7_url, "fasterrcnn": args.fasterrcnn_url}

    if args.preset == "staircase":
        schedules = {m: make_staircase_schedule(m) for m in base_urls}
    elif args.preset == "sine":
        schedules = {m: make_sine_schedule(m) for m in base_urls}
    else:
        schedules = {m: make_burst_schedule(m, seed=args.seed) for m in base_urls}

    # Print schedule summary
    for model_name, sched in schedules.items():
        total_s = sum(stage[1] for stage in sched)
        print(f"[{model_name}] preset={args.preset} stages={len(sched)} total_duration={total_s}s ({total_s/60:.1f}min)")

    threads = []
    for model_name in ["vit", "eb7", "fasterrcnn"]:
        t = threading.Thread(
            target=run_model_schedule,
            kwargs={"model_name": model_name, "base_url": base_urls[model_name],
                    "timeout": args.timeout, "schedule": schedules[model_name]},
            daemon=False,
        )
        t.start()
        threads.append(t)
        time.sleep(1.0)

    for t in threads:
        t.join()
    print("=== all experiment schedules finished ===")


if __name__ == "__main__":
    main()
