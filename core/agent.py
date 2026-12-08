"""
agent.py
Autonomous agent implementation with FSM states (Patrol, Alert, Pursuit, Flee)
and field-of-view raycast perception.
"""

import math
import pygame
from enum import Enum, auto
from typing import List, Tuple, Optional


class AgentState(Enum):
    PATROL = auto()
    ALERT = auto()
    PURSUIT = auto()
    FLEE = auto()


class Agent:
    def __init__(self, x: float, y: float, cell_size: int, color=(80, 220, 100)):
        self.position = pygame.math.Vector2(x, y)
        self.velocity = pygame.math.Vector2(0, 0)
        self.heading = pygame.math.Vector2(1, 0)
        self.cell_size = cell_size
        self.color = color

        # Movement speeds (pixels/sec)
        self.patrol_speed = 95.0
        self.pursuit_speed = 160.0
        self.current_speed = self.patrol_speed

        # Sensory / FOV settings
        self.vision_range = 210.0
        self.fov_deg = 85.0

        # State & Pathfinding
        self.state = AgentState.PATROL
        self.patrol_points: List[Tuple[int, int]] = []
        self.patrol_idx: int = 0
        self.path: List[Tuple[int, int]] = []
        self.alert_timer: float = 0.0
        self.health: float = 100.0

    def has_line_of_sight(self, target_pos: pygame.math.Vector2, grid) -> bool:
        diff = target_pos - self.position
        dist = diff.length()

        if dist > self.vision_range or dist < 1.0:
            return False

        dir_vec = diff.normalize()

        # Angle check against current forward vector
        dot = max(-1.0, min(1.0, self.heading.dot(dir_vec)))
        angle = math.degrees(math.acos(dot))
        if angle > (self.fov_deg / 2.0):
            return False

        # Raycast check along the line of sight for wall collisions
        step_size = self.cell_size * 0.4
        num_steps = int(dist / step_size)

        for i in range(1, num_steps):
            sample_pt = self.position + dir_vec * (i * step_size)
            cell_x = int(sample_pt.x // self.cell_size)
            cell_y = int(sample_pt.y // self.cell_size)

            if not grid.is_walkable(cell_x, cell_y):
                return False  # Blocked by obstacle

        return True

    def update(self, dt: float, target_pos: pygame.math.Vector2, grid, astar) -> None:
        curr_cell = (int(self.position.x // self.cell_size), int(self.position.y // self.cell_size))
        target_cell = (int(target_pos.x // self.cell_size), int(target_pos.y // self.cell_size))

        can_see = self.has_line_of_sight(target_pos, grid)

        # State transitions
        if self.health < 25.0:
            self.state = AgentState.FLEE
        elif can_see:
            self.state = AgentState.PURSUIT
            self.alert_timer = 2.5  # Keep alert active for 2.5s after losing visual
        elif self.alert_timer > 0:
            self.state = AgentState.ALERT
            self.alert_timer -= dt
        else:
            self.state = AgentState.PATROL

        # Execute behavior based on current state
        if self.state == AgentState.PURSUIT:
            self.current_speed = self.pursuit_speed
            # Recalculate path towards player target if destination changed
            if not self.path or self.path[-1] != target_cell:
                new_path = astar.find_path(curr_cell, target_cell)
                if new_path and len(new_path) > 1:
                    self.path = new_path[1:]

        elif self.state == AgentState.ALERT:
            self.current_speed = self.patrol_speed * 0.7

        elif self.state == AgentState.PATROL:
            self.current_speed = self.patrol_speed
            if not self.path and self.patrol_points:
                target_pt = self.patrol_points[self.patrol_idx]
                if curr_cell == target_pt:
                    self.patrol_idx = (self.patrol_idx + 1) % len(self.patrol_points)
                    target_pt = self.patrol_points[self.patrol_idx]

                new_path = astar.find_path(curr_cell, target_pt)
                if new_path and len(new_path) > 1:
                    self.path = new_path[1:]

        # Move along current path nodes
        if self.path:
            next_cell = self.path[0]
            target_pixel = pygame.math.Vector2(
                (next_cell[0] + 0.5) * self.cell_size,
                (next_cell[1] + 0.5) * self.cell_size
            )
            to_next = target_pixel - self.position

            if to_next.length() < 4.0:
                self.path.pop(0)
            else:
                self.velocity = to_next.normalize() * self.current_speed
                self.position += self.velocity * dt
                self.heading = self.velocity.normalize()

    def draw(self, surface: pygame.Surface, show_debug: bool = True) -> None:
        # Draw path line
        if show_debug and len(self.path) > 0:
            pts = [(int((p[0] + 0.5) * self.cell_size), int((p[1] + 0.5) * self.cell_size)) for p in self.path]
            pts.insert(0, (int(self.position.x), int(self.position.y)))
            pygame.draw.lines(surface, (245, 190, 45), False, pts, 2)

        # Draw vision cone
        if show_debug:
            center_angle = math.atan2(self.heading.y, self.heading.x)
            half_fov = math.radians(self.fov_deg / 2.0)

            left_dir = pygame.math.Vector2(math.cos(center_angle - half_fov), math.sin(center_angle - half_fov))
            right_dir = pygame.math.Vector2(math.cos(center_angle + half_fov), math.sin(center_angle + half_fov))

            cone_color = (255, 60, 60, 40) if self.state == AgentState.PURSUIT else (60, 200, 255, 30)
            cone_surface = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)

            p1 = (self.position.x, self.position.y)
            p2 = (self.position.x + left_dir.x * self.vision_range, self.position.y + left_dir.y * self.vision_range)
            p3 = (self.position.x + right_dir.x * self.vision_range, self.position.y + right_dir.y * self.vision_range)

            pygame.draw.polygon(cone_surface, cone_color, [p1, p2, p3])
            surface.blit(cone_surface, (0, 0))

        # Pick color by state
        state_palette = {
            AgentState.PATROL: (80, 220, 100),   # Green
            AgentState.ALERT: (255, 200, 50),    # Yellow
            AgentState.PURSUIT: (255, 60, 60),   # Red
            AgentState.FLEE: (200, 80, 255)      # Purple
        }
        body_color = state_palette.get(self.state, self.color)

        # Draw oriented triangle representing agent
        tip = self.position + self.heading * 13.0
        left_wing = self.position + self.heading.rotate(140) * 9.0
        right_wing = self.position + self.heading.rotate(-140) * 9.0

        pygame.draw.polygon(surface, body_color, [(tip.x, tip.y), (left_wing.x, left_wing.y), (right_wing.x, right_wing.y)])
        pygame.draw.circle(surface, (15, 15, 15), (int(self.position.x), int(self.position.y)), 3)
