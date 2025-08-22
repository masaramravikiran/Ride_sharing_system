# Real-Time Ride Sharing Optimization System (DSA-Focused)

A runnable, VSCode-friendly project that demonstrates a real-time ride matching engine (like Uber/Ola) using **Graphs, BFS, Heaps, HashMaps, Greedy, and a Sliding-Window surge calculator**.

## 🧩 Features
- Add/update drivers and mark them available/unavailable
- Request a ride → matches to the nearest available driver
- Distance modes:
  - **Manhattan** (fast default)
  - **Grid BFS** on an unweighted road grid with obstacles (demonstrates graph + BFS)
- Simple **surge pricing** using a sliding window over recent requests
- Clean modular code: `store`, `matcher`, `graph`, `schemas`, `main`

## 🛠️ Tech
- Python 3.9+
- FastAPI + Uvicorn
- Pydantic
- Standard Library data structures (heapq, deque, threading)

## ⚡ Quick Start (VSCode/Terminal)
```bash
# 1) Create & activate venv
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) Run the API
uvicorn app.main:app --reload
# Server will start at http://127.0.0.1:8000  (Docs: http://127.0.0.1:8000/docs)

# 4) In another terminal, run the demo client
python demo_client.py
```

## 🧪 Try with curl
```bash
# Add drivers
curl -X POST http://127.0.0.1:8000/drivers -H "Content-Type: application/json" -d "{"driver_id":"D1","x":2,"y":3}"
curl -X POST http://127.0.0.1:8000/drivers -H "Content-Type: application/json" -d "{"driver_id":"D2","x":8,"y":1}"

# Request a ride
curl -X POST http://127.0.0.1:8000/rides/request -H "Content-Type: application/json" -d "{"rider_id":"R1","x":3,"y":4}"

# See system state
curl http://127.0.0.1:8000/state
```

## 🔧 Distance Modes
- **Manhattan** (default): `|x1-x2| + |y1-y2|` — simple heuristic for grid-like cities.
- **Grid BFS** (graph): Configure a city grid and optional blocked cells; BFS computes the shortest **number of steps** ignoring weights.

### Configure Grid
```bash
curl -X POST http://127.0.0.1:8000/graph/grid -H "Content-Type: application/json" -d '{"width": 12, "height": 8, "blocked": [[3,3],[3,4],[4,4],[7,2]]}'
```
Then use `distance_mode="bfs"` when requesting a ride:
```bash
curl -X POST http://127.0.0.1:8000/rides/request -H "Content-Type: application/json" -d '{"rider_id":"R2","x":6,"y":3,"distance_mode":"bfs"}'
```

## 🧮 Surge Pricing (Sliding Window)
We track timestamps of recent requests in a fixed window (default 120s). Surge multiplier grows when **demand > supply**.
- Base fare = 100 (configurable)
- Multiplier = `1 + min(2.0, max(0, (requests_in_window / max(1, available_drivers)) - 1) * 0.5)`

## 📁 Structure
```
ride_sharing_system/
  ├─ app/
  │   ├─ __init__.py
  │   ├─ main.py
  │   ├─ store.py
  │   ├─ matcher.py
  │   ├─ graph.py
  │   └─ schemas.py
  ├─ demo_client.py
  ├─ requirements.txt
  └─ README.md
```

## ✅ What to Highlight in Resume
- Matching algorithm uses **heap** to compute nearest driver per request
- **Graph BFS** distance mode to show algorithmic breadth
- **Sliding-window** demand tracker for surge pricing
- Thread-safe in-memory store using `threading.Lock`

---

### Notes
- This is an educational project optimized for clarity. In production you would add persistence, authentication, metrics, and spatial indexing (e.g., geohash/k-d tree).
