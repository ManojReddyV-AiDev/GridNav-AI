"""
map_generator.py
Procedural Cave Generation using Cellular Automata and NumPy.
Generates organic, non-linear environments for agents to navigate.
"""
import numpy as np
import random
from typing import Set, Tuple

class ProceduralMap:
    def __init__(self, width: int, height: int, fill_prob: float = 0.45):
        self.width = width
        self.height = height
        self.fill_prob = fill_prob
        # 0 = Floor, 1 = Wall
        self.grid = np.zeros((width, height), dtype=int)

    def generate(self, smoothing_passes: int = 5) -> None:
        """Runs the full procedural generation pipeline."""
        self._generate_noise()
        for _ in range(smoothing_passes):
            self._smooth_grid()

    def _generate_noise(self) -> None:
        """Fills the grid with random noise, ensuring solid borders."""
        for x in range(self.width):
            for y in range(self.height):
                if x == 0 or x == self.width - 1 or y == 0 or y == self.height - 1:
                    self.grid[x, y] = 1  # Map boundaries are always walls
                else:
                    self.grid[x, y] = 1 if random.random() < self.fill_prob else 0

    def _smooth_grid(self) -> None:
        """Applies cellular automata rules to carve organic cave shapes."""
        new_grid = np.copy(self.grid)
        for x in range(1, self.width - 1):
            for y in range(1, self.height - 1):
                neighbor_walls = self._get_surrounding_walls(x, y)
                # Cellular Automata Rule: 
                # If surrounded by many walls, become a wall. If open, become floor.
                if neighbor_walls > 4:
                    new_grid[x, y] = 1
                elif neighbor_walls < 4:
                    new_grid[x, y] = 0
        self.grid = new_grid

    def _get_surrounding_walls(self, grid_x: int, grid_y: int) -> int:
        """Uses NumPy slicing to efficiently count adjacent walls (Moore neighborhood)."""
        neighborhood = self.grid[grid_x - 1 : grid_x + 2, grid_y - 1 : grid_y + 2]
        return np.sum(neighborhood) - self.grid[grid_x, grid_y]

    def get_obstacle_set(self) -> Set[Tuple[int, int]]:
        """Exports the NumPy matrix to a coordinate set for the A* pathfinder."""
        obstacles = set()
        for x in range(self.width):
            for y in range(self.height):
                if self.grid[x, y] == 1:
                    obstacles.add((x, y))
        return obstacles

    def get_random_empty_space(self) -> Tuple[int, int]:
        """Finds a valid spawn location for entities."""
        while True:
            x = random.randint(1, self.width - 2)
            y = random.randint(1, self.height - 2)
            if self.grid[x, y] == 0:
                return (x, y)
