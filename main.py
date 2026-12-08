"""
main.py
Interactive simulation entry point for GridNav-AI.
Demonstrates real-time A* pathfinding, FSM behavior, and spatial partitioning.
"""

import sys
import time
import pygame
from core.pathfinding import AStarGrid
from core.spatial_hash import SpatialHashGrid
from core.agent import Agent, AgentState

# Window and Grid setup
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720
CELL_SIZE = 32
GRID_W = SCREEN_WIDTH // CELL_SIZE
GRID_H = SCREEN_HEIGHT // CELL_SIZE


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("GridNav-AI | Autonomous Entity Simulation")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Menlo, Consolas, Monaco", 13)
    header_font = pygame.font.SysFont("Menlo, Consolas, Monaco", 15, bold=True)

    grid = AStarGrid(GRID_W, GRID_H, CELL_SIZE)
    spatial_hash = SpatialHashGrid(cell_size=64)

    # Initial target/player position
    player_pos = pygame.math.Vector2(SCREEN_WIDTH - 180, SCREEN_HEIGHT // 2)

    # Pre-load some sensible default obstacles to form corridors
    for y in range(4, 18):
        grid.obstacles.add((14, y))
        grid.obstacles.add((26, GRID_H - y))

    # Spawn 3 autonomous agents with preset patrol routes
    agents: list[Agent] = []
    spawn_coords = [(3, 4), (3, 11), (3, 17)]
    for sx, sy in spawn_coords:
        ag = Agent((sx + 0.5) * CELL_SIZE, (sy + 0.5) * CELL_SIZE, CELL_SIZE)
        ag.patrol_points = [
            (sx, sy),
            (sx + 8, sy),
            (sx + 8, min(GRID_H - 2, sy + 4)),
            (sx, min(GRID_H - 2, sy + 4))
        ]
        agents.append(ag)

    running = True
    show_debug = True
    drawing_walls = False
    erasing_walls = False

    while running:
        dt = clock.tick(60) / 1000.0  # Cap at 60 FPS

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    show_debug = not show_debug
                elif event.key == pygame.K_c:
                    grid.obstacles.clear()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:   # Left click: paint walls
                    drawing_walls = True
                elif event.button == 3: # Right click: set player destination
                    player_pos = pygame.math.Vector2(event.pos)
                elif event.button == 2: # Middle click: erase walls
                    erasing_walls = True
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    drawing_walls = False
                elif event.button == 2:
                    erasing_walls = False

        # Continuous drag-to-paint walls
        mx, my = pygame.mouse.get_pos()
        gx, gy = mx // CELL_SIZE, my // CELL_SIZE
        if drawing_walls and (0 <= gx < GRID_W and 0 <= gy < GRID_H):
            grid.obstacles.add((gx, gy))
        if erasing_walls and (gx, gy) in grid.obstacles:
            grid.obstacles.remove((gx, gy))

        # Performance timing for update loop
        t0 = time.perf_counter()
        spatial_hash.clear()
        for ag in agents:
            spatial_hash.insert(ag)

        for ag in agents:
            ag.update(dt, player_pos, grid, grid)
        loop_ms = (time.perf_counter() - t0) * 1000.0

        # --- RENDERING ---
        screen.fill((22, 26, 33))

        # Subtle background grid lines
        if show_debug:
            for x in range(0, SCREEN_WIDTH, CELL_SIZE):
                pygame.draw.line(screen, (32, 38, 48), (x, 0), (x, SCREEN_HEIGHT))
            for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
                pygame.draw.line(screen, (32, 38, 48), (0, y), (SCREEN_WIDTH, y))

        # Render static walls
        for ox, oy in grid.obstacles:
            r = pygame.Rect(ox * CELL_SIZE, oy * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, (60, 72, 88), r)
            pygame.draw.rect(screen, (40, 48, 60), r, 1)

        # Render player target marker
        pygame.draw.circle(screen, (235, 75, 75), (int(player_pos.x), int(player_pos.y)), 9)
        pygame.draw.circle(screen, (255, 255, 255), (int(player_pos.x), int(player_pos.y)), 3)

        # Render agents and their debug visuals
        for ag in agents:
            ag.draw(screen, show_debug)

        # HUD Panel (Telemetry & Controls)
        hud = pygame.Surface((360, 145))
        hud.set_alpha(220)
        hud.fill((12, 14, 18))
        screen.blit(hud, (15, 15))

        fps = int(clock.get_fps())
        lines = [
            ("GRIDNAV-AI TELEMETRY", (245, 190, 45), True),
            (f"Frame Rate: {fps} FPS  |  Sim Step: {loop_ms:.2f} ms", (210, 225, 240), False),
            (f"Agents: {len(agents)}  |  Static Cells: {len(grid.obstacles)}", (210, 225, 240), False),
            ("Left-Click: Draw Wall  |  Right-Click: Move Target", (150, 165, 180), False),
            ("Middle-Click: Erase    |  [Space]: Debug Overlay", (150, 165, 180), False),
            ("States: Green=Patrol, Yellow=Alert, Red=Pursuit", (110, 215, 130), False)
        ]

        y_pos = 22
        for text, col, is_bold in lines:
            rendered = (header_font if is_bold else font).render(text, True, col)
            screen.blit(rendered, (25, y_pos))
            y_pos += 19

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
