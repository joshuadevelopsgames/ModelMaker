"""
UV Template Generator — Creates labeled PNG texture templates.

Produces a visual guide showing exactly where each body part face lives
on the texture sheet, with color coding and labels. An artist (or image
generation model) can use this as a paint-by-numbers reference.
"""

from PIL import Image, ImageDraw, ImageFont
from ..knowledge.humanoid import EntityArchetype, compute_uv_regions, UVRegion


# Scale factor: each MC pixel = this many image pixels (for readability)
SCALE = 8


def generate_uv_template(
    archetype: EntityArchetype,
    scale: int = SCALE,
    show_labels: bool = True,
    show_grid: bool = True,
) -> Image.Image:
    """
    Generate a labeled UV template image for the given archetype.

    Args:
        archetype: The entity archetype with bone/UV specs
        scale: Pixels per MC-pixel (default 8 for readability)
        show_labels: Whether to draw face labels on the template
        show_grid: Whether to draw a pixel grid overlay

    Returns:
        PIL Image of the UV template
    """
    w = archetype.texture_width * scale
    h = archetype.texture_height * scale

    img = Image.new("RGBA", (w, h), (40, 40, 40, 255))
    draw = ImageDraw.Draw(img)

    # Collect all UV regions from all bones
    all_regions: list[UVRegion] = []
    for bone in archetype.bones:
        for cube in bone.cubes:
            regions = compute_uv_regions(bone.name, cube)
            all_regions.extend(regions)

    # Draw each region
    for region in all_regions:
        x1 = region.x * scale
        y1 = region.y * scale
        x2 = x1 + region.width * scale
        y2 = y1 + region.height * scale

        # Fill with face color (semi-transparent)
        r, g, b = region.color
        draw.rectangle([x1, y1, x2 - 1, y2 - 1], fill=(r, g, b, 200))

        # Border
        draw.rectangle([x1, y1, x2 - 1, y2 - 1], outline=(255, 255, 255, 255), width=1)

        # Label
        if show_labels and region.width * scale > 20 and region.height * scale > 12:
            label = region.label
            # Truncate long labels
            if len(label) > 15:
                label = label[:13] + ".."

            # Try to center the label
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", max(8, scale))
            except (OSError, IOError):
                font = ImageFont.load_default()

            bbox = draw.textbbox((0, 0), label, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]

            tx = x1 + (region.width * scale - tw) // 2
            ty = y1 + (region.height * scale - th) // 2

            # Drop shadow for readability
            draw.text((tx + 1, ty + 1), label, fill=(0, 0, 0, 200), font=font)
            draw.text((tx, ty), label, fill=(255, 255, 255, 255), font=font)

    # Draw pixel grid
    if show_grid:
        for x in range(0, w, scale):
            draw.line([(x, 0), (x, h)], fill=(80, 80, 80, 100), width=1)
        for y in range(0, h, scale):
            draw.line([(0, y), (w, y)], fill=(80, 80, 80, 100), width=1)

    # Draw axes labels
    try:
        axis_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", max(7, scale - 2))
    except (OSError, IOError):
        axis_font = ImageFont.load_default()

    # U-axis numbers (every 8 pixels)
    for u in range(0, archetype.texture_width, 8):
        draw.text((u * scale + 2, 1), str(u), fill=(200, 200, 200, 150), font=axis_font)

    # V-axis numbers (every 8 pixels)
    for v in range(0, archetype.texture_height, 8):
        draw.text((2, v * scale + 1), str(v), fill=(200, 200, 200, 150), font=axis_font)

    return img


def generate_uv_guide(archetype: EntityArchetype) -> str:
    """
    Generate a text-based UV guide listing all regions with coordinates.
    Useful as a reference document alongside the template image.
    """
    lines = [
        f"UV Guide: {archetype.name}",
        f"Texture Size: {archetype.texture_width}x{archetype.texture_height}",
        f"{'=' * 60}",
        "",
    ]

    for bone in archetype.bones:
        if not bone.cubes:
            continue

        lines.append(f"## {bone.name.upper()}")
        lines.append(f"   Pivot: {bone.pivot}")
        if bone.parent:
            lines.append(f"   Parent: {bone.parent}")

        for cube in bone.cubes:
            lines.append(f"   Cube: size={cube.size}, origin={cube.origin}, uv={cube.uv}")
            regions = compute_uv_regions(bone.name, cube)
            for region in regions:
                lines.append(
                    f"     {region.face:>7}: "
                    f"x={region.x:>3}, y={region.y:>3}, "
                    f"w={region.width:>2}, h={region.height:>2}  "
                    f"→ pixels ({region.x},{region.y}) to ({region.x + region.width},{region.y + region.height})"
                )
        lines.append("")

    return "\n".join(lines)
