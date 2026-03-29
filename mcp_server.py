#!/usr/bin/env python3
"""
minecraft_model_maker_mcp — MCP Server for Minecraft Entity & Particle Asset Generation.

Exposes the Model Maker and Particle Maker pipelines as MCP tools that any LLM client
(Cursor, Claude Code, etc.) can call to generate complete NeoForge + Geckolib assets.

Model Maker Tools:
  - mm_list_archetypes: List available mob archetypes and palettes
  - mm_generate_mob: Generate complete entity assets (model, texture, Java, resources)
  - mm_generate_texture: Generate just a texture for a given archetype
  - mm_get_uv_guide: Get the UV coordinate reference for an archetype
  - mm_generate_geo_model: Generate just the .geo.json model file
  - mm_generate_java: Generate just the Java classes for an entity

Particle Maker Tools:
  - pm_list_particles: List vanilla particles, elements, and formations
  - pm_describe_spell: Describe what particles + formations to use for a spell
  - pm_generate_spell: Generate Java spell effect class from a spell definition
  - pm_generate_particle_type: Generate custom particle type (Java + textures + JSON)
  - pm_preview_formation: Preview a formation's point distribution

Transport: stdio (local, for Cursor/Claude Code integration)
"""

import json
import os
import sys
import base64
from io import BytesIO
from typing import Optional, List
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict, field_validator
from mcp.server.fastmcp import FastMCP

# ── Ensure the model_maker package is importable ────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

from model_maker.knowledge.entity_types import get_archetype, list_archetypes, ALL_ARCHETYPES
from model_maker.knowledge.humanoid import EntityArchetype
from model_maker.generators.geo_model import generate_geo_json, generate_animation_json, geo_to_string
from model_maker.generators.uv_template import generate_uv_template, generate_uv_guide
from model_maker.generators.texture import generate_base_texture, list_palettes as list_flat_palettes
from model_maker.generators.smart_painter import paint_smart_texture, list_smart_palettes, PALETTES as SMART_PALETTES
from model_maker.generators.mob_painters import paint_mob_texture, MOB_PAINTERS
from model_maker.generators.java_code import (
    generate_entity_class, generate_model_class,
    generate_renderer_class, generate_entity_registration,
)
from model_maker.generators.resources import ResourceManifest

# ── Particle Maker imports ────────────────────────────────────
from particle_maker.knowledge.vanilla_particles import (
    VANILLA_PARTICLES, SPELL_ELEMENTS, CATEGORIES,
    particles_by_category, colorable_particles, glowing_particles,
    get_particle, get_element_particles, list_elements,
)
from particle_maker.knowledge.formations import (
    FORMATIONS, FORMATION_SPECS, list_formations, get_formation, get_formation_spec,
)
from particle_maker.generators.spell_codegen import SpellEffect, SpellLayer, generate_spell_effect_class
from particle_maker.generators.java_particles import (
    generate_particle_class, generate_color_particle_class,
    generate_particle_registration, generate_client_events,
    generate_particle_json,
)
from particle_maker.generators.particle_textures import (
    generate_particle_sprite_set, list_texture_styles, TEXTURE_STYLES,
)
from particle_maker.pipeline import ParticlePipeline, ParticleDefinition

# ── Constants ───────────────────────────────────────────────────
DEFAULT_OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output")
DEFAULT_MOD_ID = "kingdom20"
DEFAULT_PACKAGE = "kingdom.smp"

# ── Initialize MCP Server ──────────────────────────────────────
mcp = FastMCP("minecraft_model_maker_mcp")


# ═══════════════════════════════════════════════════════════════
# INPUT MODELS
# ═══════════════════════════════════════════════════════════════

class ListArchetypesInput(BaseModel):
    """Input for listing available archetypes."""
    model_config = ConfigDict(str_strip_whitespace=True)
    include_details: bool = Field(
        default=False,
        description="If true, include bone hierarchy and texture dimensions for each archetype"
    )


