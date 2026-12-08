# Abyss-OS: Procedural Roguelike Architecture

A vertical slice of a data-driven 2D game engine built in Python and NumPy. This project demonstrates enterprise-level systems architecture applied to game development, featuring procedural level generation, decoupled entity data, and highly optimized multi-agent AI.

## Core Architectural Pillars

### 1. Procedural Generation (Cellular Automata)
- Uses NumPy matrix operations to generate organic, non-linear cave systems.
- Applies Conway-style cellular automata smoothing passes over randomized noise thresholds to carve out navigable environments in milliseconds.

### 2. Data-Driven Entity Component System (ECS)
- Decouples game logic from raw entity data.
- Agent stats (health, speed, detection radius) are hydrated at runtime from a simulated JSON backend payload, mirroring how live-service multiplayer games balance economies dynamically without code redeployments.

### 3. Hierarchical Finite State Machine (HFSM) & Sensory AI
- Agents operate autonomously through 4 distinct states: `PATROL`, `ALERT`, `PURSUIT`, and `FLEE`.
- **Sensory Perception:** Implements Field-of-View (FOV) cone math via vector dot products, combined with raycast step-checking to ensure walls properly occlude agent vision.

### 4. High-Performance Pathfinding & Spatial Hashing
- **A* Search Algorithm:** Uses an Octile distance heuristic for accurate 8-way diagonal movement, equipped with corner-cutting prevention.
- **Spatial Hash Grid:** Replaces O(N^2) pairwise distance checks with O(1) cell bucket lookups, keeping the simulation update step under 0.2 ms for dozens of entities.

## Controls
- [G]: Generate a completely new procedural cave system instantly.
- Right-Click: Reposition the player target.
- [Space]: Toggle developer debug overlay (vision cones, path vectors, spatial grids).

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