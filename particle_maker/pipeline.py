"""
Particle Maker pipeline — orchestrates all generators.

Usage:
    pipeline = ParticlePipeline(mod_id="kingdom20", package="kingdom.smp")

    # Register a custom particle type
    pipeline.add_particle("magic_dust", style="glow", color=(0.3, 0.6, 1.0))

    # Define a spell effect
    spell = SpellEffect("arcane_blast", element="arcane", description="Burst of arcane energy")
    spell.add_layer(SpellLayer("explosion_burst", particle_id="minecraft:dust",
                               element="arcane", formation_params={"count": 40, "speed": 0.3}))
    spell.add_layer(SpellLayer("ring", particle_id="minecraft:enchant",
                               formation_params={"count": 20, "radius": 1.5},
                               spawn_interval_ticks=2, duration_ticks=20))
    pipeline.add_spell(spell)

    # Generate everything
    manifest = pipeline.generate_all("output/arcane_blast")
"""

import os
import json
from typing import List, Optional, Tuple

from .knowledge.vanilla_particles import SPELL_ELEMENTS, VANILLA_PARTICLES
from .knowledge.formations import FORMATIONS, FORMATION_SPECS
from .generators.java_particles import (
    generate_particle_class,
    generate_color_particle_class,
    generate_particle_registration,
    generate_client_events,
    generate_particle_json,
)
from .generators.spell_codegen import SpellEffect, SpellLayer, generate_spell_effect_class
from .generators.particle_textures import (
    generate_particle_sprite_set,
    list_texture_styles,
)


class ParticleDefinition:
    """A custom particle type to be registered in the mod."""
    def __init__(
        self,
        name: str,
        style: str = "glow",
        color: Tuple[float, float, float] = (1.0, 1.0, 1.0),
        fade_color: Optional[Tuple[float, float, float]] = None,
        frame_count: int = 4,
        render_type: str = "PARTICLE_SHEET_TRANSLUCENT",
        emits_light: bool = False,
        has_gravity: bool = False,
        gravity_value: float = 0.0,
        friction: float = 0.96,
        lifetime_min: int = 10,
        lifetime_max: int = 30,
        scale: float = 0.3,
        custom_color_data: bool = False,
        override_limiter: bool = False,
    ):
        self.name = name
        self.style = style
        self.color = color
        self.fade_color = fade_color
        self.frame_count = frame_count
        self.render_type = render_type
        self.emits_light = emits_light
        self.has_gravity = has_gravity
        self.gravity_value = gravity_value
        self.friction = friction
        self.lifetime_min = lifetime_min
        self.lifetime_max = lifetime_max
        self.scale = scale
        self.custom_color_data = custom_color_data
        self.override_limiter = override_limiter


