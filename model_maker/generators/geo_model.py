"""
GeckoLib .geo.json Model Generator (Java / NeoForge)

Produces JSON geometry for GeckoLib 4.x on NeoForge: bone hierarchy, cubes, and UV mapping.
The schema matches the widely used box-model JSON format (Bedrock addon docs describe the same fields).

Reference for shared JSON fields:
  https://wiki.bedrock.dev/guide/format-version.html
  format_version: "1.12.0"

─── GEOMETRY RULES ───────────────────────────────────────────────

1. ANTI-CLIPPING: Bones/cubes added to an entity MUST NOT intersect
   the body or any other existing geometry unless explicitly intended
   (e.g. overlay cubes with inflate). When placing appendages:
     - Cube origins must start AT or BEYOND the surface they attach to,
       never inside the parent volume.
     - For back-mounted appendages: the body back face is at z = body_origin.z + body_depth.
       Cube origins must have z >= that value.
     - For rotated bones: verify the rest pose doesn't clip by checking
       that the un-rotated cube sits outside the parent, then confirm
       the rotation direction moves it FURTHER away, not into the body.
     - Rotation sign convention (this JSON / entity models): NEGATIVE X rotation tilts
       the +Y end of a bone BACKWARD (toward +Z). POSITIVE X rotation
       tilts +Y FORWARD (toward -Z). This is critical for back-mounted
       appendages — they need NEGATIVE X rotation on upper segments.

2. SURFACE ATTACHMENT: When a bone attaches to a body surface:
     - Pivot should be ON the surface (not inside the body volume)
     - Cube origin z should equal the surface z coordinate
     - Child bones inherit parent rotation, so lower segments need
       counter-rotation to achieve the desired pose

3. DIRECTIONAL AWARENESS: Before placing any accessory or appendage,
   reason about which direction it should face in real life, then map
   to the Minecraft entity axis convention (Java-style, +Z back):
     -Z = FORWARD (entity facing direction, where the nose points)
     +Z = BACKWARD (behind the entity)
   Common placements:
     - Backpack/cape/wings → positive Z (back face of body)
     - Necklace/front armor → negative Z (front face of body)
     - Shoulder gear → top of body, offset on X axis
     - Head gear → above head top face on Y axis
     - Hand-held → parented to arm bone
   Always verify: "where does this go in real life?" before choosing Z.

4. RESEARCH-FIRST: Before generating any item, accessory, or feature,
   the AI MUST look up an authoritative visual reference to verify:
     - Exact proportions and shape (not guessed from memory)
     - Color palette with specific values
     - Face/detail placement at pixel level
     - Orientation (horizontal arms vs vertical, facing direction)
   Never generate geometry or textures based on assumptions alone.
   The totem-of-undying incident: AI generated vertical 1×3×1 stub wings
   and green-bar eyes because it didn't reference the actual texture.
   Real totem has horizontal 3×2×1 arms and distinct emerald pixel eyes.
"""

import json
from ..knowledge.humanoid import EntityArchetype, BoneSpec, CubeSpec


def _bone_to_json(bone: BoneSpec) -> dict:
    """Convert a BoneSpec to GeckoLib / box-model geometry JSON."""
    result = {
        "name": bone.name,
        "pivot": list(bone.pivot),
    }

    if bone.parent:
        result["parent"] = bone.parent

    if bone.rotation != (0, 0, 0):
        result["rotation"] = list(bone.rotation)

    if bone.cubes:
        result["cubes"] = []
        for cube in bone.cubes:
            cube_json = {
                "origin": list(cube.origin),
                "size": list(cube.size),
                "uv": list(cube.uv),
            }
            if cube.inflate != 0:
                cube_json["inflate"] = cube.inflate
            if cube.mirror:
                cube_json["mirror"] = True
            result["cubes"].append(cube_json)

    return result


