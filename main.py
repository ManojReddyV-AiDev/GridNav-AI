"""
main.py
Abyss-OS: Procedural Roguelike Architecture.
Integrates Cellular Automata generation, A* Pathfinding, Spatial Hashing, and FSM Agents.
"""

import sys
import time
import pygame
from core.pathfinding import AStarGrid
from core.spatial_hash import SpatialHashGrid
from core.agent import Agent, AgentState
from core.map_generator import ProceduralMap
from core.ecs import EntityFactory

# Configuration
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720
CELL_SIZE = 16  # Smaller cells for higher resolution caves
GRID_W = SCREEN_WIDTH // CELL_SIZE
GRID_H = SCREEN_HEIGHT // CELL_SIZE

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Abyss-OS | Procedural Engine & AI Simulation")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Menlo, Consolas, Monaco", 13)
    
    # Initialize Core Systems
    db_factory = EntityFactory()
    spatial_hash = SpatialHashGrid(cell_size=64)
    astar = AStarGrid(GRID_W, GRID_H, CELL_SIZE)
    proc_map = ProceduralMap(GRID_W, GRID_H, fill_prob=0.42)

    def generate_new_level():
        """Generates a new procedural cave and resets AI."""
        proc_map.generate(smoothing_passes=5)
        astar.obstacles = proc_map.get_obstacle_set()
        
        # Spawn Player
        px, py = proc_map.get_random_empty_space()
        player_pos = pygame.math.Vector2((px + 0.5) * CELL_SIZE, (py + 0.5) * CELL_SIZE)
        
        # Spawn Agents using Data-Driven ECS Stats
        new_agents = []
        for _ in range(8):  # 8 procedural enemies
            ex, ey = proc_map.get_random_empty_space()
            ag = Agent((ex + 0.5) * CELL_SIZE, (ey + 0.5) * CELL_SIZE, CELL_SIZE)
            
            # Inject stats from decoupled JSON database
            ag_stats = db_factory.create_stats("drone_enemy")
            ag.health = ag_stats.health
            ag.patrol_speed = ag_stats.base_speed * 0.5
            ag.pursuit_speed = ag_stats.base_speed
            
            new_agents.append(ag)
            
        return player_pos, new_agents

    # Generate Initial World
    player_pos, agents = generate_new_level()
    running = True
    show_debug = True

    while running:
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_g:
                    # [G] Generates a completely new procedural world instantly
                    player_pos, agents = generate_new_level()
                elif event.key == pygame.K_SPACE:
                    show_debug = not show_debug
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 3:  # Right Click: Move Player
                    player_pos = pygame.math.Vector2(event.pos)

        # Update Pipeline
        t0 = time.perf_counter()
        spatial_hash.clear()
        for ag in agents:
            spatial_hash.insert(ag)

        for ag in agents:
            ag.update(dt, player_pos, astar, astar)
        loop_ms = (time.perf_counter() - t0) * 1000.0

        # Rendering
        screen.fill((15, 18, 22))

        # Render Procedural Cave Walls
        for ox, oy in astar.obstacles:
            r = pygame.Rect(ox * CELL_SIZE, oy * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, (45, 55, 66), r)

        # Render Entities
        pygame.draw.circle(screen, (80, 240, 150), (int(player_pos.x), int(player_pos.y)), 6)
        
        for ag in agents:
            ag.draw(screen, show_debug)

        # Telemetry HUD
        hud = pygame.Surface((340, 110))
        hud.set_alpha(220)
        hud.fill((10, 12, 16))
        screen.blit(hud, (10, 10))

        lines = [
            f"ABYSS-OS PROCEDURAL ENGINE",
            f"FPS: {int(clock.get_fps())} | Sim Step: {loop_ms:.2f} ms",
            f"Active AI Agents: {len(agents)}",
            f"Right-Click: Move Player | [Space]: Debug",
            f"[G]: Generate New Cave System"
        ]
        
        y_pos = 15
        for i, text in enumerate(lines):
            col = (255, 200, 50) if i == 0 else (200, 220, 240)
            screen.blit(font.render(text, True, col), (20, y_pos))
            y_pos += 18

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
