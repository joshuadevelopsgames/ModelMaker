#!/usr/bin/env python3
"""
Generate a smart-painted texture and compare with the flat version.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image
from model_maker.knowledge.entity_types import get_archetype
from model_maker.generators.smart_painter import paint_smart_texture, list_smart_palettes
from model_maker.generators.texture import generate_base_texture
from model_maker.generators.uv_template import generate_uv_template

SCALE = 8  # For comparison images

def upscale_nearest(img: Image.Image, scale: int) -> Image.Image:
    """Upscale with nearest-neighbor (pixel art style)."""
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)


def main():
    archetype = get_archetype("standard")
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "comparison")
    os.makedirs(out_dir, exist_ok=True)

    print("Available smart palettes:", list_smart_palettes())
    print()

    # Generate for each palette
    for palette_name in ["dark_knight", "knight", "mage", "undead", "elemental"]:
        print(f"Generating: {palette_name}")

        # Smart painted texture (actual resolution)
        smart_tex = paint_smart_texture(archetype, palette_name=palette_name)
        smart_tex.save(os.path.join(out_dir, f"{palette_name}_64x64.png"))

        # Upscaled for viewing
        smart_big = upscale_nearest(smart_tex, SCALE)
        smart_big.save(os.path.join(out_dir, f"{palette_name}_upscaled.png"))

    # Also generate the old flat version for comparison
    print("Generating flat comparison (old method)...")
    flat_tex = generate_base_texture(archetype, palette_name="knight")
    flat_big = upscale_nearest(flat_tex, SCALE)
    flat_big.save(os.path.join(out_dir, "flat_knight_upscaled.png"))

    # Side-by-side: flat vs smart
    print("Creating side-by-side comparison...")
    smart_knight = paint_smart_texture(archetype, palette_name="knight")
    smart_knight_big = upscale_nearest(smart_knight, SCALE)

    side_by_side = Image.new("RGBA", (flat_big.width * 2 + 20, flat_big.height + 60), (30, 30, 30, 255))

    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(side_by_side)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
        small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except:
        font = ImageFont.load_default()
        small_font = font

    # Labels
    draw.text((flat_big.width // 2 - 60, 5), "OLD: Flat Fill", fill=(255, 100, 100), font=font)
    draw.text((flat_big.width + 20 + flat_big.width // 2 - 80, 5), "NEW: Smart Painter", fill=(100, 255, 100), font=font)

    side_by_side.paste(flat_big, (0, 35))
    side_by_side.paste(smart_knight_big, (flat_big.width + 20, 35))

    draw.text((10, flat_big.height + 38), "Same UV layout, same coordinates — just smarter pixel placement", fill=(180, 180, 180), font=small_font)

    side_by_side.save(os.path.join(out_dir, "comparison_flat_vs_smart.png"))

    # UV template overlay
    uv = generate_uv_template(archetype, scale=SCALE, show_labels=True)
    uv.save(os.path.join(out_dir, "uv_template_reference.png"))

    print(f"\nAll files saved to: {out_dir}")
    print("Files:")
    for f in sorted(os.listdir(out_dir)):
        size = os.path.getsize(os.path.join(out_dir, f))
        print(f"  {f} ({size:,} bytes)")


if __name__ == "__main__":
    main()
