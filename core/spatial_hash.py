"""
spatial_hash.py
2D spatial hash grid for fast local entity lookups.
Avoids O(N^2) distance checks by bucketing positions into fixed cells.
"""

from typing import List, Tuple, Dict, Set


class SpatialHashGrid:
    def __init__(self, cell_size: int = 64):
        self.cell_size = cell_size
        self.grid: Dict[Tuple[int, int], Set] = {}

    def _hash(self, x: float, y: float) -> Tuple[int, int]:
        return int(x // self.cell_size), int(y // self.cell_size)

    def clear(self) -> None:
        self.grid.clear()

    def insert(self, entity) -> None:
        cell = self._hash(entity.position.x, entity.position.y)
        if cell not in self.grid:
            self.grid[cell] = set()
        self.grid[cell].add(entity)

    def query_radius(self, position, radius: float) -> List:
        min_cell = self._hash(position.x - radius, position.y - radius)
        max_cell = self._hash(position.x + radius, position.y + radius)

        found = []
        r_sq = radius * radius

        for cx in range(min_cell[0], max_cell[0] + 1):
            for cy in range(min_cell[1], max_cell[1] + 1):
                cell = (cx, cy)
                if cell in self.grid:
                    for entity in self.grid[cell]:
                        if position.distance_squared_to(entity.position) <= r_sq:
                            found.append(entity)
        return found
