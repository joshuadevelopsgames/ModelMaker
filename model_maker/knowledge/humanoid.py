"""
Humanoid entity archetype — UV layout, bone hierarchy, and model specs.

Minecraft's box UV system works like this:
- Each cube is "unwrapped" into a cross-shaped pattern on the texture
- The UV origin (uv field in geo.json) is the TOP-LEFT corner of that cross
- From that origin, faces are laid out as:

    [   TOP   ]
    [LEFT][FRONT][RIGHT][BACK]
    [ BOTTOM  ]

For a cube of size (W, H, D):
- Top face:    offset (D, 0),       size (W, D)
- Bottom face: offset (D+W, 0),     size (W, D)
- Left face:   offset (0, D),       size (D, H)
- Front face:  offset (D, D),       size (W, H)
- Right face:  offset (D+W, D),     size (D, H)
- Back face:   offset (D+W+D, D),   size (W, H)

Total UV footprint: width = 2*(W+D), height = D+H

─── GEOMETRY PLACEMENT RULES ─────────────────────────────────

When adding custom bones/appendages to any archetype:

• ANTI-CLIPPING (MANDATORY): New cubes must NEVER occupy space inside
  existing body volumes unless they are overlay cubes (inflate > 0).
  Cube origins must start AT or BEYOND the surface they attach to.
  Example: to mount something on the back of a body at z=-3, size depth=6,
  the back surface is at z = -3 + 6 = 3. New cube origins must have z >= 3.

• ROTATION DIRECTION (Minecraft entity / GeckoLib JSON convention):
  - Negative X rotation: tilts the +Y end of a bone BACKWARD (toward +Z)
  - Positive X rotation: tilts the +Y end FORWARD (toward -Z)
  - Negative Y rotation: rotates rightward (clockwise from above)
  - Positive Y rotation: rotates leftward
  Back-mounted appendages extending upward need NEGATIVE X rotation
  on upper segments to arc backward, and POSITIVE X on lower segments
  to bend the tips back down (spider-leg / iron-spider style).

• PIVOT PLACEMENT: Pivots for surface-mounted bones should sit ON the
  attachment surface, not inside the parent volume.

─── DIRECTIONAL AWARENESS ──────────────────────────────────────

The AI MUST reason about which direction an accessory/appendage
should face based on real-world context before placing geometry.

Java Edition entity-local coordinates (same as GeckoLib box models):
  -Z = FORWARD (the direction the entity faces; nose extends toward -Z)
  +Z = BACKWARD (behind the entity)
  +Y = UP,  -Y = DOWN
  +X = LEFT (entity's left), -X = RIGHT (entity's right)

Common attachment directions:
  BACK-MOUNTED (backpack, cape, wings, quiver, jetpack):
    → Place at POSITIVE Z (≥ body back face: body_origin.z + body_depth)
    → Pivot z should be at or beyond the back surface
  FRONT-MOUNTED (necklace, chest plate front, badge, tie):
    → Place at NEGATIVE Z (≤ body front face: body_origin.z)
    → Pivot z at or beyond front surface
  SHOULDER-MOUNTED (pauldrons, parrot, shoulder pads):
    → Place at body top Y, offset ±X for left/right shoulder
  HEAD-MOUNTED (hat, crown, horns, helmet):
    → Place above head top face: head_origin.y + head_height
  HAND-HELD (weapon, tool, shield, totem in hand):
    → Parented to arm bone, origin offset from arm cube end

The system should ALWAYS think: "Where does this item go in real life?"
and map that to the correct entity axes before generating origins.

Example — body cube origin=(-4, 12, -3), size=(8, 12, 6):
  Front face: z = -3  (toward -Z, where entity faces)
  Back face:  z = +3  (toward +Z, behind entity)
  Top face:   y = 24  (where head sits)
  Left face:  x = +4  (entity's left)
  Right face: x = -4  (entity's right)

─── RESEARCH-FIRST RULE ────────────────────────────────────────

The AI MUST research what something looks like BEFORE generating
geometry or painting textures. Never guess or approximate from
memory — always verify against an authoritative visual reference.

Workflow for ANY item, accessory, mob feature, or decoration:

  1. RESEARCH: Look up the actual appearance (Minecraft wiki, game
     files, or user-provided reference). Identify:
     - Exact proportions (width:height:depth ratios)
     - Color palette (specific hex/RGB values, not vague names)
     - Face details (where eyes, mouth, markings go pixel by pixel)
     - Orientation (which direction does it face? front vs back?)

  2. PLAN: Map the reference to 3D cube geometry:
     - How many cubes are needed to capture the shape?
     - What are the arm/wing proportions? (horizontal vs vertical)
     - Which faces need detail vs solid color?
     - Calculate UV regions and verify they fit the texture sheet

  3. GENERATE: Only now create geometry and paint textures, matching
     the reference at pixel level.

  4. VERIFY: Compare the result against the reference. Check:
     - Do the proportions match?
     - Are features on the correct faces (front, not back)?
     - Are colors accurate (not just "gold" but the right gold)?
     - Do arms/wings/appendages extend in the right direction?

Example failure: Totem of undying was generated with vertical 1×3×1
  stub wings and no face detail because the AI didn't look up the
  actual texture. The real totem has horizontal outstretched arms
  (3×2×1), distinct emerald eyes on a 4-pixel face, and a multi-
  shade gold palette with brown accents.

This rule applies to ALL generated content — mobs, items, blocks,
armor, weapons, and decorations. When in doubt, research first.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CubeSpec:
    """Defines a single cube within a bone."""
    origin: tuple[float, float, float]  # (x, y, z) in model space
    size: tuple[float, float, float]    # (width, height, depth)
    uv: tuple[int, int]                 # (u, v) top-left of UV cross on texture
    inflate: float = 0.0                # Inflation for overlay layers
    mirror: bool = False


@dataclass
class BoneSpec:
    """Defines a bone in the model hierarchy."""
    name: str
    parent: Optional[str]
    pivot: tuple[float, float, float]   # Pivot/rotation point
    cubes: list[CubeSpec] = field(default_factory=list)
    rotation: tuple[float, float, float] = (0, 0, 0)


@dataclass
class EntityArchetype:
    """Complete entity model archetype with all specs."""
    name: str
    texture_width: int
    texture_height: int
    bones: list[BoneSpec]
    description: str = ""
    visible_bounds_width: float = 1.0
    visible_bounds_height: float = 2.0
    visible_bounds_offset: tuple[float, float, float] = (0, 0.75, 0)


# ─── UV Region metadata for template labeling ───

@dataclass
class UVRegion:
    """A labeled region on the UV template for artist reference."""
    label: str
    x: int
    y: int
    width: int
    height: int
    color: tuple[int, int, int]  # RGB fill color for template
    face: str = ""  # Which face this region represents


def compute_uv_regions(bone_name: str, cube: CubeSpec) -> list[UVRegion]:
    """Compute all 6 face regions for a cube's UV cross layout."""
    w, h, d = int(cube.size[0]), int(cube.size[1]), int(cube.size[2])
    u, v = cube.uv

    # Color palette for different faces
    colors = {
        "top":    (200, 200, 255),   # Light blue
        "bottom": (150, 150, 150),   # Gray
        "front":  (100, 180, 100),   # Green
        "back":   (180, 180, 100),   # Yellow
        "left":   (180, 100, 100),   # Red
        "right":  (100, 100, 180),   # Blue
    }

    regions = []

    # Top face
    if w > 0 and d > 0:
        regions.append(UVRegion(
            label=f"{bone_name} top",
            x=u + d, y=v,
            width=w, height=d,
            color=colors["top"], face="top"
        ))

    # Bottom face
    if w > 0 and d > 0:
        regions.append(UVRegion(
            label=f"{bone_name} bottom",
            x=u + d + w, y=v,
            width=w, height=d,
            color=colors["bottom"], face="bottom"
        ))

    # Left face
    if d > 0 and h > 0:
        regions.append(UVRegion(
            label=f"{bone_name} left",
            x=u, y=v + d,
            width=d, height=h,
            color=colors["left"], face="left"
        ))

    # Front face
    if w > 0 and h > 0:
        regions.append(UVRegion(
            label=f"{bone_name} front",
            x=u + d, y=v + d,
            width=w, height=h,
            color=colors["front"], face="front"
        ))

    # Right face
    if d > 0 and h > 0:
        regions.append(UVRegion(
            label=f"{bone_name} right",
            x=u + d + w, y=v + d,
            width=d, height=h,
            color=colors["right"], face="right"
        ))

    # Back face
    if w > 0 and h > 0:
        regions.append(UVRegion(
            label=f"{bone_name} back",
            x=u + d + w + d, y=v + d,
            width=w, height=h,
            color=colors["back"], face="back"
        ))

    return regions


