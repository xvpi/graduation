import argparse
import concurrent.futures
import json
import threading
import time
from typing import Any, Dict, List
import random
import requests
import numpy as np


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=30.0)

    # 修改为新模型的 URL
    parser.add_argument("--vit-url", type=str, default="http://localhost:8000")  # 新的 Vit URL
    parser.add_argument("--eb7-url", type=str, default="http://localhost:8010")  # 新的 EfficientNet B7 URL
    parser.add_argument("--fasterrcnn-url", type=str, default="http://localhost:8020")  # 新的 Faster R-CNN URL

    parser.add_argument(
        "--preset",
        type=str,
        default="dev",
        choices=["quick", "dev", "full", "stress", "train"],
        help="Global preset for all models",
    )
    return parser.parse_args()


def get_schedule_map(preset: str) -> Dict[str, List[tuple]]:
    """
    每个元素：
    (stage_name, duration_sec, requests_per_round, sleep_sec)
    """
    if preset == "quick":
        return {
            "vit": [
                ("low", 30, 1, 1.0),
                ("mid", 30, 3, 1.0),
                ("recover", 20, 1, 1.0),
            ],
            "eb7": [
                ("low", 30, 1, 1.0),
                ("high", 40, 4, 0.8),
                ("recover", 20, 1, 1.0),
            ],
            "fasterrcnn": [
                ("low", 30, 1, 1.0),
                ("high", 40, 4, 0.8),
                ("recover", 20, 1, 1.0),
            ],
        }

    if preset == "dev":
        return {
            "vit": [
                ("bg_low", 60, 2, 1.0),
                ("bg_mid", 60, 4, 0.8),
                ("bg_high", 60, 6, 0.6),
                ("bg_mid2", 60, 3, 0.8),
                ("recover", 60, 1, 1.2),
            ],
            "eb7": [
                ("warmup", 60, 1, 1.0),
                ("spike_1", 60, 3, 0.8),
                ("spike_2", 60, 5, 0.6),
                ("burst_1", 60, 8, 0.4),
                ("burst_2", 60, 10, 0.3),
                ("recover", 60, 2, 1.0),
            ],
            "fasterrcnn": [
                ("steady_1", 60, 2, 0.9),
                ("steady_2", 60, 3, 0.8),
                ("steady_3", 60, 5, 0.6),
                ("steady_4", 60, 4, 0.7),
                ("recover", 60, 1, 1.0),
            ],
        }

    if preset == "stress":
        return {
            "vit": [
                ("warmup", 60, 2, 1.0),
                ("high", 90, 6, 0.8),
                ("burst", 90, 10, 0.4),
                ("recover", 60, 1, 1.0),
            ],
            "eb7": [
                ("warmup", 60, 2, 1.0),
                ("high", 90, 8, 0.6),
                ("burst_1", 90, 12, 0.4),
                ("burst_2", 90, 16, 0.25),
                ("recover", 60, 2, 1.0),
            ],
            "fasterrcnn": [
                ("warmup", 60, 1, 1.0),
                ("high", 90, 4, 0.8),
                ("burst", 90, 8, 0.4),
                ("recover", 60, 1, 1.0),
            ],
        }
    
    if preset == "train":
        vit_schedule = []
        eb7_schedule = []
        fasterrcnn_schedule = []

        for i in range(10):
            vit_schedule.append(
                (f"vit_{i}", random.randint(40, 100), random.randint(1, 4), random.uniform(0.5, 1.5))
            )
            eb7_schedule.append(
                (f"eb7_{i}", random.randint(40, 100), random.randint(2, 8), random.uniform(0.3, 1.0))
            )
            fasterrcnn_schedule.append(
                (f"fasterrcnn_{i}", random.randint(40, 100), random.randint(1, 6), random.uniform(0.5, 1.2))
            )

        return {
            "vit": vit_schedule,
            "eb7": eb7_schedule,
            "fasterrcnn": fasterrcnn_schedule,
        }

    return {
        "vit": [
            ("low_1", 180, 1, 1.0),
            ("mid_1", 180, 3, 1.0),
            ("high_1", 180, 5, 0.8),
            ("recover", 120, 1, 1.0),
        ],
        "eb7": [
            ("low_1", 180, 1, 1.0),
            ("mid_1", 180, 4, 1.0),
            ("high_1", 180, 8, 0.6),
            ("burst", 180, 12, 0.4),
            ("recover", 120, 2, 1.0),
        ],
        "fasterrcnn": [
            ("low_1", 180, 1, 1.0),
            ("mid_1", 180, 2, 1.0),
            ("high_1", 180, 4, 0.8),
            ("recover", 120, 1, 1.0),
        ],
    }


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
            "name": name,
            "shape": shape,
            "datatype": datatype,
            "data": data,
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
        "BOOL": np.bool_,
        "UINT8": np.uint8,
        "UINT16": np.uint16,
        "UINT32": np.uint32,
        "UINT64": np.uint64,
        "INT8": np.int8,
        "INT16": np.int16,
        "INT32": np.int32,
        "INT64": np.int64,
        "FP16": np.float16,
        "FP32": np.float32,
        "FP64": np.float64,
    }
    if datatype not in mapping:
        raise ValueError(f"Unsupported Triton datatype: {datatype}")
    return mapping[datatype]


