from typing import Dict, Tuple, Optional, Deque, List
from collections import deque
import threading
import time

Coord = Tuple[int, int]

class DataStore:
    """Thread-safe in-memory store for drivers and demand."""
    def __init__(self, demand_window_seconds: int = 120):
        self._lock = threading.Lock()
        self.drivers: Dict[str, Dict] = {}  # driver_id -> {x, y, available}
        self.demand_window_seconds = demand_window_seconds
        self.recent_requests: Deque[float] = deque(maxlen=10_000)

    def add_driver(self, driver_id: str, x: int, y: int):
        with self._lock:
            self.drivers[driver_id] = {"x": x, "y": y, "available": True}

    def update_driver(self, driver_id: str, x: Optional[int] = None, y: Optional[int] = None, available: Optional[bool] = None):
        with self._lock:
            if driver_id not in self.drivers:
                raise KeyError("Driver not found")
            if x is not None:
                self.drivers[driver_id]["x"] = x
            if y is not None:
                self.drivers[driver_id]["y"] = y
            if available is not None:
                self.drivers[driver_id]["available"] = available

    def get_driver(self, driver_id: str) -> Optional[Dict]:
        with self._lock:
            return dict(self.drivers.get(driver_id)) if driver_id in self.drivers else None

    def available_drivers(self) -> List[Tuple[str, Coord]]:
        with self._lock:
            return [(did, (d["x"], d["y"])) for did, d in self.drivers.items() if d.get("available")]

    def mark_unavailable(self, driver_id: str):
        with self._lock:
            if driver_id in self.drivers:
                self.drivers[driver_id]["available"] = False

    def mark_available(self, driver_id: str):
        self.update_driver(driver_id, available=True)

    def note_request(self):
        now = time.time()
        with self._lock:
            self.recent_requests.append(now)

    def demand_stats(self) -> Dict[str, float]:
        horizon = time.time() - self.demand_window_seconds
        with self._lock:
            while self.recent_requests and self.recent_requests[0] < horizon:
                self.recent_requests.popleft()
            requests_in_window = len(self.recent_requests)
            available = sum(1 for d in self.drivers.values() if d.get("available"))
        return {"requests_in_window": requests_in_window, "available_drivers": available}