def generate_geo_json(
    archetype: EntityArchetype,
    mod_id: str,
    entity_name: str,
) -> dict:
    """
    Generate a complete .geo.json model file.

    Args:
        archetype: Entity archetype with bone/UV specs
        mod_id: Minecraft mod ID (e.g., "kingdom20")
        entity_name: Entity name in snake_case (e.g., "dark_knight")

    Returns:
        Dict representing the complete .geo.json structure
    """
    identifier = f"geometry.{mod_id}.{entity_name}"

    geo = {
        "format_version": "1.12.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": identifier,
                    "texture_width": archetype.texture_width,
                    "texture_height": archetype.texture_height,
                    "visible_bounds_width": archetype.visible_bounds_width,
                    "visible_bounds_height": archetype.visible_bounds_height,
                    "visible_bounds_offset": list(archetype.visible_bounds_offset),
                },
                "bones": [
                    _bone_to_json(bone)
                    for bone in archetype.bones
                ],
            }
        ],
    }

    return geo


def geo_to_string(geo: dict, indent: int = 2) -> str:
    """Serialize geo.json to a formatted string."""
    return json.dumps(geo, indent=indent)


def generate_animation_json(
    mod_id: str,
    entity_name: str,
    include_walk: bool = True,
    include_idle: bool = True,
    include_attack: bool = True,
) -> dict:
    """
    Generate a basic .animation.json file with standard humanoid animations.

    These are simple placeholder animations — proper animations should be
    made in Blockbench, but these work as functional defaults.
    """
    animations = {}

    anim_prefix = f"animation.{mod_id}.{entity_name}"

    if include_idle:
        animations[f"{anim_prefix}.idle"] = {
            "loop": True,
            "animation_length": 2.0,
            "bones": {
                "head": {
                    "rotation": {
                        "0.0": [0, 0, 0],
                        "1.0": [2.5, 0, 0],
                        "2.0": [0, 0, 0],
                    }
                },
                "right_arm": {
                    "rotation": {
                        "0.0": [0, 0, 0],
                        "1.0": [-2, 0, -1],
                        "2.0": [0, 0, 0],
                    }
                },
                "left_arm": {
                    "rotation": {
                        "0.0": [0, 0, 0],
                        "1.0": [-2, 0, 1],
                        "2.0": [0, 0, 0],
                    }
                },
            },
        }

    if include_walk:
        animations[f"{anim_prefix}.walk"] = {
            "loop": True,
            "animation_length": 1.0,
            "bones": {
                "right_arm": {
                    "rotation": {
                        "0.0": [25, 0, 0],
                        "0.5": [-25, 0, 0],
                        "1.0": [25, 0, 0],
                    }
                },
                "left_arm": {
                    "rotation": {
                        "0.0": [-25, 0, 0],
                        "0.5": [25, 0, 0],
                        "1.0": [-25, 0, 0],
                    }
                },
                "right_leg": {
                    "rotation": {
                        "0.0": [-30, 0, 0],
                        "0.5": [30, 0, 0],
                        "1.0": [-30, 0, 0],
                    }
                },
                "left_leg": {
                    "rotation": {
                        "0.0": [30, 0, 0],
                        "0.5": [-30, 0, 0],
                        "1.0": [30, 0, 0],
                    }
                },
            },
        }

    if include_attack:
        animations[f"{anim_prefix}.attack"] = {
            "loop": False,
            "animation_length": 0.5,
            "bones": {
                "right_arm": {
                    "rotation": {
                        "0.0": [0, 0, 0],
                        "0.15": [-90, -20, 0],
                        "0.35": [10, 0, 0],
                        "0.5": [0, 0, 0],
                    }
                },
                "body": {
                    "rotation": {
                        "0.0": [0, 0, 0],
                        "0.15": [0, -15, 0],
                        "0.35": [0, 5, 0],
                        "0.5": [0, 0, 0],
                    }
                },
            },
        }

    return {
        "format_version": "1.8.0",
        "animations": animations,
    }
