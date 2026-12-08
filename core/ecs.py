"""
ecs.py
A lightweight Data-Driven Entity Component System (ECS).
Demonstrates decoupling of raw game data (JSON) from logic (Python classes),
a standard architecture in commercial multiplayer game development.
"""
import json
from dataclasses import dataclass

# Simulated JSON payload from a Cloud Database or Game Balance Sheet
MOCK_DATABASE_JSON = """
{
    "entities": {
        "player": {"health": 100, "speed": 180.0, "attack_power": 25},
        "drone_enemy": {"health": 40, "speed": 140.0, "attack_power": 10},
        "tank_enemy": {"health": 150, "speed": 70.0, "attack_power": 40}
    }
}
"""

@dataclass
class StatsComponent:
    health: float
    max_health: float
    base_speed: float
    attack_power: float

class EntityFactory:
    def __init__(self):
        # Load balancing data into memory
        self.database = json.loads(MOCK_DATABASE_JSON)["entities"]

    def create_stats(self, entity_type: str) -> StatsComponent:
        """Hydrates a component using data decoupled from the codebase."""
        if entity_type not in self.database:
            raise ValueError(f"Entity type '{entity_type}' missing from database.")
        
        data = self.database[entity_type]
        return StatsComponent(
            health=data["health"],
            max_health=data["health"],
            base_speed=data["speed"],
            attack_power=data["attack_power"]
        )
