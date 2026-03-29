"""
Complete vanilla Minecraft particle catalog with visual behavior data.

Every particle type includes its rendering properties, default physics,
color capabilities, and categorization — enough for an LLM to pick the
right particle for any spell effect description.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Tuple


@dataclass(frozen=True)
class VanillaParticle:
    """Full spec of a vanilla Minecraft particle type."""
    id: str                          # e.g. "minecraft:flame"
    category: str                    # grouping for lookup
    description: str                 # what it looks like in one line
    animated: bool = False           # uses sprite-sheet frames
    has_physics: bool = True         # collides with blocks
    has_gravity: bool = False        # falls downward
    emits_light: bool = False        # brightens surroundings
    custom_color: bool = False       # accepts RGB at spawn time
    default_lifetime_ticks: int = 20 # typical lifespan
    default_gravity: float = 0.0
    default_friction: float = 0.98
    render_type: str = "PARTICLE_SHEET_OPAQUE"  # render sheet
    notes: str = ""                  # special behavior


# ═══════════════════════════════════════════════════════════════
# COMPLETE VANILLA PARTICLE CATALOG
# ═══════════════════════════════════════════════════════════════

VANILLA_PARTICLES = {

    # ── FIRE / FLAME ──────────────────────────────────────────
    "minecraft:flame": VanillaParticle(
        id="minecraft:flame", category="fire",
        description="Orange-yellow flickering flame, floats upward slowly",
        animated=True, emits_light=True, has_gravity=False,
        default_lifetime_ticks=16, default_friction=0.96,
        render_type="PARTICLE_SHEET_OPAQUE",
        notes="Staple fire particle. Rises gently. Used on torches, furnaces.",
    ),
    "minecraft:soul_fire_flame": VanillaParticle(
        id="minecraft:soul_fire_flame", category="fire",
        description="Cyan/turquoise soul flame, floats upward",
        animated=True, emits_light=True,
        default_lifetime_ticks=16, default_friction=0.96,
        notes="Soul-themed variant. Great for necromancy/dark magic.",
    ),
    "minecraft:small_flame": VanillaParticle(
        id="minecraft:small_flame", category="fire",
        description="Smaller version of flame, shorter lifetime",
        animated=True, emits_light=True,
        default_lifetime_ticks=8,
    ),
    "minecraft:smoke": VanillaParticle(
        id="minecraft:smoke", category="fire",
        description="Gray wispy smoke, rises and fades",
        animated=True, has_gravity=False,
        default_lifetime_ticks=12, default_friction=0.96,
        render_type="PARTICLE_SHEET_TRANSLUCENT",
    ),
    "minecraft:large_smoke": VanillaParticle(
        id="minecraft:large_smoke", category="fire",
        description="Larger darker smoke puff",
        animated=True,
        default_lifetime_ticks=16, default_friction=0.96,
        render_type="PARTICLE_SHEET_TRANSLUCENT",
    ),
    "minecraft:campfire_cosy_smoke": VanillaParticle(
        id="minecraft:campfire_cosy_smoke", category="fire",
        description="Tall rising smoke column, very long lifetime",
        animated=True, has_gravity=False,
        default_lifetime_ticks=120,
        notes="Rises very high. Good for ritual/summoning pillars.",
    ),
    "minecraft:campfire_signal_smoke": VanillaParticle(
        id="minecraft:campfire_signal_smoke", category="fire",
        description="Extra-tall smoke column, reaches sky",
        animated=True,
        default_lifetime_ticks=200,
        notes="Signal variant rises even higher.",
    ),
    "minecraft:lava": VanillaParticle(
        id="minecraft:lava", category="fire",
        description="Orange-red drip that falls, bounces, fades",
        has_gravity=True, emits_light=True,
        default_lifetime_ticks=40,
        notes="Dripping effect. Good for molten/lava magic.",
    ),

    # ── MAGIC / ENCHANTMENT ───────────────────────────────────
    "minecraft:enchant": VanillaParticle(
        id="minecraft:enchant", category="magic",
        description="Cyan glyph/letter that spirals upward from enchanting table",
        animated=False, has_gravity=False,
        default_lifetime_ticks=40,
        render_type="PARTICLE_SHEET_TRANSLUCENT",
        notes="Iconic magic particle. Spirals inward/upward. Pairs with everything.",
    ),
    "minecraft:enchanted_hit": VanillaParticle(
        id="minecraft:enchanted_hit", category="magic",
        description="Sharp cyan sparkle on enchanted weapon hit",
        animated=True,
        default_lifetime_ticks=6,
        notes="Short burst. Perfect for spell impacts.",
    ),
    "minecraft:witch": VanillaParticle(
        id="minecraft:witch", category="magic",
        description="Purple potion sparkle used by witches",
        animated=True, custom_color=False,
        default_lifetime_ticks=20,
        notes="Fixed purple. Good for dark/potion magic.",
    ),
    "minecraft:portal": VanillaParticle(
        id="minecraft:portal", category="magic",
        description="Purple streaking particle, drifts toward a point",
        animated=False, has_gravity=False,
        default_lifetime_ticks=40,
        render_type="PARTICLE_SHEET_TRANSLUCENT",
        notes="Moves TOWARD spawn point (reverse velocity). Teleport/portal staple.",
    ),
    "minecraft:reverse_portal": VanillaParticle(
        id="minecraft:reverse_portal", category="magic",
        description="Same as portal but moves outward from point",
        animated=False,
        default_lifetime_ticks=40,
        notes="Moves AWAY from spawn. Pair with portal for warp effects.",
    ),
    "minecraft:end_rod": VanillaParticle(
        id="minecraft:end_rod", category="magic",
        description="White glowing dot, slow float, long life",
        animated=True, emits_light=True, has_gravity=False,
        default_lifetime_ticks=60,
        render_type="PARTICLE_SHEET_LIT",
        notes="Bright, lingering. Holy/light magic, auras, ambient effects.",
    ),
    "minecraft:instant_effect": VanillaParticle(
        id="minecraft:instant_effect", category="magic",
        description="White sparkle, very short burst",
        animated=True,
        default_lifetime_ticks=4,
        notes="Instant feedback particle. Healing/cleanse effects.",
    ),
    "minecraft:effect": VanillaParticle(
        id="minecraft:effect", category="magic",
        description="Swirling ambient potion effect particle",
        animated=True, custom_color=True,
        default_lifetime_ticks=30,
        render_type="PARTICLE_SHEET_TRANSLUCENT",
        notes="RGB customizable! Used for potion status effects.",
    ),
    "minecraft:ambient_entity_effect": VanillaParticle(
        id="minecraft:ambient_entity_effect", category="magic",
        description="Subtle transparent swirl, custom colored",
        animated=True, custom_color=True,
        default_lifetime_ticks=30,
        render_type="PARTICLE_SHEET_TRANSLUCENT",
        notes="RGB customizable, semi-transparent. Best for auras/buffs.",
    ),

    # ── DUST / COLORABLE ─────────────────────────────────────
    "minecraft:dust": VanillaParticle(
        id="minecraft:dust", category="dust",
        description="Colored dust mote, fully RGB customizable + scale",
        animated=False, custom_color=True, has_gravity=True,
        default_lifetime_ticks=12, default_gravity=0.01,
        render_type="PARTICLE_SHEET_OPAQUE",
        notes="MOST FLEXIBLE PARTICLE. Takes (r, g, b, scale). Use for any colored effect.",
    ),
    "minecraft:dust_color_transition": VanillaParticle(
        id="minecraft:dust_color_transition", category="dust",
        description="Dust that transitions from one RGB color to another over lifetime",
        animated=False, custom_color=True, has_gravity=True,
        default_lifetime_ticks=12,
        notes="Two-color gradient. Takes (fromR,G,B, scale, toR,G,B). Perfect for magic transitions.",
    ),
    "minecraft:dust_pillar": VanillaParticle(
        id="minecraft:dust_pillar", category="dust",
        description="Block-textured dust for landing effects",
        has_gravity=True,
        default_lifetime_ticks=10,
        notes="Shows block texture. Used for heavy landing impacts.",
    ),

    # ── COMBAT / DAMAGE ───────────────────────────────────────
    "minecraft:crit": VanillaParticle(
        id="minecraft:crit", category="combat",
        description="Brown star-shaped critical hit marker",
        animated=True, has_gravity=True,
        default_lifetime_ticks=8, default_gravity=0.04,
        notes="Arcs outward and falls. Staple melee impact.",
    ),
    "minecraft:damage_indicator": VanillaParticle(
        id="minecraft:damage_indicator", category="combat",
        description="Dark heart-shaped damage tick",
        animated=True, has_gravity=True,
        default_lifetime_ticks=8,
    ),
    "minecraft:sweep_attack": VanillaParticle(
        id="minecraft:sweep_attack", category="combat",
        description="Flat arc sweep slash visual",
        animated=True,
        default_lifetime_ticks=4,
        notes="Single-frame slash. Good for melee ability visuals.",
    ),
    "minecraft:angry_villager": VanillaParticle(
        id="minecraft:angry_villager", category="combat",
        description="Red/dark cloud above head, anger indicator",
        animated=False,
        default_lifetime_ticks=8,
        notes="Compact burst. Aggro/rage effects.",
    ),

    # ── ENVIRONMENTAL ─────────────────────────────────────────
    "minecraft:rain": VanillaParticle(
        id="minecraft:rain", category="environmental",
        description="Blue raindrop splash on surfaces",
        has_gravity=True,
        default_lifetime_ticks=4,
    ),
    "minecraft:dripping_water": VanillaParticle(
        id="minecraft:dripping_water", category="environmental",
        description="Water droplet forming on ceiling, then falls",
        has_gravity=True,
        default_lifetime_ticks=40,
        notes="Two-phase: hang then fall. Good for cave/drip effects.",
    ),
    "minecraft:falling_water": VanillaParticle(
        id="minecraft:falling_water", category="environmental",
        description="Falling water droplet mid-air",
        has_gravity=True,
        default_lifetime_ticks=20,
    ),
    "minecraft:splash": VanillaParticle(
        id="minecraft:splash", category="environmental",
        description="Blue water splash on impact",
        has_gravity=True,
        default_lifetime_ticks=4,
    ),
    "minecraft:snowflake": VanillaParticle(
        id="minecraft:snowflake", category="environmental",
        description="White snowflake, drifts sideways while falling",
        has_gravity=True, animated=True,
        default_lifetime_ticks=60,
        notes="Slow drift. Ice/frost magic ambient effect.",
    ),
    "minecraft:white_ash": VanillaParticle(
        id="minecraft:white_ash", category="environmental",
        description="Tiny white floating ash mote",
        animated=False,
        default_lifetime_ticks=80,
        notes="Very subtle ambient. Good for holy/purification areas.",
    ),
    "minecraft:ash": VanillaParticle(
        id="minecraft:ash", category="environmental",
        description="Dark gray floating ash (basalt deltas)",
        animated=False,
        default_lifetime_ticks=80,
        notes="Subtle dark ambient. Volcanic/hellfire areas.",
    ),
    "minecraft:crimson_spore": VanillaParticle(
        id="minecraft:crimson_spore", category="environmental",
        description="Red floating spore from crimson forest",
        animated=False,
        default_lifetime_ticks=80,
        notes="Red floating mote. Blood/corruption magic ambient.",
    ),
    "minecraft:warped_spore": VanillaParticle(
        id="minecraft:warped_spore", category="environmental",
        description="Cyan floating spore from warped forest",
        animated=False,
        default_lifetime_ticks=80,
        notes="Teal floating mote. Nature/warp magic ambient.",
    ),
    "minecraft:spore_blossom_air": VanillaParticle(
        id="minecraft:spore_blossom_air", category="environmental",
        description="Green-pink floating pollen, very slow drift",
        animated=False,
        default_lifetime_ticks=100,
        notes="Beautiful nature particle. Healing/nature magic.",
    ),
    "minecraft:falling_spore_blossom": VanillaParticle(
        id="minecraft:falling_spore_blossom", category="environmental",
        description="Green-pink pollen that falls gently",
        has_gravity=True,
        default_lifetime_ticks=60,
    ),

    # ── BLOCK / TERRAIN ───────────────────────────────────────
    "minecraft:block": VanillaParticle(
        id="minecraft:block", category="block",
        description="Block-texture fragment from breaking blocks",
        has_gravity=True, has_physics=True,
        default_lifetime_ticks=8,
        render_type="TERRAIN_SHEET",
        notes="Takes block state. Shows actual block texture bits.",
    ),
    "minecraft:falling_dust": VanillaParticle(
        id="minecraft:falling_dust", category="block",
        description="Colored dust falling from unstable blocks (sand, gravel)",
        custom_color=True, has_gravity=True,
        default_lifetime_ticks=40,
        notes="Takes block state for color. Good for disintegration effects.",
    ),

    # ── ENTITY / STATUS ───────────────────────────────────────
    "minecraft:heart": VanillaParticle(
        id="minecraft:heart", category="entity",
        description="Red heart, floats up — breeding/healing indicator",
        animated=False, has_gravity=False,
        default_lifetime_ticks=8,
        notes="Iconic healing/love particle.",
    ),
    "minecraft:happy_villager": VanillaParticle(
        id="minecraft:happy_villager", category="entity",
        description="Green sparkle above head, positive indicator",
        animated=False,
        default_lifetime_ticks=8,
        notes="Green star. Positive effect/blessing visual.",
    ),
    "minecraft:totem_of_undying": VanillaParticle(
        id="minecraft:totem_of_undying", category="entity",
        description="Green-yellow glow burst from totem activation",
        animated=True, custom_color=True, emits_light=True,
        default_lifetime_ticks=40,
        render_type="PARTICLE_SHEET_LIT",
        notes="Dramatic resurrection effect. RGB customizable.",
    ),
    "minecraft:trial_spawner_detection": VanillaParticle(
        id="minecraft:trial_spawner_detection", category="entity",
        description="Cyan pulse for trial spawner activation",
        animated=True,
        default_lifetime_ticks=20,
        notes="1.21+ particle. Good for detection/alert spells.",
    ),

    # ── EXPLOSION / BURST ─────────────────────────────────────
    "minecraft:explosion": VanillaParticle(
        id="minecraft:explosion", category="explosion",
        description="Animated explosion puff (small)",
        animated=True,
        default_lifetime_ticks=6,
        render_type="PARTICLE_SHEET_OPAQUE",
    ),
    "minecraft:explosion_emitter": VanillaParticle(
        id="minecraft:explosion_emitter", category="explosion",
        description="Large explosion that spawns sub-particles",
        animated=True,
        default_lifetime_ticks=10,
        notes="Spawns multiple explosion particles. Big impact.",
    ),
    "minecraft:sonic_boom": VanillaParticle(
        id="minecraft:sonic_boom", category="explosion",
        description="Warden sonic attack ring, expanding outward",
        animated=True,
        default_lifetime_ticks=10,
        notes="Expanding ring effect. Shockwave/force magic.",
    ),
    "minecraft:flash": VanillaParticle(
        id="minecraft:flash", category="explosion",
        description="White screen flash, firework burst",
        emits_light=True,
        default_lifetime_ticks=2,
        notes="Extremely brief bright flash. Use sparingly.",
    ),
    "minecraft:poof": VanillaParticle(
        id="minecraft:poof", category="explosion",
        description="Small white poof, entity death/despawn",
        animated=True,
        default_lifetime_ticks=6,
        notes="Quick cloud burst. Summon/despawn feedback.",
    ),

    # ── DRIPPING / LIQUID ─────────────────────────────────────
    "minecraft:dripping_lava": VanillaParticle(
        id="minecraft:dripping_lava", category="drip",
        description="Orange-red drip forming on ceiling, then falls",
        has_gravity=True, emits_light=True,
        default_lifetime_ticks=40,
    ),
    "minecraft:dripping_honey": VanillaParticle(
        id="minecraft:dripping_honey", category="drip",
        description="Amber honey drip, slow fall",
        has_gravity=True,
        default_lifetime_ticks=60,
        notes="Slow, viscous fall. Trap/slow magic effects.",
    ),
    "minecraft:dripping_obsidian_tear": VanillaParticle(
        id="minecraft:dripping_obsidian_tear", category="drip",
        description="Purple crying obsidian drip",
        has_gravity=True,
        default_lifetime_ticks=40,
        notes="Purple drip. Void/dimensional magic.",
    ),

    # ── SCULK / WARDEN ───────────────────────────────────────
    "minecraft:sculk_soul": VanillaParticle(
        id="minecraft:sculk_soul", category="sculk",
        description="Cyan soul rising from sculk blocks",
        animated=True, emits_light=True,
        default_lifetime_ticks=20,
        notes="Eerie rising soul. Dark/soul magic.",
    ),
    "minecraft:sculk_charge": VanillaParticle(
        id="minecraft:sculk_charge", category="sculk",
        description="Dark blue charge spreading across sculk",
        animated=True,
        default_lifetime_ticks=16,
    ),
    "minecraft:shriek": VanillaParticle(
        id="minecraft:shriek", category="sculk",
        description="Ring-shaped shriek rising upward",
        animated=True,
        default_lifetime_ticks=40,
        notes="Vertical ring effect. Fear/scream/alert spells.",
    ),
    "minecraft:vibration": VanillaParticle(
        id="minecraft:vibration", category="sculk",
        description="Moves from source to destination position",
        animated=True,
        default_lifetime_ticks=20,
        notes="Pathfinding particle: point A to point B. Detection magic.",
    ),

    # ── NOTE / REDSTONE ───────────────────────────────────────
    "minecraft:note": VanillaParticle(
        id="minecraft:note", category="note",
        description="Colored musical note, rises up",
        animated=False, custom_color=True,
        default_lifetime_ticks=16,
        notes="Color maps to note pitch. Music/bard magic.",
    ),
    "minecraft:dust_plume": VanillaParticle(
        id="minecraft:dust_plume", category="dust",
        description="Light dust cloud puff",
        animated=True,
        default_lifetime_ticks=10,
    ),
    "minecraft:gust": VanillaParticle(
        id="minecraft:gust", category="environmental",
        description="Wind gust visual from breeze mob",
        animated=True,
        default_lifetime_ticks=8,
        notes="1.21+ wind particle. Air/wind magic.",
    ),
    "minecraft:gust_emitter_large": VanillaParticle(
        id="minecraft:gust_emitter_large", category="environmental",
        description="Large wind burst from breeze attack",
        animated=True,
        default_lifetime_ticks=10,
    ),
    "minecraft:infested": VanillaParticle(
        id="minecraft:infested", category="entity",
        description="Gray mote for infested status (1.21+)",
        animated=True,
        default_lifetime_ticks=20,
        notes="Corruption/infection effect.",
    ),
    "minecraft:item_cobweb": VanillaParticle(
        id="minecraft:item_cobweb", category="entity",
        description="Cobweb strand particle (1.21+)",
        animated=False,
        default_lifetime_ticks=10,
        notes="Web/entangle/trap magic.",
    ),
    "minecraft:electric_spark": VanillaParticle(
        id="minecraft:electric_spark", category="combat",
        description="Yellow-white spark from lightning rod",
        animated=True, emits_light=True,
        default_lifetime_ticks=6,
        notes="Electric/lightning magic accent.",
    ),
    "minecraft:wax_on": VanillaParticle(
        id="minecraft:wax_on", category="block",
        description="Orange honeycomb sparkle for waxing copper",
        animated=True,
        default_lifetime_ticks=6,
        notes="Can repurpose as shield/seal effect.",
    ),
    "minecraft:wax_off": VanillaParticle(
        id="minecraft:wax_off", category="block",
        description="White sparkle for unwaxing copper",
        animated=True,
        default_lifetime_ticks=6,
        notes="Can repurpose as dispel/cleanse effect.",
    ),
    "minecraft:scrape": VanillaParticle(
        id="minecraft:scrape", category="block",
        description="Blue-green sparkle for scraping oxidation",
        animated=True,
        default_lifetime_ticks=6,
    ),
}

# ═══════════════════════════════════════════════════════════════
# LOOKUP HELPERS
# ═══════════════════════════════════════════════════════════════

CATEGORIES = sorted(set(p.category for p in VANILLA_PARTICLES.values()))

def particles_by_category(category: str) -> list:
    """Return all particles in a given category."""
    return [p for p in VANILLA_PARTICLES.values() if p.category == category]

def colorable_particles() -> list:
    """Return particles that accept custom RGB color."""
    return [p for p in VANILLA_PARTICLES.values() if p.custom_color]

def glowing_particles() -> list:
    """Return particles that emit light."""
    return [p for p in VANILLA_PARTICLES.values() if p.emits_light]

def long_lived_particles(min_ticks: int = 40) -> list:
    """Return particles with lifetime >= min_ticks."""
    return [p for p in VANILLA_PARTICLES.values() if p.default_lifetime_ticks >= min_ticks]

def get_particle(particle_id: str) -> VanillaParticle:
    """Look up a particle by its full ID or short name."""
    if particle_id in VANILLA_PARTICLES:
        return VANILLA_PARTICLES[particle_id]
    full_id = f"minecraft:{particle_id}"
    if full_id in VANILLA_PARTICLES:
        return VANILLA_PARTICLES[full_id]
    raise ValueError(f"Unknown particle: {particle_id}")


# ── SPELL ELEMENT → PARTICLE RECOMMENDATIONS ─────────────────

SPELL_ELEMENTS = {
    "fire": {
        "primary": "minecraft:flame",
        "secondary": "minecraft:smoke",
        "accent": "minecraft:lava",
        "dust_color": (1.0, 0.6, 0.0),
        "transition_to": (1.0, 0.2, 0.0),
    },
    "ice": {
        "primary": "minecraft:snowflake",
        "secondary": "minecraft:end_rod",
        "accent": "minecraft:white_ash",
        "dust_color": (0.0, 0.7, 1.0),
        "transition_to": (0.9, 0.95, 1.0),
    },
    "lightning": {
        "primary": "minecraft:electric_spark",
        "secondary": "minecraft:end_rod",
        "accent": "minecraft:flash",
        "dust_color": (1.0, 1.0, 0.5),
        "transition_to": (0.8, 0.8, 1.0),
    },
    "nature": {
        "primary": "minecraft:happy_villager",
        "secondary": "minecraft:spore_blossom_air",
        "accent": "minecraft:falling_spore_blossom",
        "dust_color": (0.0, 0.9, 0.2),
        "transition_to": (0.4, 1.0, 0.3),
    },
    "dark": {
        "primary": "minecraft:portal",
        "secondary": "minecraft:witch",
        "accent": "minecraft:sculk_soul",
        "dust_color": (0.5, 0.0, 0.7),
        "transition_to": (0.2, 0.0, 0.3),
    },
    "holy": {
        "primary": "minecraft:end_rod",
        "secondary": "minecraft:enchant",
        "accent": "minecraft:totem_of_undying",
        "dust_color": (1.0, 1.0, 0.8),
        "transition_to": (1.0, 0.95, 0.6),
    },
    "arcane": {
        "primary": "minecraft:enchant",
        "secondary": "minecraft:reverse_portal",
        "accent": "minecraft:enchanted_hit",
        "dust_color": (0.3, 0.6, 1.0),
        "transition_to": (0.8, 0.3, 1.0),
    },
    "blood": {
        "primary": "minecraft:damage_indicator",
        "secondary": "minecraft:crimson_spore",
        "accent": "minecraft:dripping_obsidian_tear",
        "dust_color": (0.7, 0.0, 0.0),
        "transition_to": (0.3, 0.0, 0.0),
    },
    "void": {
        "primary": "minecraft:reverse_portal",
        "secondary": "minecraft:portal",
        "accent": "minecraft:shriek",
        "dust_color": (0.1, 0.0, 0.15),
        "transition_to": (0.4, 0.0, 0.5),
    },
    "wind": {
        "primary": "minecraft:gust",
        "secondary": "minecraft:white_ash",
        "accent": "minecraft:poof",
        "dust_color": (0.85, 0.9, 0.95),
        "transition_to": (0.7, 0.8, 0.9),
    },
}

def get_element_particles(element: str) -> dict:
    """Get recommended particles for a spell element."""
    if element not in SPELL_ELEMENTS:
        raise ValueError(f"Unknown element '{element}'. Available: {list(SPELL_ELEMENTS.keys())}")
    return SPELL_ELEMENTS[element]

def list_elements() -> list:
    return list(SPELL_ELEMENTS.keys())