class GenerateMobInput(BaseModel):
    """Input for full mob asset generation."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    entity_name: str = Field(
        ..., description="Entity name in snake_case (e.g., 'dark_knight', 'frost_zombie')",
        min_length=1, max_length=50
    )
    display_name: Optional[str] = Field(
        default=None, description="Human-readable display name (e.g., 'Dark Knight'). Auto-generated from entity_name if omitted."
    )
    archetype: str = Field(
        default="standard",
        description="Model archetype: standard, slim, large, zombie, skeleton, creeper, villager, illager, iron_golem"
    )
    palette: str = Field(
        default="knight",
        description="Texture palette. For humanoids: dark_knight, knight, mage, undead, elemental. For mobs: matches archetype name."
    )
    mod_id: str = Field(default=DEFAULT_MOD_ID, description="Minecraft mod ID (e.g., 'kingdom20')")
    package: str = Field(default=DEFAULT_PACKAGE, description="Java package (e.g., 'kingdom.smp')")
    base_class: str = Field(default="Monster", description="NeoForge entity base class (Monster, PathfinderMob, etc.)")
    health: float = Field(default=20.0, description="Max health points", ge=1, le=1000)
    attack_damage: float = Field(default=3.0, description="Attack damage", ge=0, le=100)
    movement_speed: float = Field(default=0.25, description="Movement speed", ge=0.01, le=2.0)
    entity_width: float = Field(default=0.6, description="Hitbox width", ge=0.1, le=10.0)
    entity_height: float = Field(default=1.95, description="Hitbox height", ge=0.1, le=10.0)
    output_dir: Optional[str] = Field(
        default=None, description="Output directory path. Defaults to ./output/<entity_name>"
    )

    @field_validator("entity_name")
    @classmethod
    def validate_entity_name(cls, v: str) -> str:
        if not v.replace("_", "").isalnum():
            raise ValueError("entity_name must be alphanumeric with underscores only")
        return v.lower()

    @field_validator("archetype")
    @classmethod
    def validate_archetype(cls, v: str) -> str:
        available = list(ALL_ARCHETYPES.keys())
        if v not in available:
            raise ValueError(f"Unknown archetype '{v}'. Available: {', '.join(available)}")
        return v


class GenerateTextureInput(BaseModel):
    """Input for texture-only generation."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    archetype: str = Field(..., description="Model archetype name")
    palette: str = Field(default="knight", description="Texture palette name")
    output_path: Optional[str] = Field(default=None, description="Output file path for the PNG")
    upscale: int = Field(default=1, description="Upscale factor (1=actual resolution, 8=preview size)", ge=1, le=16)


class UVGuideInput(BaseModel):
    """Input for UV guide generation."""
    model_config = ConfigDict(str_strip_whitespace=True)
    archetype: str = Field(..., description="Model archetype name")


class GenerateGeoInput(BaseModel):
    """Input for .geo.json model generation."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    archetype: str = Field(..., description="Model archetype name")
    entity_name: str = Field(..., description="Entity name in snake_case")
    mod_id: str = Field(default=DEFAULT_MOD_ID, description="Mod ID")
    include_animations: bool = Field(default=True, description="Also generate .animation.json")


class GenerateJavaInput(BaseModel):
    """Input for Java class generation."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    entity_name: str = Field(..., description="Entity name in snake_case")
    mod_id: str = Field(default=DEFAULT_MOD_ID, description="Mod ID")
    package: str = Field(default=DEFAULT_PACKAGE, description="Java package")
    base_class: str = Field(default="Monster", description="Entity base class")
    health: float = Field(default=20.0, ge=1, le=1000)
    attack_damage: float = Field(default=3.0, ge=0, le=100)
    movement_speed: float = Field(default=0.25, ge=0.01, le=2.0)


# ═══════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════

def _resolve_painter(archetype_name: str, palette: str):
    """Determine which painter to use for a given archetype + palette."""
    if archetype_name in MOB_PAINTERS:
        return "mob", archetype_name
    elif palette in SMART_PALETTES:
        return "smart", palette
    else:
        return "flat", palette


