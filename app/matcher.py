import heapq
from typing import Tuple, Optional, Dict, List, Literal
from .graph import GridGraph
from .store import DataStore

Coord = Tuple[int, int]

def manhattan(a: Coord, b: Coord) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

class Matcher:
    def __init__(self, store: DataStore, graph: Optional[GridGraph] = None):
        self.store = store
        self.graph = graph or GridGraph()

    def set_graph(self, graph: GridGraph):
        self.graph = graph

    def _distance(self, a: Coord, b: Coord, mode: Literal["manhattan", "bfs"]) -> Optional[int]:
        if mode == "manhattan":
            return manhattan(a, b)
        else:
            return self.graph.bfs_distance(a, b)

    def surge_pricing(self, base_fare: float = 100.0) -> Dict[str, float]:
        stats = self.store.demand_stats()
        demand = stats["requests_in_window"]
        supply = max(1, stats["available_drivers"])  # avoid div by zero
        ratio = demand / supply
        multiplier = 1 + min(2.0, max(0.0, (ratio - 1) * 0.5))  # caps extra at 2.0
        return {"base_fare": base_fare, "multiplier": round(multiplier, 2), "estimated_fare": round(base_fare * multiplier, 2), "demand": demand, "supply": supply}

    def match_nearest(self, rider_loc: Coord, distance_mode: Literal["manhattan", "bfs"] = "manhattan") -> Optional[Tuple[str, Coord, int]]:
        # Build a heap of (distance, driver_id, driver_loc)
        heap: List[Tuple[int, str, Coord]] = []
        for driver_id, dloc in self.store.available_drivers():
            dist = self._distance(dloc, rider_loc, distance_mode)
            if dist is not None:
                heapq.heappush(heap, (dist, driver_id, dloc))

        if not heap:
            return None
        dist, driver_id, dloc = heapq.heappop(heap)
        # Mark driver unavailable (assigned)
        self.store.mark_unavailable(driver_id)
        return (driver_id, dloc, dist)
