"""
Particle texture generator — creates sprite frame PNGs for custom particles.

Minecraft particles use 16x16 textures with optional sprite animation.
Multiple frames are stored as separate PNGs and listed in the particle JSON.

This generator creates procedural particle textures using pixel-art patterns:
  - Glow/soft circle (magic dust, aura)
  - Sharp spark (lightning, fire)
  - Rune glyph (arcane, enchant)
  - Smoke puff (animated 4-frame)
  - Star/cross (impact, crit)
"""

import os
import math
from typing import Tuple, List, Optional

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None


# ═══════════════════════════════════════════════════════════════
# COLOR UTILITIES
# ═══════════════════════════════════════════════════════════════

def _rgba(r: float, g: float, b: float, a: float = 1.0) -> Tuple[int, int, int, int]:
    """Convert 0-1 float color to 0-255 RGBA tuple."""
    return (int(r * 255), int(g * 255), int(b * 255), int(a * 255))


def _lerp_color(c1: Tuple[float, float, float], c2: Tuple[float, float, float],
                t: float) -> Tuple[float, float, float]:
    """Linear interpolate between two RGB colors."""
    return (
        c1[0] + (c2[0] - c1[0]) * t,
        c1[1] + (c2[1] - c1[1]) * t,
        c1[2] + (c2[2] - c1[2]) * t,
    )


# ═══════════════════════════════════════════════════════════════
# TEXTURE STYLES
# ═══════════════════════════════════════════════════════════════

TEXTURE_STYLES = {
    "glow": "Soft circular glow — magic dust, aura, buff effects",
    "spark": "Sharp 4-point star — lightning, fire, impact",
    "rune": "Small arcane glyph — enchant, spell cast",
    "smoke": "Soft irregular cloud — smoke, poof, explosion",
    "ring": "Hollow circle — shockwave, pulse",
    "dot": "Simple solid circle — basic dust, trail",
    "cross": "X-shaped cross — crit hit, damage",
    "diamond": "Diamond/rhombus shape — status effect, buff icon",
}

def list_texture_styles() -> list:
    return list(TEXTURE_STYLES.keys())


def generate_particle_texture(
    style: str = "glow",
    color: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    size: int = 16,
    frame: int = 0,
    total_frames: int = 4,
    fade_color: Optional[Tuple[float, float, float]] = None,
) -> "Image.Image":
    """Generate a single particle texture frame.

    Args:
        style: Texture pattern (glow, spark, rune, smoke, ring, dot, cross, diamond).
        color: RGB base color (0-1 floats).
        size: Texture size in pixels (default 16).
        frame: Current animation frame index.
        total_frames: Total frames for animation phasing.
        fade_color: Optional color to fade toward in later frames.
    """
    if Image is None:
        raise ImportError("Pillow is required: pip install Pillow")

    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # Animation progress
    t = frame / max(total_frames - 1, 1)

    # Fade color over frames
    if fade_color and t > 0:
        c = _lerp_color(color, fade_color, t * 0.7)
    else:
        c = color

    # Alpha decreases in later frames (particle fading out)
    frame_alpha = 1.0 - t * 0.6

    if style == "glow":
        _draw_glow(img, c, frame_alpha, size, t)
    elif style == "spark":
        _draw_spark(img, c, frame_alpha, size, t)
    elif style == "rune":
        _draw_rune(img, c, frame_alpha, size, frame)
    elif style == "smoke":
        _draw_smoke(img, c, frame_alpha, size, t)
    elif style == "ring":
        _draw_ring(img, c, frame_alpha, size, t)
    elif style == "dot":
        _draw_dot(img, c, frame_alpha, size, t)
    elif style == "cross":
        _draw_cross(img, c, frame_alpha, size, t)
    elif style == "diamond":
        _draw_diamond(img, c, frame_alpha, size, t)
    else:
        _draw_glow(img, c, frame_alpha, size, t)

    return img


def _draw_glow(img, color, alpha, size, t):
    """Soft radial gradient circle."""
    cx, cy = size // 2, size // 2
    max_r = size // 2
    # Shrink slightly in later frames
    max_r = int(max_r * (1.0 - t * 0.3))

    for y in range(size):
        for x in range(size):
            dx = x - cx + 0.5
            dy = y - cy + 0.5
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < max_r:
                falloff = 1.0 - (dist / max_r) ** 1.5
                a = falloff * alpha
                img.putpixel((x, y), _rgba(color[0], color[1], color[2], a))


def _draw_spark(img, color, alpha, size, t):
    """Four-pointed star with bright center."""
    cx, cy = size // 2, size // 2
    # Rotate star slightly per frame
    rot = t * 0.5

    for y in range(size):
        for x in range(size):
            dx = (x - cx + 0.5) / (size / 2)
            dy = (y - cy + 0.5) / (size / 2)
            # Rotated coordinates
            rx = dx * math.cos(rot) - dy * math.sin(rot)
            ry = dx * math.sin(rot) + dy * math.cos(rot)

            # Four-point star: thin along axes, round otherwise
            star = max(abs(rx), abs(ry))
            cross_val = min(abs(rx), abs(ry))
            d = star * 0.7 + cross_val * 0.3

            if d < 1.0:
                brightness = (1.0 - d) ** 2
                # Bright white center
                inner = max(0, 1.0 - d * 3)
                r = color[0] + (1.0 - color[0]) * inner
                g = color[1] + (1.0 - color[1]) * inner
                b = color[2] + (1.0 - color[2]) * inner
                img.putpixel((x, y), _rgba(min(r, 1), min(g, 1), min(b, 1), brightness * alpha))