def _save_texture(img, path: str):
    """Save a PIL image to disk."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)


# ═══════════════════════════════════════════════════════════════
# TOOLS
# ═══════════════════════════════════════════════════════════════

@mcp.tool(
    name="mm_list_archetypes",
    annotations={
        "title": "List Available Mob Archetypes",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
async def mm_list_archetypes(params: ListArchetypesInput) -> str:
    """List all available entity archetypes and texture palettes.

    Returns the set of model archetypes (standard, zombie, creeper, etc.)
    and available color palettes for texture generation. Use this to
    discover what the Model Maker can produce before calling generate tools.

    Args:
        params: ListArchetypesInput with optional include_details flag.

    Returns:
        str: JSON listing all archetypes, their texture sizes, and available palettes.
    """
    archetypes_info = {}
    for name, arch in ALL_ARCHETYPES.items():
        info = {
            "description": arch.description,
            "texture_size": f"{arch.texture_width}x{arch.texture_height}",
        }
        if params.include_details:
            info["bones"] = [
                {
                    "name": b.name,
                    "parent": b.parent,
                    "cubes": len(b.cubes),
                    "pivot": list(b.pivot),
                }
                for b in arch.bones
            ]
        archetypes_info[name] = info

    result = {
        "archetypes": archetypes_info,
        "humanoid_palettes": list_smart_palettes(),
        "mob_painters": list(MOB_PAINTERS.keys()),
        "flat_palettes": list_flat_palettes(),
    }
    return json.dumps(result, indent=2)


@mcp.tool(
    name="mm_generate_mob",
    annotations={
        "title": "Generate Complete Mob Assets",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
async def mm_generate_mob(params: GenerateMobInput) -> str:
    """Generate a complete set of entity assets for a NeoForge + Geckolib mob.

    Produces: .geo.json model, .animation.json, texture PNG, UV template,
    Entity/Model/Renderer Java classes, spawn egg, loot table, and lang entries.
    All files are written to the output directory.

    Args:
        params: GenerateMobInput with entity configuration.

    Returns:
        str: JSON summary of all generated files and their paths.
    """
    arch = get_archetype(params.archetype)
    out_dir = params.output_dir or os.path.join(DEFAULT_OUTPUT_DIR, params.entity_name)
    os.makedirs(out_dir, exist_ok=True)

    display_name = params.display_name or " ".join(w.capitalize() for w in params.entity_name.split("_"))
    generated = {}

    # 1. Geo model
    geo = generate_geo_json(arch, params.mod_id, params.entity_name)
    geo_path = os.path.join(out_dir, "assets", params.mod_id, "geo", f"{params.entity_name}.geo.json")
    os.makedirs(os.path.dirname(geo_path), exist_ok=True)
    with open(geo_path, "w") as f:
        json.dump(geo, f, indent=2)
    generated["geo_model"] = geo_path

    # 2. Animations
    anim = generate_animation_json(params.mod_id, params.entity_name)
    anim_path = os.path.join(out_dir, "assets", params.mod_id, "animations", f"{params.entity_name}.animation.json")
    os.makedirs(os.path.dirname(anim_path), exist_ok=True)
    with open(anim_path, "w") as f:
        json.dump(anim, f, indent=2)
    generated["animations"] = anim_path

    # 3. Texture
    painter_type, painter_key = _resolve_painter(params.archetype, params.palette)
    if painter_type == "mob":
        tex = paint_mob_texture(arch, painter_key)
    elif painter_type == "smart":
        tex = paint_smart_texture(arch, palette_name=painter_key)
    else:
        tex = generate_base_texture(arch, palette_name=painter_key)

    tex_path = os.path.join(out_dir, "assets", params.mod_id, "textures", "entity", f"{params.entity_name}.png")
    _save_texture(tex, tex_path)
    generated["texture"] = tex_path

    # 4. UV template
    uv_img = generate_uv_template(arch, scale=8)
    uv_path = os.path.join(out_dir, "_reference", f"{params.entity_name}_uv_template.png")
    _save_texture(uv_img, uv_path)
    generated["uv_template"] = uv_path

    # 5. Java classes
    pascal = "".join(w.capitalize() for w in params.entity_name.split("_"))

    entity_java = generate_entity_class(
        params.mod_id, params.entity_name, params.package,
        base_class=params.base_class,
        health=params.health,
        attack_damage=params.attack_damage,
        movement_speed=params.movement_speed,
    )
    entity_path = os.path.join(out_dir, "_java", "entity", f"{pascal}Entity.java")
    os.makedirs(os.path.dirname(entity_path), exist_ok=True)
    with open(entity_path, "w") as f:
        f.write(entity_java)
    generated["entity_class"] = entity_path

    model_java = generate_model_class(params.mod_id, params.entity_name, params.package)
    model_path = os.path.join(out_dir, "_java", "entity", "client", f"{pascal}Model.java")
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    with open(model_path, "w") as f:
        f.write(model_java)
    generated["model_class"] = model_path

    renderer_java = generate_renderer_class(params.mod_id, params.entity_name, params.package)
    renderer_path = os.path.join(out_dir, "_java", "entity", "client", f"{pascal}Renderer.java")
    with open(renderer_path, "w") as f:
        f.write(renderer_java)
    generated["renderer_class"] = renderer_path

    reg_java = generate_entity_registration(
        params.mod_id, params.entity_name, params.package,
        entity_width=params.entity_width, entity_height=params.entity_height,
    )
    reg_path = os.path.join(out_dir, "_java", f"{pascal}_registration.java")
    os.makedirs(os.path.dirname(reg_path), exist_ok=True)
    with open(reg_path, "w") as f:
        f.write(reg_java)
    generated["registration_snippet"] = reg_path

    # 6. Resource JSONs
    manifest = ResourceManifest(params.mod_id, params.entity_name)
    manifest.generate_all(geo, anim, display_name)
    for rel_path, content in manifest.files.items():
        if "geo/" in rel_path or "animations/" in rel_path:
            continue
        full_path = os.path.join(out_dir, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w") as f:
            f.write(content)
        generated[rel_path.split("/")[-1]] = full_path

    return json.dumps({
        "entity_name": params.entity_name,
        "display_name": display_name,
        "archetype": params.archetype,
        "palette": params.palette,
        "output_dir": out_dir,
        "files_generated": len(generated),
        "files": generated,
    }, indent=2)


@mcp.tool(
    name="mm_generate_texture",
    annotations={
        "title": "Generate Mob Texture",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
async def mm_generate_texture(params: GenerateTextureInput) -> str:
    """Generate a texture PNG for a given archetype and palette.

    Produces a UV-correct texture image using the smart painter system.
    Can output at actual MC resolution or upscaled for preview.

    Args:
        params: GenerateTextureInput with archetype, palette, and output options.

    Returns:
        str: JSON with output path and texture dimensions.
    """
    from PIL import Image

    arch = get_archetype(params.archetype)
    painter_type, painter_key = _resolve_painter(params.archetype, params.palette)

    if painter_type == "mob":
        tex = paint_mob_texture(arch, painter_key)
    elif painter_type == "smart":
        tex = paint_smart_texture(arch, palette_name=painter_key)
    else:
        tex = generate_base_texture(arch, palette_name=painter_key)

    if params.upscale > 1:
        tex = tex.resize((tex.width * params.upscale, tex.height * params.upscale), Image.NEAREST)

    out_path = params.output_path or os.path.join(
        DEFAULT_OUTPUT_DIR, f"{params.archetype}_{params.palette}.png"
    )
    _save_texture(tex, out_path)

    return json.dumps({
        "path": out_path,
        "archetype": params.archetype,
        "palette": params.palette,
        "dimensions": f"{tex.width}x{tex.height}",
        "base_dimensions": f"{arch.texture_width}x{arch.texture_height}",
        "upscale": params.upscale,
    }, indent=2)


@mcp.tool(
    name="mm_get_uv_guide",
    annotations={
        "title": "Get UV Coordinate Guide",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
async def mm_get_uv_guide(params: UVGuideInput) -> str:
    """Get a text-based UV coordinate guide for an archetype.

    Returns exact pixel coordinates for every face of every bone.
    Useful as a reference when hand-painting textures or prompting
    image generation models.

    Args:
        params: UVGuideInput with archetype name.

    Returns:
        str: Human-readable UV coordinate reference.
    """
    arch = get_archetype(params.archetype)
    return generate_uv_guide(arch)


@mcp.tool(
    name="mm_generate_geo_model",
    annotations={
        "title": "Generate Geckolib Geometry Model",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
async def mm_generate_geo_model(params: GenerateGeoInput) -> str:
    """Generate a .geo.json model file (and optionally .animation.json).

    Returns GeckoLib-compatible `.geo.json` geometry for NeoForge.

    Args:
        params: GenerateGeoInput with archetype, entity name, and mod ID.

    Returns:
        str: JSON containing the geo model (and animations if requested).
    """
    arch = get_archetype(params.archetype)
    geo = generate_geo_json(arch, params.mod_id, params.entity_name)

    result = {"geo_json": geo}
    if params.include_animations:
        anim = generate_animation_json(params.mod_id, params.entity_name)
        result["animation_json"] = anim

    return json.dumps(result, indent=2)


@mcp.tool(
    name="mm_generate_java",
    annotations={
        "title": "Generate Entity Java Classes",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
async def mm_generate_java(params: GenerateJavaInput) -> str:
    """Generate NeoForge + Geckolib Java classes for an entity.

    Produces Entity, Model, and Renderer classes plus a registration snippet.

    Args:
        params: GenerateJavaInput with entity name, mod ID, package, and stats.

    Returns:
        str: JSON containing all Java source files as strings.
    """
    entity = generate_entity_class(
        params.mod_id, params.entity_name, params.package,
        base_class=params.base_class,
        health=params.health,
        attack_damage=params.attack_damage,
        movement_speed=params.movement_speed,
    )
    model = generate_model_class(params.mod_id, params.entity_name, params.package)
    renderer = generate_renderer_class(params.mod_id, params.entity_name, params.package)
    registration = generate_entity_registration(params.mod_id, params.entity_name, params.package)

    pascal = "".join(w.capitalize() for w in params.entity_name.split("_"))

    return json.dumps({
        f"{pascal}Entity.java": entity,
        f"{pascal}Model.java": model,
        f"{pascal}Renderer.java": renderer,
        "registration_snippet.java": registration,
    }, indent=2)


# ═══════════════════════════════════════════════════════════════
# PARTICLE MAKER INPUT MODELS
# ═══════════════════════════════════════════════════════════════

class ListParticlesInput(BaseModel):
    """Input for listing particle info."""
    model_config = ConfigDict(str_strip_whitespace=True)
    category: Optional[str] = Field(
        default=None,
        description="Filter by category (fire, magic, dust, combat, environmental, block, entity, explosion, drip, sculk, note). None = all."
    )
    include_vanilla_details: bool = Field(default=False, description="Include full vanilla particle properties")


class DescribeSpellInput(BaseModel):
    """Input for getting spell recommendations."""
    model_config = ConfigDict(str_strip_whitespace=True)
    description: str = Field(..., description="Natural language description of the spell effect (e.g., 'fire explosion', 'arcane beam', 'healing aura')")
    element: Optional[str] = Field(default=None, description="Spell element: fire, ice, lightning, nature, dark, holy, arcane, blood, void, wind")


class GenerateSpellInput(BaseModel):
    """Input for generating a spell effect."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    spell_name: str = Field(..., description="Spell name in snake_case (e.g., 'arcane_blast')", min_length=1, max_length=50)
    description: str = Field(default="", description="Human-readable description of the spell")
    element: str = Field(default="arcane", description="Spell element for color theming")
    layers: List[dict] = Field(
        ..., description="List of spell layers. Each layer: {formation, particle_id, formation_params, spawn_interval_ticks, duration_ticks, delay_ticks, dust_scale}"
    )
    mod_id: str = Field(default=DEFAULT_MOD_ID)
    package: str = Field(default=DEFAULT_PACKAGE)
    output_dir: Optional[str] = Field(default=None, description="Output directory")


