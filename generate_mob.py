#!/usr/bin/env python3
"""
generate_mob.py — Main entry point for the Minecraft Model Maker.

Generates a complete set of entity assets for a NeoForge + Geckolib mod.

Usage:
    python generate_mob.py

Edit the configuration below or import MobPipeline for programmatic use.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from model_maker.pipeline import MobPipeline
from model_maker.knowledge.entity_types import list_archetypes
from model_maker.generators.texture import list_palettes


def main():
    print("=" * 60)
    print("  MINECRAFT MODEL MAKER — Entity Asset Generator")
    print("  NeoForge + Geckolib Pipeline")
    print("=" * 60)
    print()

    # ═══════════════════════════════════════════════════════════
    # CONFIGURE YOUR MOB HERE
    # ═══════════════════════════════════════════════════════════

    pipeline = MobPipeline(
        # ── Mod identity ──
        mod_id="kingdom20",
        package="kingdom.smp",

        # ── Entity identity ──
        entity_name="dark_knight",
        display_name="Dark Knight",

        # ── Model archetype ──
        # Options: standard, slim, large
        archetype="standard",

        # ── Texture palette ──
        # Options: undead, knight, mage, villager, elemental, neutral
        palette="knight",

        # ── Entity stats ──
        base_class="Monster",
        health=30.0,
        attack_damage=5.0,
        movement_speed=0.28,

        # ── Hitbox ──
        entity_width=0.6,
        entity_height=1.95,
        shadow_radius=0.5,

        # ── Loot drops ──
        drops=[
            {"item": "minecraft:iron_ingot", "min": 0, "max": 2, "looting_multiplier": 1.0},
            {"item": "minecraft:iron_sword", "min": 0, "max": 1},
        ],
    )

    print(pipeline.summary())
    print()

    # ── Generate all assets ──
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", pipeline.entity_name)
    print(f"Output directory: {output_dir}")
    print()

    generated = pipeline.generate_all(output_dir)

    print(f"Generated {len(generated)} files:")
    print("-" * 60)
    for path, desc in sorted(generated.items()):
        rel = os.path.relpath(path, output_dir)
        print(f"  {rel:<55} {desc}")

    print()
    print("Done! Check the output directory for your generated assets.")
    print()
    print("Next steps:")
    print("  1. Copy assets/ and data/ into your mod's src/main/resources/")
    print("  2. Copy _java/ classes into your mod's source tree")
    print("  3. Add the registration snippet to your ModEntities.java")
    print("  4. Add lang entries to your existing en_us.json")
    print("  5. Replace the base texture with your custom art")
    print("     (use the UV template in _reference/ as a painting guide)")


if __name__ == "__main__":
    main()
