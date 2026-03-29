"""
NeoForge 1.21.x particle system specifications.

Contains the exact class hierarchy, registration patterns, render types,
and file structure needed to generate correct Java code for custom particles.
"""

from dataclasses import dataclass, field
from typing import List, Optional


# ═══════════════════════════════════════════════════════════════
# RENDER TYPES
# ═══════════════════════════════════════════════════════════════

@dataclass(frozen=True)
class RenderType:
    name: str
    java_constant: str
    description: str
    supports_transparency: bool
    supports_lighting: bool


RENDER_TYPES = {
    "opaque": RenderType(
        "opaque", "ParticleRenderType.PARTICLE_SHEET_OPAQUE",
        "Fully opaque, depth-tested, standard lighting",
        supports_transparency=False, supports_lighting=True,
    ),
    "translucent": RenderType(
        "translucent", "ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT",
        "Alpha blending, depth-tested, standard lighting",
        supports_transparency=True, supports_lighting=True,
    ),
    "lit": RenderType(
        "lit", "ParticleRenderType.PARTICLE_SHEET_LIT",
        "Fullbright (ignores light level), no transparency — glowing effect",
        supports_transparency=False, supports_lighting=False,
    ),
    "terrain": RenderType(
        "terrain", "TERRAIN_SHEET",
        "Uses block terrain atlas — for block-break fragments",
        supports_transparency=False, supports_lighting=True,
    ),
}


# ═══════════════════════════════════════════════════════════════
# PARTICLE BASE CLASSES
# ═══════════════════════════════════════════════════════════════

@dataclass(frozen=True)
class ParticleBaseClass:
    """A base class in the Minecraft particle hierarchy."""
    name: str
    full_class: str
    extends: Optional[str]
    description: str
    provides: List[str]  # what this class adds
    when_to_use: str


PARTICLE_CLASSES = {
    "Particle": ParticleBaseClass(
        "Particle", "net.minecraft.client.particle.Particle", None,
        "Base class — raw position, velocity, lifetime, color, gravity",
        ["x/y/z position", "xd/yd/zd velocity", "age/lifetime", "gravity/friction",
         "hasPhysics/onGround", "setAlpha()", "setColor(r,g,b)"],
        "Never use directly. Always extend a subclass.",
    ),
    "SingleQuadParticle": ParticleBaseClass(
        "SingleQuadParticle", "net.minecraft.client.particle.SingleQuadParticle",
        "Particle",
        "Renders a single textured quad facing the camera (billboard)",
        ["Quad rendering", "getQuadSize()", "Camera-facing billboard"],
        "Use when you need a custom rendering approach.",
    ),
    "TextureSheetParticle": ParticleBaseClass(
        "TextureSheetParticle", "net.minecraft.client.particle.TextureSheetParticle",
        "SingleQuadParticle",
        "Adds sprite/texture animation support from particle atlas",
        ["setSpriteFromAge(SpriteSet)", "pickSprite(SpriteSet)", "Sprite atlas integration"],
        "MOST COMMON base class. Use for any textured particle.",
    ),
    "SimpleAnimatedParticle": ParticleBaseClass(
        "SimpleAnimatedParticle", "net.minecraft.client.particle.SimpleAnimatedParticle",
        "TextureSheetParticle",
        "Pre-built animated particle with fade color support",
        ["Auto sprite animation", "setFadeColor(r,g,b)", "Fade on death"],
        "Use for particles that animate through a sprite sheet and optionally fade to a color.",
    ),
}


# ═══════════════════════════════════════════════════════════════
# FILE STRUCTURE
# ═══════════════════════════════════════════════════════════════

PARTICLE_FILE_STRUCTURE = {
    "particle_type_class": "src/main/java/{package_path}/particle/{Pascal}ParticleType.java",
    "particle_options_class": "src/main/java/{package_path}/particle/{Pascal}ParticleOptions.java",
    "particle_class": "src/main/java/{package_path}/particle/{Pascal}Particle.java",
    "particle_provider": "src/main/java/{package_path}/particle/{Pascal}ParticleProvider.java",
    "registration": "src/main/java/{package_path}/init/ModParticles.java",
    "client_events": "src/main/java/{package_path}/client/ClientEvents.java",
    "particle_json": "src/main/resources/assets/{mod_id}/particles/{particle_name}.json",
    "texture_frames": "src/main/resources/assets/{mod_id}/textures/particle/{particle_name}_{frame}.png",
}


# ═══════════════════════════════════════════════════════════════
# SPAWN METHOD SPECS
# ═══════════════════════════════════════════════════════════════

SPAWN_METHODS = {
    "server_send": {
        "method": "serverLevel.sendParticles(particleOptions, x, y, z, count, deltaX, deltaY, deltaZ, speed)",
        "description": "Multiplayer-safe: sends packet to all nearby clients",
        "when": "Always use this for gameplay-visible effects",
        "notes": "count=0 → single particle with exact velocity. count>0 → randomized spread.",
    },
    "client_add": {
        "method": "clientLevel.addParticle(particleOptions, x, y, z, xSpeed, ySpeed, zSpeed)",
        "description": "Client-only: only visible to local player",
        "when": "Use for client-side preview, UI effects, or cosmetic-only",
    },
    "client_always_visible": {
        "method": "clientLevel.addAlwaysVisibleParticle(particleOptions, x, y, z, xSpeed, ySpeed, zSpeed)",
        "description": "Client-only, ignores particle distance culling",
        "when": "Use for important effects that must render at distance",
    },
}
