import time
import requests
import concurrent.futures

URL = "http://localhost:8000/v2/models/resnet50/infer"

payload = {
    "inputs": [
        {
            "name": "x",
            "shape": [1, 3, 224, 224],
            "datatype": "FP32",
            "data": [0.0] * (1 * 3 * 224 * 224)
        }
    ]
}

def send_one():
    r = requests.post(URL, json=payload, timeout=30)
    return r.status_code

def run_stage(stage_name: str, duration_sec: int, requests_per_round: int, sleep_sec: float):
    print(f"=== {stage_name} start: duration={duration_sec}s, burst={requests_per_round}, sleep={sleep_sec}s ===")
    start = time.time()
    while time.time() - start < duration_sec:
        with concurrent.futures.ThreadPoolExecutor(max_workers=requests_per_round) as ex:
            futures = [ex.submit(send_one) for _ in range(requests_per_round)]
            ok = 0
            for f in futures:
                try:
                    if f.result() == 200:
                        ok += 1
                except Exception:
                    pass
        print(f"{stage_name}: ok={ok}/{requests_per_round}")
        time.sleep(sleep_sec)
    print(f"=== {stage_name} end ===")

schedule = [
    ("low_1",     300, 1, 1.0),   # 约 1 qps
    ("medium_1",  300, 3, 1.0),   # 约 3 qps
    ("high_1",    300, 6, 1.0),   # 约 6 qps
    ("burst",     180, 12, 0.5),  # 更高突发
    ("medium_2",  300, 4, 1.0),   # 回落
    ("low_2",     300, 1, 1.0),   # 低负载
    ("idle",      120, 1, 3.0),   # 接近空闲
]

if __name__ == "__main__":
    for item in schedule:
        run_stage(*item)