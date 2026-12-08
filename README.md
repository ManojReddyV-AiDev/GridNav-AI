# GridNav-AI

A 2D simulation built with Python and Pygame to experiment with multi-agent pathfinding, sensory perception, and state machines in real time.

The goal was to implement a clean, decoupled architecture for autonomous agents navigating around dynamic obstacles without relying on heavy third-party game engines.

## Features

- Grid-based A* Pathfinding:
  - 8-directional movement.
  - Uses an Octile distance heuristic so diagonal steps reflect Euclidean costs (1.414 vs 1.0).
  - Built-in corner-cutting checks to prevent agents from clipping through diagonal wall corners.
  - Min-heap priority queue (heapq) for node evaluation.

- Agent State Machine (FSM):
  - PATROL: Follows cyclic waypoints at normal movement speed.
  - ALERT: Triggered when an agent loses sight of the target; searches the last known area before returning to patrol.
  - PURSUIT: Continuously recalculates paths toward the target location while visual contact is maintained.
  - FLEE: Reverses heading and retreats if health drops below a low threshold.

- Sensory Perception (Line of Sight):
  - Field-of-View (FOV) cone calculation using vector dot products against current heading.
  - Raycast step-checking along the view vector to detect wall occlusion.

- Spatial Hash Grid:
  - Replaces pairwise O(N^2) distance checks with an O(1) cell lookup table for local radius queries.
  - Keeps the update step under 0.1 ms on modern hardware.

## Controls

- Left Mouse Button (Click & Drag): Place walls / obstacles.
- Right Mouse Button: Reposition the target / player.
- Middle Mouse Button (Click & Drag): Erase walls.
- [Space]: Toggle debug overlay (vision cones, path vectors, grid lines).
- [C]: Clear all placed walls.

## Setup & Running

1. Clone the repository:
   git clone https://github.com/<your-username>/GridNav-AI.git
   cd GridNav-AI

2. Set up virtual environment and install dependencies:
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

3. Launch simulation:
   python3 main.py

## Project Structure

GridNav-AI/
|-- core/
|   |-- __init__.py
|   |-- agent.py         # Agent FSM, movement, and raycast vision logic
|   |-- pathfinding.py   # A* search, node structures, and grid validation
|   `-- spatial_hash.py  # Spatial partitioning for entity lookups
|-- main.py              # Pygame loop, input handling, and debug rendering
|-- requirements.txt
`-- README.md

## Engineering Notes

- Why Spatial Hashing over Quadtrees? For a fixed-resolution 2D viewport with relatively uniform entity distributions, a spatial hash table avoids tree rebalancing overhead while keeping query complexity near O(1).
- Path Smoothing: The current implementation traverses exact cell centers. A logical next step is adding string-pulling (funnel algorithm) to smooth out path zig-zags across open spaces.