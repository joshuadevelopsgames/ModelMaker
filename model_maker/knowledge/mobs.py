"""
Vanilla mob archetypes — Java Edition proportions and UV layout.

Specs match official mob skin / entity model dimensions (bone hierarchy,
cube sizes, UVs, texture sizes). Source data: community vanilla `.geo.json`
packs (e.g. MCBVanillaResourcePack) used as a numeric reference for GeckoLib output.
"""

from .humanoid import EntityArchetype, BoneSpec, CubeSpec


# ═══════════════════════════════════════════════════════════════════
# ZOMBIE — Same UV layout as player but 64x32 texture
# ═══════════════════════════════════════════════════════════════════

ZOMBIE = EntityArchetype(
    name="zombie",
    description="Standard zombie — same proportions as player, 64x32 texture",
    texture_width=64,
    texture_height=32,
    visible_bounds_width=2.0,
    visible_bounds_height=2.0,
    visible_bounds_offset=(0, 1, 0),
    bones=[
        BoneSpec(name="root", parent=None, pivot=(0, 12, 0)),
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
            cubes=[CubeSpec(origin=(-8, 12, -2), size=(4, 12, 4), uv=(40, 16))],
        ),
        BoneSpec(
            name="left_arm", parent="body", pivot=(5, 22, 0),
            cubes=[CubeSpec(origin=(4, 12, -2), size=(4, 12, 4), uv=(40, 16), mirror=True)],
        ),
        BoneSpec(
            name="right_leg", parent="root", pivot=(-2, 12, 0),
            cubes=[CubeSpec(origin=(-4, 0, -2), size=(4, 12, 4), uv=(0, 16))],
        ),
        BoneSpec(
            name="left_leg", parent="root", pivot=(2, 12, 0),
            cubes=[CubeSpec(origin=(0, 0, -2), size=(4, 12, 4), uv=(0, 16), mirror=True)],
        ),
    ],
)


# ═══════════════════════════════════════════════════════════════════
# SKELETON — Thin humanoid (2px wide limbs), 64x32 texture
# ═══════════════════════════════════════════════════════════════════

SKELETON = EntityArchetype(
    name="skeleton",
    description="Skeleton — thin 2px-wide limbs, 64x32 texture",
    texture_width=64,
    texture_height=32,
    visible_bounds_width=2.0,
    visible_bounds_height=2.0,
    visible_bounds_offset=(0, 1, 0),
    bones=[
        BoneSpec(name="root", parent=None, pivot=(0, 12, 0)),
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
            cubes=[CubeSpec(origin=(-6, 12, -1), size=(2, 12, 2), uv=(40, 16))],
        ),
        BoneSpec(
            name="left_arm", parent="body", pivot=(5, 22, 0),
            cubes=[CubeSpec(origin=(4, 12, -1), size=(2, 12, 2), uv=(40, 16), mirror=True)],
        ),
        BoneSpec(
            name="right_leg", parent="root", pivot=(-2, 12, 0),
            cubes=[CubeSpec(origin=(-3, 0, -1), size=(2, 12, 2), uv=(0, 16))],
        ),
        BoneSpec(
            name="left_leg", parent="root", pivot=(2, 12, 0),
            cubes=[CubeSpec(origin=(1, 0, -1), size=(2, 12, 2), uv=(0, 16), mirror=True)],
        ),
    ],
)


# ═══════════════════════════════════════════════════════════════════
# CREEPER — Head + Body + 4 short legs, NO arms, 64x32 texture
# ═══════════════════════════════════════════════════════════════════

