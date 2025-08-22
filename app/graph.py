from collections import deque
from typing import Set, Tuple, Optional

Coord = Tuple[int, int]

class GridGraph:
    """Unweighted grid graph for BFS shortest path (4-directional)."""
    def __init__(self, width: int = 20, height: int = 20, blocked: Optional[Set[Coord]] = None):
        self.width = width
        self.height = height
        self.blocked = blocked or set()

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def passable(self, x: int, y: int) -> bool:
        return (x, y) not in self.blocked

    def neighbors(self, x: int, y: int):
        for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
            nx, ny = x + dx, y + dy
            if self.in_bounds(nx, ny) and self.passable(nx, ny):
                yield (nx, ny)

    def bfs_distance(self, start: Coord, goal: Coord) -> Optional[int]:
        if start == goal:
            return 0
        if not (self.in_bounds(*start) and self.in_bounds(*goal)):
            return None
        if not (self.passable(*start) and self.passable(*goal)):
            return None

        q = deque([start])
        dist = {start: 0}
        while q:
            x, y = q.popleft()
            for nx, ny in self.neighbors(x, y):
                if (nx, ny) not in dist:
                    dist[(nx, ny)] = dist[(x, y)] + 1
                    if (nx, ny) == goal:
                        return dist[(nx, ny)]
                    q.append((nx, ny))
        return None
