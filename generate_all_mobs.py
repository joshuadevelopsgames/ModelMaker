#!/usr/bin/env python3
"""
Generate textures for ALL supported mob types and create a showcase sheet.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont
from model_maker.knowledge.entity_types import get_archetype, list_archetypes
from model_maker.generators.mob_painters import paint_mob_texture, MOB_PAINTERS
from model_maker.generators.smart_painter import paint_smart_texture, list_smart_palettes
from model_maker.generators.uv_template import generate_uv_template

SCALE = 8


def upscale(img, scale=SCALE):
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "all_mobs")
    os.makedirs(out, exist_ok=True)

    print(f"Available archetypes: {list_archetypes()}")
    print(f"Available mob painters: {list(MOB_PAINTERS.keys())}")
    print(f"Available humanoid palettes: {list_smart_palettes()}")
    print()

    # ── Generate each mob type ──────────────────────────────────
    mob_images = {}
    mob_types = ["zombie", "skeleton", "creeper", "villager", "illager", "iron_golem"]

    for mob in mob_types:
        print(f"Generating: {mob}")
        arch = get_archetype(mob)
        tex = paint_mob_texture(arch, mob)

        # Save actual resolution
        tex.save(os.path.join(out, f"{mob}_{arch.texture_width}x{arch.texture_height}.png"))

        # Save upscaled
        big = upscale(tex)
        big.save(os.path.join(out, f"{mob}_upscaled.png"))
        mob_images[mob] = big

        # Save UV template
        uv = generate_uv_template(arch, scale=SCALE)
        uv.save(os.path.join(out, f"{mob}_uv_template.png"))

    # Also generate humanoid variants
    humanoid_images = {}
    for palette in ["dark_knight", "knight", "mage", "undead", "elemental"]:
        print(f"Generating humanoid: {palette}")
        arch = get_archetype("standard")
        tex = paint_smart_texture(arch, palette_name=palette)
        big = upscale(tex)
        big.save(os.path.join(out, f"humanoid_{palette}_upscaled.png"))
        humanoid_images[palette] = big

    # ── Create showcase sheet ───────────────────────────────────
    print("\nCreating showcase sheet...")

    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
        label_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
        small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except:
        title_font = label_font = small_font = ImageFont.load_default()

    # Layout: 2 rows
    # Row 1: Vanilla mobs (zombie, skeleton, creeper, villager, illager)
    # Row 2: Iron Golem (wider) + humanoid variants

    padding = 20
    label_height = 30
    title_height = 50

    # Row 1: 5 standard mobs (all 64px base → 512px upscaled)
    row1_mobs = ["zombie", "skeleton", "creeper", "villager", "illager"]
    row1_imgs = [mob_images[m] for m in row1_mobs]
    row1_width = sum(img.width for img in row1_imgs) + padding * (len(row1_imgs) + 1)
    row1_height = max(img.height for img in row1_imgs) + label_height

    # Row 2: Iron golem + 5 humanoid variants
    golem_img = mob_images["iron_golem"]
    humanoid_imgs = list(humanoid_images.values())
    humanoid_names = list(humanoid_images.keys())
    row2_imgs = [golem_img] + humanoid_imgs
    row2_names = ["iron_golem"] + humanoid_names
    row2_width = sum(img.width for img in row2_imgs) + padding * (len(row2_imgs) + 1)
    row2_height = max(img.height for img in row2_imgs) + label_height

    total_width = max(row1_width, row2_width)
    total_height = title_height + row1_height + padding + row2_height + padding * 2

    sheet = Image.new("RGBA", (total_width, total_height), (25, 25, 30, 255))
    draw = ImageDraw.Draw(sheet)

    # Title
    draw.text((padding, 10), "MINECRAFT MODEL MAKER — Mob Texture Showcase", fill=(255, 255, 255), font=title_font)

    # Row 1
    y1 = title_height
    draw.text((padding, y1), "Vanilla Mob Types:", fill=(180, 220, 255), font=label_font)
    y1 += label_height
    x = padding
    for i, (name, img) in enumerate(zip(row1_mobs, row1_imgs)):
        sheet.paste(img, (x, y1))
        # Label below
        draw.text((x + 4, y1 + img.height + 2), name.replace("_", " ").title(), fill=(200, 200, 200), font=small_font)
        x += img.width + padding

    # Row 2
    y2 = y1 + row1_height + padding
    draw.text((padding, y2), "Iron Golem + Humanoid Character Variants:", fill=(180, 220, 255), font=label_font)
    y2 += label_height
    x = padding
    for name, img in zip(row2_names, row2_imgs):
        # Vertically center smaller images
        y_offset = max(0, max(i.height for i in row2_imgs) - img.height)
        sheet.paste(img, (x, y2 + y_offset))
        display_name = name.replace("_", " ").title()
        draw.text((x + 4, y2 + y_offset + img.height + 2), display_name, fill=(200, 200, 200), font=small_font)
        x += img.width + padding

    sheet.save(os.path.join(out, "showcase_sheet.png"))

    print(f"\nAll files saved to: {out}")
    print("\nGenerated files:")
    for f in sorted(os.listdir(out)):
        size = os.path.getsize(os.path.join(out, f))
        print(f"  {f} ({size:,} bytes)")


if __name__ == "__main__":
    main()