class GenerateParticleTypeInput(BaseModel):
    """Input for generating a custom particle type."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    particle_name: str = Field(..., description="Particle name in snake_case", min_length=1, max_length=50)
    style: str = Field(default="glow", description="Texture style: glow, spark, rune, smoke, ring, dot, cross, diamond")
    color_r: float = Field(default=1.0, ge=0, le=1, description="Red (0-1)")
    color_g: float = Field(default=1.0, ge=0, le=1, description="Green (0-1)")
    color_b: float = Field(default=1.0, ge=0, le=1, description="Blue (0-1)")
    fade_r: Optional[float] = Field(default=None, ge=0, le=1)
    fade_g: Optional[float] = Field(default=None, ge=0, le=1)
    fade_b: Optional[float] = Field(default=None, ge=0, le=1)
    frame_count: int = Field(default=4, ge=1, le=8, description="Animation frames")
    render_type: str = Field(default="PARTICLE_SHEET_TRANSLUCENT", description="PARTICLE_SHEET_OPAQUE, PARTICLE_SHEET_TRANSLUCENT, or PARTICLE_SHEET_LIT")
    emits_light: bool = Field(default=False)
    has_gravity: bool = Field(default=False)
    lifetime_min: int = Field(default=10, ge=1)
    lifetime_max: int = Field(default=30, ge=1)
    scale: float = Field(default=0.3, ge=0.05, le=5.0)
    custom_color_data: bool = Field(default=False, description="If True, particle accepts RGB color at spawn time via custom ParticleOptions")
    mod_id: str = Field(default=DEFAULT_MOD_ID)
    package: str = Field(default=DEFAULT_PACKAGE)
    output_dir: Optional[str] = Field(default=None)


class PreviewFormationInput(BaseModel):
    """Input for previewing a formation."""
    model_config = ConfigDict(str_strip_whitespace=True)
    formation: str = Field(..., description="Formation name")
    count: int = Field(default=20, ge=1, le=200)
    params: dict = Field(default_factory=dict, description="Formation parameters (radius, height, turns, etc.)")


# ═══════════════════════════════════════════════════════════════
# PARTICLE MAKER TOOLS
# ═══════════════════════════════════════════════════════════════

@mcp.tool(
    name="pm_list_particles",
    annotations={
        "title": "List Particles, Elements & Formations",
        "readOnlyHint": True, "destructiveHint": False,
        "idempotentHint": True, "openWorldHint": False,
    },
)
async def pm_list_particles(params: ListParticlesInput) -> str:
    """List vanilla particles, spell elements, formations, and texture styles.

    Use this to discover what's available before generating spell effects.
    """
    result = {}

    # Formations
    result["formations"] = {
        name: {"description": spec.description, "category": spec.category,
               "typical_count": spec.typical_particles, "animated": spec.animated}
        for name, spec in FORMATION_SPECS.items()
    }

    # Elements
    result["spell_elements"] = {
        name: {"dust_color": list(elem["dust_color"]), "primary_particle": elem["primary"],
               "secondary_particle": elem["secondary"]}
        for name, elem in SPELL_ELEMENTS.items()
    }

    # Texture styles
    result["texture_styles"] = TEXTURE_STYLES

    # Vanilla particles
    if params.category:
        particles = particles_by_category(params.category)
    else:
        particles = list(VANILLA_PARTICLES.values())

    if params.include_vanilla_details:
        result["vanilla_particles"] = {
            p.id: {
                "category": p.category, "description": p.description,
                "animated": p.animated, "custom_color": p.custom_color,
                "emits_light": p.emits_light, "has_gravity": p.has_gravity,
                "default_lifetime": p.default_lifetime_ticks,
                "render_type": p.render_type, "notes": p.notes,
            }
            for p in particles
        }
    else:
        result["vanilla_particles"] = {p.id: p.description for p in particles}

    result["categories"] = CATEGORIES

    return json.dumps(result, indent=2)


@mcp.tool(
    name="pm_describe_spell",
    annotations={
        "title": "Get Spell Effect Recommendations",
        "readOnlyHint": True, "destructiveHint": False,
        "idempotentHint": True, "openWorldHint": False,
    },
)
async def pm_describe_spell(params: DescribeSpellInput) -> str:
    """Given a natural language spell description, recommend particles and formations.

    Returns suggested layers with formations, particles, colors, and timing.
    """
    desc = params.description.lower()
    element = params.element or _guess_element(desc)
    elem_data = SPELL_ELEMENTS.get(element, SPELL_ELEMENTS["arcane"])

    recommendations = {
        "element": element,
        "element_colors": {
            "dust_color": list(elem_data["dust_color"]),
            "transition_to": list(elem_data.get("transition_to", elem_data["dust_color"])),
        },
        "recommended_particles": {
            "primary": elem_data["primary"],
            "secondary": elem_data["secondary"],
            "accent": elem_data["accent"],
            "dust": "minecraft:dust",
            "dust_transition": "minecraft:dust_color_transition",
        },
        "layers": [],
    }

    # Infer formations from description
    layers = _infer_layers(desc, element, elem_data)
    recommendations["layers"] = layers
    recommendations["usage_example"] = _gen_usage_example(layers, element)

    return json.dumps(recommendations, indent=2)


def _guess_element(desc: str) -> str:
    """Guess spell element from description keywords."""
    mapping = {
        "fire": ["fire", "flame", "burn", "inferno", "blaze", "scorch", "meteor", "molten"],
        "ice": ["ice", "frost", "freeze", "cold", "blizzard", "snow", "chill", "glacial"],
        "lightning": ["lightning", "thunder", "electric", "shock", "bolt", "storm", "spark"],
        "nature": ["nature", "heal", "vine", "leaf", "tree", "bloom", "growth", "life"],
        "dark": ["dark", "shadow", "necro", "death", "curse", "wither", "drain", "decay"],
        "holy": ["holy", "light", "divine", "smite", "radiant", "purify", "bless", "sacred"],
        "arcane": ["arcane", "magic", "mana", "enchant", "mystic", "spell", "rune"],
        "blood": ["blood", "crimson", "sanguine", "hemorrhage", "gore"],
        "void": ["void", "ender", "dimension", "warp", "teleport", "portal", "rift"],
        "wind": ["wind", "air", "gust", "tornado", "cyclone", "breeze"],
    }
    for element, keywords in mapping.items():
        if any(kw in desc for kw in keywords):
            return element
    return "arcane"


def _infer_layers(desc: str, element: str, elem_data: dict) -> list:
    """Infer spell layers from description."""
    layers = []

    # Map description keywords to formations
    formation_keywords = {
        "beam": "beam", "ray": "beam", "laser": "beam",
        "explosion": "explosion_burst", "burst": "explosion_burst", "blast": "explosion_burst",
        "ring": "ring", "circle": "ring", "halo": "ring",
        "vortex": "vortex", "tornado": "vortex", "cyclone": "vortex", "whirlwind": "vortex",
        "spiral": "helix", "helix": "helix", "dna": "double_helix",
        "shield": "dome", "barrier": "dome", "dome": "dome", "protect": "dome",
        "aura": "aura", "buff": "aura", "ambient": "aura",
        "wave": "shockwave", "pulse": "shockwave", "shockwave": "shockwave",
        "rune": "rune_circle", "sigil": "rune_circle", "pentagram": "rune_circle", "glyph": "rune_circle",
        "lightning": "lightning", "bolt": "lightning", "chain": "lightning",
        "meteor": "meteor_trail", "comet": "meteor_trail", "projectile": "meteor_trail",
        "fountain": "fountain", "spray": "fountain", "geyser": "fountain",
        "orbit": "orbit", "revolve": "orbit",
        "cone": "breath_cone", "breath": "breath_cone", "dragon": "breath_cone",
        "crack": "ground_crack", "fissure": "ground_crack", "earthquake": "ground_crack",
        "wing": "wings", "angel": "wings",
        "sphere": "sphere_surface", "ball": "sphere_surface", "orb": "sphere_surface",
    }

    matched_formations = []
    for kw, formation in formation_keywords.items():
        if kw in desc and formation not in matched_formations:
            matched_formations.append(formation)

    if not matched_formations:
        matched_formations = ["explosion_burst"]

    # Build layers
    for i, formation in enumerate(matched_formations[:4]):
        spec = FORMATION_SPECS.get(formation, FORMATION_SPECS["explosion_burst"])
        layer = {
            "formation": formation,
            "particle_id": elem_data["primary"] if i == 0 else ("minecraft:dust" if i == 1 else elem_data["secondary"]),
            "formation_params": {"count": spec.typical_particles},
            "spawn_interval_ticks": 1 if i == 0 else (i + 1),
            "duration_ticks": 20 + i * 10,
            "delay_ticks": i * 3,
            "dust_scale": 1.0,
        }
        # Add formation-specific params
        if formation in ("ring", "orbit", "shockwave", "rune_circle", "dome", "sphere_surface"):
            layer["formation_params"]["radius"] = 1.5 + i * 0.5
        if formation in ("helix", "double_helix", "vortex", "fountain", "cylinder"):
            layer["formation_params"]["height"] = 3.0
        if formation in ("helix", "double_helix", "vortex"):
            layer["formation_params"]["turns"] = 2.0
        if formation in ("beam", "breath_cone", "meteor_trail"):
            layer["formation_params"]["length"] = 5.0
        if formation == "explosion_burst":
            layer["formation_params"]["speed"] = 0.3
        if formation == "rune_circle":
            layer["formation_params"]["points_count"] = 5

        layers.append(layer)

    # Always add a dust accent layer
    layers.append({
        "formation": "aura" if "aura" not in matched_formations else "ring",
        "particle_id": "minecraft:dust",
        "element": element,
        "formation_params": {"count": 6, "radius": 0.8},
        "spawn_interval_ticks": 3,
        "duration_ticks": 30,
        "delay_ticks": 0,
        "dust_scale": 0.8,
    })

    return layers


def _gen_usage_example(layers: list, element: str) -> str:
    """Generate a usage example for pm_generate_spell."""
    return json.dumps({
        "tool": "pm_generate_spell",
        "args": {
            "spell_name": f"{element}_effect",
            "element": element,
            "layers": layers,
        }
    }, indent=2)


@mcp.tool(
    name="pm_generate_spell",
    annotations={
        "title": "Generate Spell Effect Java Code",
        "readOnlyHint": False, "destructiveHint": False,
        "idempotentHint": True, "openWorldHint": False,
    },
)
async def pm_generate_spell(params: GenerateSpellInput) -> str:
    """Generate complete Java spell effect class from layer definitions.

    Each layer defines a formation + particle combination with timing.
    The output is a ready-to-use Java class with tick-driven animation.
    """
    spell = SpellEffect(
        name=params.spell_name,
        element=params.element,
        description=params.description,
    )

    for layer_data in params.layers:
        layer = SpellLayer(
            formation=layer_data["formation"],
            particle_id=layer_data.get("particle_id", "minecraft:dust"),
            element=layer_data.get("element", params.element),
            formation_params=layer_data.get("formation_params", {}),
            spawn_interval_ticks=layer_data.get("spawn_interval_ticks", 1),
            duration_ticks=layer_data.get("duration_ticks", 20),
            delay_ticks=layer_data.get("delay_ticks", 0),
            dust_scale=layer_data.get("dust_scale", 1.0),
        )
        spell.add_layer(layer)

    java_code = generate_spell_effect_class(spell, params.mod_id, params.package)

    out_dir = params.output_dir or os.path.join(DEFAULT_OUTPUT_DIR, params.spell_name)
    os.makedirs(out_dir, exist_ok=True)
    pascal = "".join(w.capitalize() for w in params.spell_name.split("_"))
    java_path = os.path.join(out_dir, f"{pascal}Effect.java")
    with open(java_path, "w") as f:
        f.write(java_code)

    return json.dumps({
        "spell_name": params.spell_name,
        "element": params.element,
        "layers": len(params.layers),
        "java_file": java_path,
        "java_code": java_code,
    }, indent=2)


@mcp.tool(
    name="pm_generate_particle_type",
    annotations={
        "title": "Generate Custom Particle Type",
        "readOnlyHint": False, "destructiveHint": False,
        "idempotentHint": True, "openWorldHint": False,
    },
)
async def pm_generate_particle_type(params: GenerateParticleTypeInput) -> str:
    """Generate a complete custom particle type: Java class, textures, JSON, registration.

    Creates all files needed to add a new particle to your NeoForge mod.
    """
    pipeline = ParticlePipeline(mod_id=params.mod_id, package=params.package)

    fade_color = None
    if params.fade_r is not None and params.fade_g is not None and params.fade_b is not None:
        fade_color = (params.fade_r, params.fade_g, params.fade_b)

    pipeline.add_particle(
        params.particle_name,
        style=params.style,
        color=(params.color_r, params.color_g, params.color_b),
        fade_color=fade_color,
        frame_count=params.frame_count,
        render_type=params.render_type,
        emits_light=params.emits_light,
        has_gravity=params.has_gravity,
        lifetime_min=params.lifetime_min,
        lifetime_max=params.lifetime_max,
        scale=params.scale,
        custom_color_data=params.custom_color_data,
    )

    out_dir = params.output_dir or os.path.join(DEFAULT_OUTPUT_DIR, params.particle_name)
    result = pipeline.generate_all(out_dir)

    return json.dumps({
        "particle_name": params.particle_name,
        "style": params.style,
        "files_generated": len(result),
        "files": result,
        "output_dir": out_dir,
    }, indent=2)


@mcp.tool(
    name="pm_preview_formation",
    annotations={
        "title": "Preview Particle Formation",
        "readOnlyHint": True, "destructiveHint": False,
        "idempotentHint": True, "openWorldHint": False,
    },
)
async def pm_preview_formation(params: PreviewFormationInput) -> str:
    """Preview a formation's point distribution in 3D space.

    Returns the (x, y, z, vx, vy, vz) coordinates for visual preview.
    Useful for understanding what a formation looks like before using it in a spell.
    """
    fn = get_formation(params.formation)
    spec = get_formation_spec(params.formation)

    # Call with count + any extra params
    kwargs = {"count": params.count}
    kwargs.update(params.params)
    try:
        points = fn(**kwargs)
    except TypeError:
        # Some formations have different signatures
        points = fn(params.count)

    formatted = [
        {"x": round(p[0], 3), "y": round(p[1], 3), "z": round(p[2], 3),
         "vx": round(p[3], 4), "vy": round(p[4], 4), "vz": round(p[5], 4)}
        for p in points
    ]

    return json.dumps({
        "formation": params.formation,
        "description": spec.description,
        "category": spec.category,
        "point_count": len(formatted),
        "points": formatted,
        "bounds": {
            "min_x": round(min(p[0] for p in points), 3),
            "max_x": round(max(p[0] for p in points), 3),
            "min_y": round(min(p[1] for p in points), 3),
            "max_y": round(max(p[1] for p in points), 3),
            "min_z": round(min(p[2] for p in points), 3),
            "max_z": round(max(p[2] for p in points), 3),
        }
    }, indent=2)


# ═══════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    mcp.run()