# ═══════════════════════════════════════════════════════════════════
# STANDARD HUMANOID (Zombie/Player-like) — 64x64 texture
# ═══════════════════════════════════════════════════════════════════
#
# This matches Minecraft's vanilla humanoid UV layout.
# Coordinates use Minecraft's coordinate system:
#   X = left/right, Y = up/down, Z = forward/back
#   Origin (0,0,0) is at feet center
#
# Bone hierarchy:
#   root
#   └── body
#       ├── head
#       ├── left_arm
#       ├── right_arm
#       ├── left_leg
#       └── right_leg

STANDARD_HUMANOID = EntityArchetype(
    name="standard_humanoid",
    description="Player/Zombie-like humanoid with standard proportions",
    texture_width=64,
    texture_height=64,
    visible_bounds_width=1.5,
    visible_bounds_height=2.5,
    visible_bounds_offset=(0, 1.25, 0),
    bones=[
        # ROOT — invisible anchor at ground level
        BoneSpec(
            name="root",
            parent=None,
            pivot=(0, 0, 0),
        ),

        # BODY — 8x12x4, centered at waist
        BoneSpec(
            name="body",
            parent="root",
            pivot=(0, 24, 0),
            cubes=[CubeSpec(
                origin=(-4, 12, -2),
                size=(8, 12, 4),
                uv=(16, 16),
            )],
        ),

        # HEAD — 8x8x8, on top of body
        BoneSpec(
            name="head",
            parent="body",
            pivot=(0, 24, 0),
            cubes=[CubeSpec(
                origin=(-4, 24, -4),
                size=(8, 8, 8),
                uv=(0, 0),
            )],
        ),

        # RIGHT ARM — 4x12x4, hangs from right shoulder
        BoneSpec(
            name="right_arm",
            parent="body",
            pivot=(-5, 22, 0),
            cubes=[CubeSpec(
                origin=(-8, 12, -2),
                size=(4, 12, 4),
                uv=(40, 16),
            )],
        ),

        # LEFT ARM — 4x12x4, hangs from left shoulder
        BoneSpec(
            name="left_arm",
            parent="body",
            pivot=(5, 22, 0),
            cubes=[CubeSpec(
                origin=(4, 12, -2),
                size=(4, 12, 4),
                uv=(32, 48),
            )],
        ),

        # RIGHT LEG — 4x12x4, from waist down
        BoneSpec(
            name="right_leg",
            parent="root",
            pivot=(-2, 12, 0),
            cubes=[CubeSpec(
                origin=(-4, 0, -2),
                size=(4, 12, 4),
                uv=(0, 16),
            )],
        ),

        # LEFT LEG — 4x12x4, from waist down
        BoneSpec(
            name="left_leg",
            parent="root",
            pivot=(2, 12, 0),
            cubes=[CubeSpec(
                origin=(0, 0, -2),
                size=(4, 12, 4),
                uv=(16, 48),
            )],
        ),
    ],
)