def build_binary_request(meta: Dict[str, Any], model_name: str):
    """
    返回:
      request_json: Triton inference header JSON
      binary_blob: 拼接后的原始二进制输入
    """
    inputs_json = []
    binary_chunks = []

    for item in meta.get("inputs", []):
        name = item["name"]
        datatype = item["datatype"]
        shape = normalize_shape(item["shape"])
        total = num_elements(shape)

        np_dtype = np_dtype_from_triton(datatype)

        # 给不同模型构造基础输入
        if model_name == "yolov5s":
            arr = np.ones(total, dtype=np_dtype)
        else:
            arr = np.zeros(total, dtype=np_dtype)

        arr = arr.reshape(shape)
        raw = arr.tobytes()

        inputs_json.append({
            "name": name,
            "shape": shape,
            "datatype": datatype,
            "parameters": {
                "binary_data_size": len(raw)
            }
        })
        binary_chunks.append(raw)

    request_json = {
        "inputs": inputs_json,
        "outputs": [
            {
                "name": item["name"],
                "parameters": {
                    "binary_data": True
                }
            }
            for item in meta.get("outputs", [])
        ]
    }
    binary_blob = b"".join(binary_chunks)
    return request_json, binary_blob

def send_one(
    infer_url: str,
    payload: Dict[str, Any],
    timeout: float,
    *,
    use_binary: bool = False,
    binary_request_json: Dict[str, Any] | None = None,
    binary_blob: bytes | None = None,
):
    if not use_binary:
        resp = requests.post(infer_url, json=payload, timeout=timeout)
    else:
        if binary_request_json is None or binary_blob is None:
            raise ValueError("binary_request_json and binary_blob are required when use_binary=True")

        header_json = json.dumps(binary_request_json, ensure_ascii=False)
        header_bytes = header_json.encode("utf-8")
        body = header_bytes + binary_blob

        headers = {
            "Content-Type": "application/octet-stream",
            "Inference-Header-Content-Length": str(len(header_bytes)),
        }
        resp = requests.post(infer_url, data=body, headers=headers, timeout=timeout)

    text = ""
    try:
        text = resp.text[:1000]
    except Exception:
        pass
    return resp.status_code, text