CREEPER = EntityArchetype(
    name="creeper",
    description="Creeper — head, body, 4 short legs, no arms, 64x32 texture",
    texture_width=64,
    texture_height=32,
    visible_bounds_width=1.0,
    visible_bounds_height=2.0,
    visible_bounds_offset=(0, 0.75, 0),
    bones=[
        BoneSpec(
            name="body", parent=None, pivot=(0, 0, 0),
            cubes=[CubeSpec(origin=(-4, 6, -2), size=(8, 12, 4), uv=(16, 16))],
        ),
        BoneSpec(
            name="head", parent="body", pivot=(0, 18, 0),
            cubes=[CubeSpec(origin=(-4, 18, -4), size=(8, 8, 8), uv=(0, 0))],
        ),
        # 4 legs — front-left, front-right, back-left, back-right
        BoneSpec(
            name="front_right_leg", parent="body", pivot=(-2, 6, -4),
            cubes=[CubeSpec(origin=(-4, 0, -6), size=(4, 6, 4), uv=(0, 16))],
        ),
        BoneSpec(
            name="front_left_leg", parent="body", pivot=(2, 6, -4),
            cubes=[CubeSpec(origin=(0, 0, -6), size=(4, 6, 4), uv=(0, 16))],
        ),
        BoneSpec(
            name="back_right_leg", parent="body", pivot=(-2, 6, 4),
            cubes=[CubeSpec(origin=(-4, 0, 2), size=(4, 6, 4), uv=(0, 16))],
        ),
        BoneSpec(
            name="back_left_leg", parent="body", pivot=(2, 6, 4),
            cubes=[CubeSpec(origin=(0, 0, 2), size=(4, 6, 4), uv=(0, 16))],
        ),
    ],
)


# ═══════════════════════════════════════════════════════════════════
# VILLAGER — Big head with nose, crossed arms, robed body, 64x64
# ═══════════════════════════════════════════════════════════════════

VILLAGER = EntityArchetype(
    name="villager",
    description="Villager — big head, nose, crossed arms, robes, 64x64 texture",
    texture_width=64,
    texture_height=64,
    visible_bounds_width=1.5,
    visible_bounds_height=2.5,
    visible_bounds_offset=(0, 1.25, 0),
    bones=[
        BoneSpec(name="root", parent=None, pivot=(0, 0, 0)),
        BoneSpec(
            name="body", parent="root", pivot=(0, 0, 0),
            cubes=[
                # Torso
                CubeSpec(origin=(-4, 12, -3), size=(8, 12, 6), uv=(16, 20)),
                # Robe overlay (inflated)
                CubeSpec(origin=(-4, 6, -3), size=(8, 18, 6), uv=(0, 38), inflate=0.5),
            ],
        ),
        BoneSpec(
            name="head", parent="body", pivot=(0, 24, 0),
            cubes=[CubeSpec(origin=(-4, 24, -4), size=(8, 10, 8), uv=(0, 0))],
        ),
        BoneSpec(
            name="nose", parent="head", pivot=(0, 26, 0),
            cubes=[CubeSpec(origin=(-1, 23, -6), size=(2, 4, 2), uv=(24, 0))],
        ),
        # Crossed arms (single bone with shoulder + both arms)
        BoneSpec(
            name="arms", parent="body", pivot=(0, 22, 0),
            cubes=[
                CubeSpec(origin=(-4, 16, -2), size=(8, 4, 4), uv=(40, 38)),   # Shoulder bridge
                CubeSpec(origin=(-8, 16, -2), size=(4, 8, 4), uv=(44, 22)),   # Left arm
                CubeSpec(origin=(4, 16, -2), size=(4, 8, 4), uv=(44, 22)),    # Right arm
            ],
        ),
        BoneSpec(
            name="right_leg", parent="root", pivot=(-2, 12, 0), mirror=True,
            cubes=[CubeSpec(origin=(-4, 0, -2), size=(4, 12, 4), uv=(0, 22))],
        ),
        BoneSpec(
            name="left_leg", parent="root", pivot=(2, 12, 0),
            cubes=[CubeSpec(origin=(0, 0, -2), size=(4, 12, 4), uv=(0, 22))],
        ),
    ],
)


# ═══════════════════════════════════════════════════════════════════
# ILLAGER (Evoker/Vindicator) — Similar to villager but with
# separate arms and different proportions, 64x64 texture
# Uses villager-like head (with nose) but independent arms
# ═══════════════════════════════════════════════════════════════════

