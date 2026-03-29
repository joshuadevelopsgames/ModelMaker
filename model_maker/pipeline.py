"""
Main Pipeline — Orchestrates the full asset generation workflow.

Usage:
    from model_maker.pipeline import MobPipeline

    pipeline = MobPipeline(
        mod_id="kingdom20",
        package="kingdom.smp",
        entity_name="dark_knight",
        display_name="Dark Knight",
        archetype="standard",
        palette="knight",
    )
    pipeline.generate_all("./output")
"""

import json
import os
from pathlib import Path

from .knowledge.entity_types import get_archetype
from .knowledge.humanoid import EntityArchetype
from .generators.geo_model import generate_geo_json, generate_animation_json
from .generators.uv_template import generate_uv_template, generate_uv_guide
from .generators.texture import generate_base_texture, list_palettes
from .generators.java_code import (
    generate_entity_class,
    generate_model_class,
    generate_renderer_class,
    generate_entity_registration,
)
from .generators.resources import ResourceManifest


class MobPipeline:
    """
    End-to-end asset generation pipeline for a single mob.

    Generates:
    - .geo.json model file (GeckoLib JSON geometry)
    - .animation.json with idle/walk/attack animations
    - UV template PNG (labeled, scaled up for readability)
    - Base texture PNG (actual MC resolution with programmatic art)
    - Entity Java class (extends Monster + GeoEntity)
    - Model Java class (extends GeoModel)
    - Renderer Java class (extends GeoEntityRenderer)
    - Registration snippet
    - Spawn egg item/model JSONs
    - Loot table
    - Lang entries
    - UV guide text file
    """

    def __init__(
        self,
        mod_id: str,
        package: str,
        entity_name: str,
        display_name: str = None,
        archetype: str = "standard",
        palette: str = "neutral",
        custom_palette: dict = None,
        base_class: str = "Monster",
        health: float = 20.0,
        attack_damage: float = 3.0,
        movement_speed: float = 0.25,
        entity_width: float = 0.6,
        entity_height: float = 1.95,
        shadow_radius: float = 0.5,
        drops: list[dict] = None,
    ):
        self.mod_id = mod_id
        self.package = package
        self.entity_name = entity_name
        self.display_name = display_name or self._to_title(entity_name)
        self.archetype_name = archetype
        self.archetype: EntityArchetype = get_archetype(archetype)
        self.palette = palette
        self.custom_palette = custom_palette
        self.base_class = base_class
        self.health = health
        self.attack_damage = attack_damage
        self.movement_speed = movement_speed
        self.entity_width = entity_width
        self.entity_height = entity_height
        self.shadow_radius = shadow_radius
        self.drops = drops

    @staticmethod
    def _to_title(snake: str) -> str:
        return " ".join(w.capitalize() for w in snake.split("_"))

    def generate_all(self, output_dir: str) -> dict[str, str]:
        """
        Generate all assets and write them to output_dir.

        Returns dict mapping relative paths to descriptions.
        """
        out = Path(output_dir)
        generated = {}

        # ── 1. Geo Model JSON ────────────────────────────────────
        geo = generate_geo_json(self.archetype, self.mod_id, self.entity_name)
        geo_path = out / "assets" / self.mod_id / "geo" / f"{self.entity_name}.geo.json"
        self._write_json(geo_path, geo)
        generated[str(geo_path)] = "Geckolib geometry model"

        # ── 2. Animation JSON ────────────────────────────────────
        anim = generate_animation_json(self.mod_id, self.entity_name)
        anim_path = out / "assets" / self.mod_id / "animations" / f"{self.entity_name}.animation.json"
        self._write_json(anim_path, anim)
        generated[str(anim_path)] = "Idle/walk/attack animations"

        # ── 3. UV Template (scaled up, labeled) ──────────────────
        template_img = generate_uv_template(self.archetype, scale=8, show_labels=True)
        template_path = out / "_reference" / f"{self.entity_name}_uv_template.png"
        self._write_image(template_path, template_img)
        generated[str(template_path)] = "UV template (labeled reference)"

        # ── 4. UV Guide (text) ───────────────────────────────────
        guide = generate_uv_guide(self.archetype)
        guide_path = out / "_reference" / f"{self.entity_name}_uv_guide.txt"
        self._write_text(guide_path, guide)
        generated[str(guide_path)] = "UV coordinate guide"

        # ── 5. Base Texture (actual resolution) ──────────────────
        texture_img = generate_base_texture(
            self.archetype,
            palette_name=self.palette,
            custom_palette=self.custom_palette,
        )
        texture_path = out / "assets" / self.mod_id / "textures" / "entity" / f"{self.entity_name}.png"
        self._write_image(texture_path, texture_img)
        generated[str(texture_path)] = "Base texture (programmatic)"

        # ── 6. Java: Entity Class ────────────────────────────────
        entity_java = generate_entity_class(
            self.mod_id, self.entity_name, self.package,
            base_class=self.base_class,
            health=self.health,
            attack_damage=self.attack_damage,
            movement_speed=self.movement_speed,
        )
        java_path = out / "_java" / "entity" / f"{self._pascal()}Entity.java"
        self._write_text(java_path, entity_java)
        generated[str(java_path)] = "Entity class (GeoEntity)"

        # ── 7. Java: Model Class ─────────────────────────────────
        model_java = generate_model_class(self.mod_id, self.entity_name, self.package)
        model_path = out / "_java" / "entity" / "client" / f"{self._pascal()}Model.java"
        self._write_text(model_path, model_java)
        generated[str(model_path)] = "GeoModel class"

        # ── 8. Java: Renderer Class ──────────────────────────────
        renderer_java = generate_renderer_class(
            self.mod_id, self.entity_name, self.package,
            shadow_radius=self.shadow_radius,
        )
        renderer_path = out / "_java" / "entity" / "client" / f"{self._pascal()}Renderer.java"
        self._write_text(renderer_path, renderer_java)
        generated[str(renderer_path)] = "GeoEntityRenderer class"

        # ── 9. Registration Snippet ──────────────────────────────
        reg_snippet = generate_entity_registration(
            self.mod_id, self.entity_name, self.package,
            entity_width=self.entity_width,
            entity_height=self.entity_height,
        )
        reg_path = out / "_java" / f"{self._pascal()}_registration_snippet.java"
        self._write_text(reg_path, reg_snippet)
        generated[str(reg_path)] = "Registration code snippet"

        # ── 10. Resource JSONs ───────────────────────────────────
        manifest = ResourceManifest(self.mod_id, self.entity_name)
        manifest.generate_all(geo, anim, self.display_name, self.drops)

        for rel_path, content in manifest.files.items():
            # Skip geo/anim (already written above)
            if "geo/" in rel_path or "animations/" in rel_path:
                continue
            full_path = out / rel_path
            self._write_text(full_path, content)
            generated[str(full_path)] = f"Resource: {rel_path.split('/')[-1]}"

        return generated

    def _pascal(self) -> str:
        return "".join(w.capitalize() for w in self.entity_name.split("_"))

    @staticmethod
    def _write_json(path: Path, data: dict):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    @staticmethod
    def _write_text(path: Path, content: str):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(content)

    @staticmethod
    def _write_image(path: Path, img):
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(str(path))

    def summary(self) -> str:
        """Print a human-readable summary of what will be generated."""
        lines = [
            f"Mob Pipeline: {self.display_name}",
            f"  Mod ID:     {self.mod_id}",
            f"  Entity:     {self.entity_name}",
            f"  Archetype:  {self.archetype_name} ({self.archetype.texture_width}x{self.archetype.texture_height})",
            f"  Palette:    {self.palette}",
            f"  Base class: {self.base_class}",
            f"  Stats:      HP={self.health}, ATK={self.attack_damage}, SPD={self.movement_speed}",
            f"  Size:       {self.entity_width}x{self.entity_height}",
        ]
        return "\n".join(lines)
