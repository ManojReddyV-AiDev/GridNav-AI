"""
pathfinding.py
Grid-based A* search implementation.
Supports 8-directional movement with diagonal corner-cutting checks.
"""

import heapq
import math
from typing import List, Tuple, Dict, Optional, Set


class Node:
    __slots__ = ('x', 'y', 'g_cost', 'h_cost', 'f_cost', 'parent')

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.g_cost: float = float('inf')
        self.h_cost: float = 0.0
        self.f_cost: float = float('inf')
        self.parent: Optional['Node'] = None

    def __lt__(self, other: 'Node') -> bool:
        return self.f_cost < other.f_cost


class AStarGrid:
    # Directions: (dx, dy, step_cost)
    DIRECTIONS = [
        (0, -1, 1.0),    # Up
        (1, 0, 1.0),     # Right
        (0, 1, 1.0),     # Down
        (-1, 0, 1.0),    # Left
        (1, -1, 1.414),  # Up-Right
        (1, 1, 1.414),   # Down-Right
        (-1, 1, 1.414),  # Down-Left
        (-1, -1, 1.414)  # Up-Left
    ]

    def __init__(self, width: int, height: int, cell_size: int):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.obstacles: Set[Tuple[int, int]] = set()

    def is_walkable(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height and (x, y) not in self.obstacles

    def heuristic(self, a: Tuple[int, int], b: Tuple[int, int]) -> float:
        # Octile distance: matches diagonal step costs (sqrt(2) approx 1.414)
        dx = abs(a[0] - b[0])
        dy = abs(a[1] - b[1])
        return (dx + dy) + (1.414 - 2.0) * min(dx, dy)

    def find_path(self, start: Tuple[int, int], goal: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
        if not self.is_walkable(start[0], start[1]) or not self.is_walkable(goal[0], goal[1]):
            return None

        open_set: List[Tuple[float, Node]] = []
        nodes: Dict[Tuple[int, int], Node] = {}

        start_node = Node(start[0], start[1])
        start_node.g_cost = 0.0
        start_node.h_cost = self.heuristic(start, goal)
        start_node.f_cost = start_node.h_cost
        nodes[start] = start_node

        heapq.heappush(open_set, (start_node.f_cost, start_node))
        closed_set: Set[Tuple[int, int]] = set()

        while open_set:
            _, current = heapq.heappop(open_set)
            current_pos = (current.x, current.y)

            if current_pos in closed_set:
                continue

            if current_pos == goal:
                # Reconstruct path back to start
                path = []
                curr = current
                while curr:
                    path.append((curr.x, curr.y))
                    curr = curr.parent
                return path[::-1]

            closed_set.add(current_pos)

            for dx, dy, cost in self.DIRECTIONS:
                nx, ny = current.x + dx, current.y + dy
                neighbor_pos = (nx, ny)

                if not self.is_walkable(nx, ny) or neighbor_pos in closed_set:
                    continue

                # Prevent cutting through diagonal wall corners
                if dx != 0 and dy != 0:
                    if not self.is_walkable(current.x + dx, current.y) or not self.is_walkable(current.x, current.y + dy):
                        continue

                tentative_g = current.g_cost + cost

                if neighbor_pos not in nodes:
                    neighbor_node = Node(nx, ny)
                    nodes[neighbor_pos] = neighbor_node
                else:
                    neighbor_node = nodes[neighbor_pos]

                if tentative_g < neighbor_node.g_cost:
                    neighbor_node.parent = current
                    neighbor_node.g_cost = tentative_g
                    neighbor_node.h_cost = self.heuristic(neighbor_pos, goal)
                    neighbor_node.f_cost = tentative_g + neighbor_node.h_cost
                    heapq.heappush(open_set, (neighbor_node.f_cost, neighbor_node))

        return None