# ═══════════════════════════════════════════════════════════════════
# SLIM HUMANOID — Alex-style with 3-wide arms, 64x64
# ═══════════════════════════════════════════════════════════════════

SLIM_HUMANOID = EntityArchetype(
    name="slim_humanoid",
    description="Alex-style humanoid with 3-pixel-wide arms",
    texture_width=64,
    texture_height=64,
    visible_bounds_width=1.5,
    visible_bounds_height=2.5,
    visible_bounds_offset=(0, 1.25, 0),
    bones=[
        BoneSpec(name="root", parent=None, pivot=(0, 0, 0)),
        BoneSpec(
            name="body", parent="root", pivot=(0, 24, 0),
            cubes=[CubeSpec(origin=(-4, 12, -2), size=(8, 12, 4), uv=(16, 16))],
        ),
        BoneSpec(
            name="head", parent="body", pivot=(0, 24, 0),
            cubes=[CubeSpec(origin=(-4, 24, -4), size=(8, 8, 8), uv=(0, 0))],
        ),
        BoneSpec(
            name="right_arm", parent="body", pivot=(-5, 22, 0),
            cubes=[CubeSpec(origin=(-7, 12, -2), size=(3, 12, 4), uv=(40, 16))],
        ),
        BoneSpec(
            name="left_arm", parent="body", pivot=(5, 22, 0),
            cubes=[CubeSpec(origin=(4, 12, -2), size=(3, 12, 4), uv=(32, 48))],
        ),
        BoneSpec(
            name="right_leg", parent="root", pivot=(-2, 12, 0),
            cubes=[CubeSpec(origin=(-4, 0, -2), size=(4, 12, 4), uv=(0, 16))],
        ),
        BoneSpec(
            name="left_leg", parent="root", pivot=(2, 12, 0),
            cubes=[CubeSpec(origin=(0, 0, -2), size=(4, 12, 4), uv=(16, 48))],
        ),
    ],
)


