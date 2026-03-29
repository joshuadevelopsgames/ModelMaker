"""
Entity type registry — maps archetype names to their specs.
Extensible: add quadruped.py, flying.py, etc. and register here.
"""

from .humanoid import HUMANOID_ARCHETYPES, EntityArchetype

# Master registry of all archetypes
ALL_ARCHETYPES: dict[str, EntityArchetype] = {}

# Register humanoids
ALL_ARCHETYPES.update(HUMANOID_ARCHETYPES)

# Register vanilla mob archetypes
from .mobs import MOB_ARCHETYPES
ALL_ARCHETYPES.update(MOB_ARCHETYPES)

# Future: register quadrupeds, flying, aquatic, etc.
# from .quadruped import QUADRUPED_ARCHETYPES
# ALL_ARCHETYPES.update(QUADRUPED_ARCHETYPES)


def get_archetype(name: str) -> EntityArchetype:
    """Get an archetype by name, or raise KeyError."""
    if name not in ALL_ARCHETYPES:
        available = ", ".join(ALL_ARCHETYPES.keys())
        raise KeyError(f"Unknown archetype '{name}'. Available: {available}")
    return ALL_ARCHETYPES[name]


def list_archetypes() -> list[str]:
    """List all available archetype names."""
    return list(ALL_ARCHETYPES.keys())