def _draw_rune(img, color, alpha, size, frame):
    """Small arcane glyph — different per frame for shimmer effect."""
    draw = ImageDraw.Draw(img)
    c = _rgba(color[0], color[1], color[2], alpha)

    # Simple glyph patterns that change per frame
    margin = size // 4
    patterns = [
        [(margin, margin, size - margin, size - margin)],  # circle
        [(size // 2 - 1, margin, size // 2 + 1, size - margin),
         (margin, size // 2 - 1, size - margin, size // 2 + 1)],  # cross
        [(margin, size // 2, size // 2, margin),
         (size // 2, margin, size - margin, size // 2),
         (size - margin, size // 2, size // 2, size - margin),
         (size // 2, size - margin, margin, size // 2)],  # diamond lines
    ]
    pattern = patterns[frame % len(patterns)]

    if frame % 3 == 0:
        draw.ellipse(pattern[0], fill=c)
    else:
        for coords in pattern:
            if len(coords) == 4:
                draw.line(coords, fill=c, width=max(1, size // 8))


def _draw_smoke(img, color, alpha, size, t):
    """Irregular soft cloud, expands over frames."""
    cx, cy = size // 2, size // 2
    expand = 1.0 + t * 0.5
    max_r = (size // 2) * expand

    for y in range(size):
        for x in range(size):
            dx = x - cx + 0.5
            dy = y - cy + 0.5
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < max_r:
                # Irregular edge using simple hash
                noise = ((x * 7 + y * 13 + int(t * 100)) % 5) / 10.0
                falloff = 1.0 - (dist / max_r)
                falloff = max(0, falloff - noise * 0.3)
                a = falloff * alpha * 0.8
                if a > 0:
                    img.putpixel((x, y), _rgba(color[0], color[1], color[2], a))


def _draw_ring(img, color, alpha, size, t):
    """Hollow circle that expands."""
    cx, cy = size // 2, size // 2
    outer_r = (size // 2) * (0.5 + t * 0.5)
    inner_r = outer_r * 0.7
    thickness = outer_r - inner_r

    for y in range(size):
        for x in range(size):
            dx = x - cx + 0.5
            dy = y - cy + 0.5
            dist = math.sqrt(dx * dx + dy * dy)
            if inner_r <= dist <= outer_r:
                mid = (inner_r + outer_r) / 2
                falloff = 1.0 - abs(dist - mid) / (thickness / 2)
                img.putpixel((x, y), _rgba(color[0], color[1], color[2], falloff * alpha))


def _draw_dot(img, color, alpha, size, t):
    """Simple filled circle, shrinks over time."""
    cx, cy = size // 2, size // 2
    r = (size // 2) * (1.0 - t * 0.5)
    for y in range(size):
        for x in range(size):
            dx = x - cx + 0.5
            dy = y - cy + 0.5
            if dx * dx + dy * dy <= r * r:
                img.putpixel((x, y), _rgba(color[0], color[1], color[2], alpha))


def _draw_cross(img, color, alpha, size, t):
    """X-shaped cross, used for impacts."""
    draw = ImageDraw.Draw(img)
    c = _rgba(color[0], color[1], color[2], alpha)
    margin = int(size * 0.15)
    w = max(1, size // 6)
    # Shrink and fade
    m = int(margin + t * size * 0.15)
    draw.line((m, m, size - m, size - m), fill=c, width=w)
    draw.line((size - m, m, m, size - m), fill=c, width=w)


def _draw_diamond(img, color, alpha, size, t):
    """Diamond shape, pulses."""
    draw = ImageDraw.Draw(img)
    c = _rgba(color[0], color[1], color[2], alpha)
    shrink = int(t * size * 0.2)
    cx, cy = size // 2, size // 2
    half = size // 2 - shrink - 1
    if half > 0:
        draw.polygon([
            (cx, cy - half),
            (cx + half, cy),
            (cx, cy + half),
            (cx - half, cy),
        ], fill=c)


# ═══════════════════════════════════════════════════════════════
# BATCH GENERATION
# ═══════════════════════════════════════════════════════════════

def generate_particle_sprite_set(
    particle_name: str,
    style: str = "glow",
    color: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    fade_color: Optional[Tuple[float, float, float]] = None,
    frame_count: int = 4,
    size: int = 16,
    output_dir: Optional[str] = None,
) -> List[str]:
    """Generate all animation frames for a particle and save as PNGs.

    Returns list of saved file paths.
    """
    paths = []
    for i in range(frame_count):
        img = generate_particle_texture(
            style=style,
            color=color,
            size=size,
            frame=i,
            total_frames=frame_count,
            fade_color=fade_color,
        )
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            path = os.path.join(output_dir, f"{particle_name}_{i}.png")
            img.save(path)
            paths.append(path)
    return paths