ILLAGER = EntityArchetype(
    name="illager",
    description="Illager (Evoker/Vindicator) — villager head+nose, separate arms, 64x64",
    texture_width=64,
    texture_height=64,
    visible_bounds_width=1.5,
    visible_bounds_height=2.5,
    visible_bounds_offset=(0, 1.25, 0),
    bones=[
        BoneSpec(name="root", parent=None, pivot=(0, 0, 0)),
        BoneSpec(
            name="body", parent="root", pivot=(0, 0, 0),
            cubes=[
                CubeSpec(origin=(-4, 12, -3), size=(8, 12, 6), uv=(16, 20)),
                CubeSpec(origin=(-4, 6, -3), size=(8, 18, 6), uv=(0, 38), inflate=0.5),
            ],
        ),
        BoneSpec(
            name="head", parent="body", pivot=(0, 24, 0),
            cubes=[CubeSpec(origin=(-4, 24, -4), size=(8, 10, 8), uv=(0, 0))],
        ),
        BoneSpec(
            name="nose", parent="head", pivot=(0, 26, 0),
            cubes=[CubeSpec(origin=(-1, 23, -6), size=(2, 4, 2), uv=(24, 0))],
        ),
        BoneSpec(
            name="right_arm", parent="body", pivot=(-5, 22, 0),
            cubes=[CubeSpec(origin=(-8, 12, -2), size=(4, 12, 4), uv=(40, 46))],
        ),
        BoneSpec(
            name="left_arm", parent="body", pivot=(5, 22, 0),
            cubes=[CubeSpec(origin=(4, 12, -2), size=(4, 12, 4), uv=(40, 46))],
        ),
        BoneSpec(
            name="right_leg", parent="root", pivot=(-2, 12, 0),
            cubes=[CubeSpec(origin=(-4, 0, -2), size=(4, 12, 4), uv=(0, 22))],
        ),
        BoneSpec(
            name="left_leg", parent="root", pivot=(2, 12, 0),
            cubes=[CubeSpec(origin=(0, 0, -2), size=(4, 12, 4), uv=(0, 22))],
        ),
    ],
)


# ═══════════════════════════════════════════════════════════════════
# IRON GOLEM — Massive entity, 128x128 texture
# ═══════════════════════════════════════════════════════════════════

IRON_GOLEM = EntityArchetype(
    name="iron_golem",
    description="Iron Golem — massive body, long arms, nose, 128x128 texture",
    texture_width=128,
    texture_height=128,
    visible_bounds_width=3.0,
    visible_bounds_height=3.0,
    visible_bounds_offset=(0, 1.5, 0),
    bones=[
        BoneSpec(name="root", parent=None, pivot=(0, 0, 0)),
        BoneSpec(
            name="body", parent="root", pivot=(0, 31, 0),
            cubes=[
                CubeSpec(origin=(-9, 21, -6), size=(18, 12, 11), uv=(0, 40)),
                CubeSpec(origin=(-4.5, 16, -3), size=(9, 5, 6), uv=(0, 70), inflate=0.5),
            ],
        ),
        BoneSpec(
            name="head", parent="body", pivot=(0, 31, -2),
            cubes=[
                CubeSpec(origin=(-4, 33, -7.5), size=(8, 10, 8), uv=(0, 0)),   # Head
                CubeSpec(origin=(-1, 32, -9.5), size=(2, 4, 2), uv=(24, 0)),    # Nose
            ],
        ),
        BoneSpec(
            name="right_arm", parent="body", pivot=(0, 31, 0),
            cubes=[CubeSpec(origin=(-13, 3.5, -3), size=(4, 30, 6), uv=(60, 21))],
        ),
        BoneSpec(
            name="left_arm", parent="body", pivot=(0, 31, 0),
            cubes=[CubeSpec(origin=(9, 3.5, -3), size=(4, 30, 6), uv=(60, 58))],
        ),
        BoneSpec(
            name="right_leg", parent="root", pivot=(-4, 13, 0),
            cubes=[CubeSpec(origin=(-7.5, 0, -3), size=(6, 16, 5), uv=(37, 0))],
        ),
        BoneSpec(
            name="left_leg", parent="root", pivot=(5, 13, 0),
            cubes=[CubeSpec(origin=(1.5, 0, -3), size=(6, 16, 5), uv=(60, 0), mirror=True)],
        ),
    ],
)


# ═══════════════════════════════════════════════════════════════════
# REGISTRY
# ═══════════════════════════════════════════════════════════════════

MOB_ARCHETYPES = {
    "zombie": ZOMBIE,
    "skeleton": SKELETON,
    "creeper": CREEPER,
    "villager": VILLAGER,
    "illager": ILLAGER,
    "iron_golem": IRON_GOLEM,
}
