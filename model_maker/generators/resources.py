"""
Resource File Generator — Item defs, lang entries, spawn egg, loot tables.

Generates all the supporting JSON files needed to make an entity
actually work in-game beyond just the model/texture.
"""

import json


def _to_title(snake: str) -> str:
    return " ".join(word.capitalize() for word in snake.split("_"))


def generate_spawn_egg_item(mod_id: str, entity_name: str) -> dict:
    """Generate spawn egg item definition JSON."""
    return {
        "model": {
            "type": "minecraft:special",
            "base": f"minecraft:spawn_egg",
            "model": {
                "type": "minecraft:spawn_egg"
            }
        }
    }


def generate_spawn_egg_model(mod_id: str, entity_name: str) -> dict:
    """Generate spawn egg item model JSON."""
    return {
        "parent": "minecraft:item/template_spawn_egg"
    }


def generate_loot_table(
    mod_id: str,
    entity_name: str,
    drops: list[dict] = None,
) -> dict:
    """
    Generate entity loot table.

    Args:
        drops: List of drop dicts with keys:
            - item: str (e.g., "minecraft:rotten_flesh")
            - min: int
            - max: int
            - looting_multiplier: float (optional)
    """
    if drops is None:
        drops = [{"item": "minecraft:rotten_flesh", "min": 0, "max": 2, "looting_multiplier": 1.0}]

    pools = []
    for drop in drops:
        entry = {
            "type": "minecraft:item",
            "name": drop["item"],
            "functions": [
                {
                    "function": "minecraft:set_count",
                    "count": {
                        "type": "minecraft:uniform",
                        "min": drop.get("min", 0),
                        "max": drop.get("max", 2),
                    },
                },
            ],
        }

        if drop.get("looting_multiplier"):
            entry["functions"].append({
                "function": "minecraft:looting_enchant",
                "count": {
                    "type": "minecraft:uniform",
                    "min": 0,
                    "max": drop["looting_multiplier"],
                },
            })

        pools.append({
            "rolls": 1,
            "entries": [entry],
            "conditions": [
                {"condition": "minecraft:killed_by_player"}
            ],
        })

    return {
        "type": "minecraft:entity",
        "pools": pools,
    }


def generate_lang_entries(
    mod_id: str,
    entity_name: str,
    display_name: str = None,
) -> dict:
    """Generate lang file entries for the entity."""
    name = display_name or _to_title(entity_name)
    return {
        f"entity.{mod_id}.{entity_name}": name,
        f"item.{mod_id}.{entity_name}_spawn_egg": f"{name} Spawn Egg",
    }


def generate_entity_tags(mod_id: str, entity_name: str) -> dict:
    """Generate entity type tags (e.g., for fall damage immunity, etc.)."""
    return {
        "values": [
            f"{mod_id}:{entity_name}"
        ]
    }


class ResourceManifest:
    """Tracks all generated resource files and their target paths."""

    def __init__(self, mod_id: str, entity_name: str):
        self.mod_id = mod_id
        self.entity_name = entity_name
        self.files: dict[str, str] = {}  # path -> content

    def add(self, path: str, content: str):
        self.files[path] = content

    def add_json(self, path: str, data: dict):
        self.files[path] = json.dumps(data, indent=2)

    def generate_all(
        self,
        geo_json: dict,
        animation_json: dict,
        display_name: str = None,
        drops: list[dict] = None,
    ):
        """Generate the complete set of resource files."""
        mod = self.mod_id
        name = self.entity_name

        # Model
        self.add_json(
            f"assets/{mod}/geo/{name}.geo.json",
            geo_json,
        )

        # Animation
        self.add_json(
            f"assets/{mod}/animations/{name}.animation.json",
            animation_json,
        )

        # Spawn egg item definition
        self.add_json(
            f"assets/{mod}/items/{name}_spawn_egg.json",
            generate_spawn_egg_item(mod, name),
        )

        # Spawn egg model
        self.add_json(
            f"assets/{mod}/models/item/{name}_spawn_egg.json",
            generate_spawn_egg_model(mod, name),
        )

        # Loot table
        self.add_json(
            f"data/{mod}/loot_table/entities/{name}.json",
            generate_loot_table(mod, name, drops),
        )

        # Lang entries (these need to be MERGED into existing en_us.json)
        self.add_json(
            f"_lang_entries/{name}.json",
            generate_lang_entries(mod, name, display_name),
        )

        return self.files

    def summary(self) -> str:
        """Human-readable summary of all generated files."""
        lines = [f"Resource Manifest for {self.mod_id}:{self.entity_name}", "=" * 50]
        for path in sorted(self.files.keys()):
            size = len(self.files[path])
            lines.append(f"  {path} ({size} bytes)")
        return "\n".join(lines)