def run_stage(
    model_name: str,
    infer_url: str,
    payload: Dict[str, Any],
    timeout: float,
    stage_name: str,
    duration_sec: int,
    requests_per_round: int,
    sleep_sec: float,
    *,
    use_binary: bool = False,
    binary_request_json: Dict[str, Any] | None = None,
    binary_blob: bytes | None = None,
) -> None:
    print(
        f"[{model_name}] === {stage_name} start: "
        f"duration={duration_sec}s burst={requests_per_round} sleep={sleep_sec}s ==="
    )

    start = time.time()
    round_idx = 0

    while time.time() - start < duration_sec:
        round_idx += 1
        ok = 0
        err = 0
        t0 = time.time()

        with concurrent.futures.ThreadPoolExecutor(max_workers=requests_per_round) as ex:
            futures = [
                ex.submit(
                    send_one,
                    infer_url,
                    payload,
                    timeout,
                    use_binary=use_binary,
                    binary_request_json=binary_request_json,
                    binary_blob=binary_blob,
                )
                for _ in range(requests_per_round)
            ]
            for f in concurrent.futures.as_completed(futures):
                try:
                    status, body = f.result()
                    if status == 200:
                        ok += 1
                    else:
                        err += 1
                        if err <= 3:
                            print(f"[{model_name}] ERROR status={status} body={body}")
                except Exception:
                    err += 1

        elapsed = time.time() - t0
        print(
            f"[{model_name}] {stage_name} round={round_idx} "
            f"ok={ok}/{requests_per_round} err={err} round_time={elapsed:.2f}s"
        )
        time.sleep(sleep_sec)

    print(f"[{model_name}] === {stage_name} end ===")


def run_model_schedule(
    model_name: str,
    base_url: str,
    timeout: float,
    schedule: List[tuple],
) -> None:
    infer_url = f"{base_url.rstrip('/')}/v2/models/{model_name}/infer"
    meta = get_model_metadata(base_url, model_name, timeout)

    use_binary = model_requires_binary(meta)

    payload = build_payload_from_metadata(meta, model_name)

    binary_request_json = None
    binary_blob = None
    if use_binary:
        binary_request_json, binary_blob = build_binary_request(meta, model_name)

    print(f"\n[{model_name}] === Model metadata ===")
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    print(f"[{model_name}] use_binary={use_binary}")

    if not use_binary:
        print(f"[{model_name}] === Generated payload summary ===")
        for item in payload["inputs"]:
            print(
                f"[{model_name}] input={item['name']} "
                f"datatype={item['datatype']} "
                f"shape={item['shape']} elements={len(item['data'])}"
            )
    else:
        print(f"[{model_name}] === Generated binary request summary ===")
        for item in binary_request_json["inputs"]:
            print(
                f"[{model_name}] input={item['name']} "
                f"datatype={item['datatype']} "
                f"shape={item['shape']} "
                f"binary_data_size={item['parameters']['binary_data_size']}"
            )

    for stage in schedule:
        run_stage(
            model_name=model_name,
            infer_url=infer_url,
            payload=payload,
            timeout=timeout,
            stage_name=stage[0],
            duration_sec=stage[1],
            requests_per_round=stage[2],
            sleep_sec=stage[3],
            use_binary=use_binary,
            binary_request_json=binary_request_json,
            binary_blob=binary_blob,
        )


def main() -> None:
    args = parse_args()

    base_urls = {
        "vit": args.vit_url,         # 更新为新模型的 URL
        "eb7": args.eb7_url,         # 更新为新模型的 URL
        "fasterrcnn": args.fasterrcnn_url,  # 更新为新模型的 URL
    }
    schedule_map = get_schedule_map(args.preset)

    threads = []
    for model_name in ["vit", "eb7", "fasterrcnn"]:
        delay = random.uniform(0, 10)
        print(f"[{model_name}] start delayed by {delay:.2f}s")
        time.sleep(delay)
        t = threading.Thread(
            target=run_model_schedule,
            kwargs={
                "model_name": model_name,
                "base_url": base_urls[model_name],
                "timeout": args.timeout,
                "schedule": schedule_map[model_name],
            },
            daemon=False,
        )
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    print("=== all model schedules finished ===")


if __name__ == "__main__":
    main()