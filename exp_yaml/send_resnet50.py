import time
import requests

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

while True:
    try:
        r = requests.post(URL, json=payload, timeout=30)
        print(r.status_code)
    except Exception as e:
        print("ERROR:", e)
    time.sleep(0.2)