# ═══════════════════════════════════════════════════════════════════
# LARGE HUMANOID — Iron Golem-like proportions, 128x128
# ═══════════════════════════════════════════════════════════════════

LARGE_HUMANOID = EntityArchetype(
    name="large_humanoid",
    description="Large humanoid like Iron Golem — thick limbs, broad body",
    texture_width=128,
    texture_height=128,
    visible_bounds_width=2.0,
    visible_bounds_height=3.5,
    visible_bounds_offset=(0, 1.5, 0),
    bones=[
        BoneSpec(name="root", parent=None, pivot=(0, 0, 0)),
        BoneSpec(
            name="body", parent="root", pivot=(0, 31, 0),
            cubes=[CubeSpec(origin=(-9, 14, -5), size=(18, 17, 10), uv=(0, 40))],
        ),
        BoneSpec(
            name="head", parent="body", pivot=(0, 31, -2),
            cubes=[CubeSpec(origin=(-4, 31, -6), size=(8, 10, 8), uv=(0, 0))],
        ),
        BoneSpec(
            name="right_arm", parent="body", pivot=(-9, 31, 0),
            cubes=[CubeSpec(origin=(-13, 4, -3), size=(4, 27, 6), uv=(60, 0))],
        ),
        BoneSpec(
            name="left_arm", parent="body", pivot=(9, 31, 0),
            cubes=[CubeSpec(origin=(9, 4, -3), size=(4, 27, 6), uv=(60, 40))],
        ),
        BoneSpec(
            name="right_leg", parent="root", pivot=(-4, 14, 0),
            cubes=[CubeSpec(origin=(-8, 0, -3), size=(6, 14, 6), uv=(36, 0))],
        ),
        BoneSpec(
            name="left_leg", parent="root", pivot=(4, 14, 0),
            cubes=[CubeSpec(origin=(2, 0, -3), size=(6, 14, 6), uv=(36, 40))],
        ),
    ],
)


# ═══════════════════════════════════════════════════════════════════
# REGISTRY
# ═══════════════════════════════════════════════════════════════════

HUMANOID_ARCHETYPES = {
    "standard": STANDARD_HUMANOID,
    "slim": SLIM_HUMANOID,
    "large": LARGE_HUMANOID,
}
