"""Quick demo client that hits the API locally.
Run the server first:

    uvicorn app.main:app --reload

Then run:

    python demo_client.py
"""
import time
import requests

BASE = "http://127.0.0.1:8000"

def pretty(r):
    try:
        print(f"{r.status_code}: {r.json()}\n")
    except Exception:
        print(r.status_code, r.text)

print("Adding drivers...")
pretty(requests.post(f"{BASE}/drivers", json={"driver_id": "D1", "x": 2, "y": 3}))
pretty(requests.post(f"{BASE}/drivers", json={"driver_id": "D2", "x": 8, "y": 1}))
pretty(requests.post(f"{BASE}/drivers", json={"driver_id": "D3", "x": 5, "y": 6}))

print("Configure grid with a couple of blocks and 12x8 size...")
pretty(requests.post(f"{BASE}/graph/grid", json={"width": 12, "height": 8, "blocked": [[3,3],[3,4],[4,4],[7,2]]}))

print("Request rides (manhattan)...")
pretty(requests.post(f"{BASE}/rides/request", json={"rider_id": "R1", "x": 3, "y": 4, "distance_mode": "manhattan"}))
time.sleep(0.5)
pretty(requests.post(f"{BASE}/rides/request", json={"rider_id": "R2", "x": 10, "y": 2}))

print("Request ride (bfs over grid graph)...")
pretty(requests.post(f"{BASE}/rides/request", json={"rider_id": "R3", "x": 6, "y": 3, "distance_mode": "bfs"}))

print("Complete a ride and free a driver...")
pretty(requests.post(f"{BASE}/rides/complete/D1"))

print("System state:")
pretty(requests.get(f"{BASE}/state"))