class ParticlePipeline:
    """Orchestrates particle + spell effect generation."""

    def __init__(self, mod_id: str = "kingdom20", package: str = "kingdom.smp"):
        self.mod_id = mod_id
        self.package = package
        self.particles: List[ParticleDefinition] = []
        self.spells: List[SpellEffect] = []

    def add_particle(self, name: str, **kwargs) -> "ParticlePipeline":
        """Register a custom particle type."""
        self.particles.append(ParticleDefinition(name=name, **kwargs))
        return self

    def add_spell(self, spell: SpellEffect) -> "ParticlePipeline":
        """Add a spell effect definition."""
        self.spells.append(spell)
        return self

    def generate_all(self, output_dir: str) -> dict:
        """Generate all files: particle types, textures, spell effects.

        Returns manifest dict of all generated files.
        """
        os.makedirs(output_dir, exist_ok=True)
        generated = {}

        # 1. Custom particle types
        if self.particles:
            generated.update(self._gen_particles(output_dir))

        # 2. Spell effect classes
        for spell in self.spells:
            generated.update(self._gen_spell(spell, output_dir))

        # 3. Summary
        summary_path = os.path.join(output_dir, "_manifest.json")
        with open(summary_path, "w") as f:
            json.dump({
                "mod_id": self.mod_id,
                "package": self.package,
                "custom_particles": [p.name for p in self.particles],
                "spell_effects": [s.name for s in self.spells],
                "files": generated,
            }, f, indent=2)
        generated["manifest"] = summary_path

        return generated

    def _gen_particles(self, output_dir: str) -> dict:
        """Generate all custom particle type files."""
        generated = {}
        pkg_path = self.package.replace(".", "/")

        # Registration class
        reg_data = [
            {"name": p.name, "custom_data": p.custom_color_data, "override_limiter": p.override_limiter}
            for p in self.particles
        ]
        reg_code = generate_particle_registration(self.mod_id, self.package, reg_data)
        reg_path = os.path.join(output_dir, "_java", "init", "ModParticles.java")
        os.makedirs(os.path.dirname(reg_path), exist_ok=True)
        with open(reg_path, "w") as f:
            f.write(reg_code)
        generated["ModParticles.java"] = reg_path

        # Client events
        events_code = generate_client_events(self.mod_id, self.package, reg_data)
        events_path = os.path.join(output_dir, "_java", "client", "ClientParticleEvents.java")
        os.makedirs(os.path.dirname(events_path), exist_ok=True)
        with open(events_path, "w") as f:
            f.write(events_code)
        generated["ClientParticleEvents.java"] = events_path

        # Per-particle files
        for p in self.particles:
            pascal = "".join(w.capitalize() for w in p.name.split("_"))

            # Java particle class
            if p.custom_color_data:
                java_code = generate_color_particle_class(
                    self.mod_id, p.name, self.package,
                    render_type=p.render_type,
                    gravity_value=p.gravity_value,
                    friction_value=p.friction,
                    emits_light=p.emits_light,
                    lifetime_min=p.lifetime_min,
                    lifetime_max=p.lifetime_max,
                    initial_scale=p.scale,
                )
            else:
                java_code = generate_particle_class(
                    self.mod_id, p.name, self.package,
                    render_type=p.render_type,
                    has_gravity=p.has_gravity,
                    gravity_value=p.gravity_value,
                    friction_value=p.friction,
                    emits_light=p.emits_light,
                    lifetime_min=p.lifetime_min,
                    lifetime_max=p.lifetime_max,
                    initial_scale=p.scale,
                    alpha_fade=True,
                )

            java_path = os.path.join(output_dir, "_java", "particle", f"{pascal}Particle.java")
            os.makedirs(os.path.dirname(java_path), exist_ok=True)
            with open(java_path, "w") as f:
                f.write(java_code)
            generated[f"{pascal}Particle.java"] = java_path

            # Particle JSON definition
            json_def = generate_particle_json(self.mod_id, p.name, p.frame_count)
            json_path = os.path.join(output_dir, "assets", self.mod_id, "particles", f"{p.name}.json")
            os.makedirs(os.path.dirname(json_path), exist_ok=True)
            with open(json_path, "w") as f:
                f.write(json_def)
            generated[f"{p.name}.json"] = json_path

            # Sprite textures
            tex_dir = os.path.join(output_dir, "assets", self.mod_id, "textures", "particle")
            paths = generate_particle_sprite_set(
                p.name,
                style=p.style,
                color=p.color,
                fade_color=p.fade_color,
                frame_count=p.frame_count,
                output_dir=tex_dir,
            )
            for tp in paths:
                generated[os.path.basename(tp)] = tp

        return generated

    def _gen_spell(self, spell: SpellEffect, output_dir: str) -> dict:
        """Generate spell effect Java class."""
        generated = {}
        pascal = "".join(w.capitalize() for w in spell.name.split("_"))

        java_code = generate_spell_effect_class(spell, self.mod_id, self.package)
        java_path = os.path.join(output_dir, "_java", "effect", f"{pascal}Effect.java")
        os.makedirs(os.path.dirname(java_path), exist_ok=True)
        with open(java_path, "w") as f:
            f.write(java_code)
        generated[f"{pascal}Effect.java"] = java_path

        return generated
