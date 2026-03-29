"""
Enhanced Texture Generator — Creates detailed programmatic starter textures.

Design derived from pixel-accurate analysis of the vanilla Java Edition evoker
texture (64×64). Key rules learned:

  FACE (8×10 illager head, front face at UV 8,8):
    - Rows 0-3: plain forehead — NO border, NO heavy brow. Row 3 has a very
      subtle ~5% shadow across the full row.
    - Rows 4-5: EYE SHADOW. Eyes sit at the OUTER edges of the face.
      Each eye is 3 columns wide:
        outer-col / mid-col / inner-col (inner = sclera, adjacent to nose bridge)
      Row 4: dark  | dark  | sclera
      Row 5: vdark | dark  | dark
    - Row 6: EYE LOWER ROW — skin | white-highlight | iris-colour (per eye, mirrored)
    - Row 7: slightly darker cheek/jaw band
    - Rows 8-9: open-mouth area — dark centre 4 pixels, lighter cheek flanks,
      darkest outer corners

  ROBE OVERLAY (8×18, front at UV 6,44):
    - Near-black base ~(30,28,26)
    - TWO vertical decoration columns at cols 3-4 running rows 3-17
      (vanilla = gold tome/clasp; we use detail-colour variant)
    - No seam lines, no side folds, no hem band — the column IS the decoration

  ARM FRONT (4×12, front at UV 44,50):
    - Near-black base
    - Cuff: OUTER CORNERS only at rows 9-10 in accent colour,
      accent wraps one step inward at row 10 (corner-bracket shape)

  LEG FRONT (4×12, front at UV 4,26):
    - Alternating stripe pairs in two robe-derived shades (like vanilla breeches)
    - Grey boot/shoe at bottom 2 rows — no trim line needed

  BODY TORSO (8×12, front at UV 22,26):
    - Near-uniform dark fill
    - Single-pixel collar highlight at very top row (centre 4 cols brighter)
    - Subtle shadow darkening at bottom 2 rows
    - Nothing else — all robe drama lives on the overlay

  GENERAL:
    - Noise capped at ±4 on the base fill (vanilla is almost flat)
    - Edge gradient capped at 8% max (barely perceptible softening)
    - No dark outline borders around any UV region
"""

from PIL import Image
import random
from ..knowledge.humanoid import EntityArchetype, compute_uv_regions


# ── Skin / clothing bone classification ──────────────────────────────────────
# Bones whose visible surface is exposed skin (should share the "head" colour).
# Everything else is clothing / armour and uses its own palette entry or falls
# back to "body".  The base-fill pass checks this set so that un-mapped bones
# like "nose" automatically inherit the skin tone instead of the robe colour.
SKIN_BONES = frozenset({"head", "nose"})

# Bones that represent clothing folded across the body (villager / illager
# crossed-arm pose).  They should inherit the robe / body colour.
CLOTHING_BONES = frozenset({"arms", "body", "right_arm", "left_arm",
                            "right_leg", "left_leg"})

# ── Palettes ─────────────────────────────────────────────────────────────────

PALETTES = {
    "undead": {
        "head":      (90, 130, 80),
        "body":      (70, 100, 65),
        "right_arm": (85, 120, 75),
        "left_arm":  (85, 120, 75),
        "arms":      (70, 100, 65),    # crossed arms = body/robe colour
        "right_leg": (55,  80, 50),
        "left_leg":  (55,  80, 50),
        "detail":    (40,  60, 35),
    },
    "knight": {
        "head":      (180, 160, 130),
        "nose":      (180, 160, 130),
        "body":      (100, 100, 115),
        "right_arm": (110, 110, 120),
        "left_arm":  (110, 110, 120),
        "arms":      (100, 100, 115),  # crossed arms = body/robe colour
        "right_leg": ( 80,  80,  90),
        "left_leg":  ( 80,  80,  90),
        "detail":    ( 50,  50,  60),
    },
    "mage": {
        "head":      (170, 150, 140),
        "nose":      (170, 150, 140),   # nose = skin tone, NOT robe colour
        "body":      ( 45,  42,  40),   # dark charcoal grey garb
        "right_arm": ( 50,  48,  45),
        "left_arm":  ( 50,  48,  45),
        "arms":      ( 45,  42,  40),   # crossed arms = body/robe colour
        "right_leg": ( 38,  36,  34),
        "left_leg":  ( 38,  36,  34),
        "detail":    (200, 180,  60),   # gold trim accent
    },
    "villager": {
        "head":      (180, 155, 125),
        "nose":      (180, 155, 125),
        "body":      (130,  95,  55),
        "right_arm": (140, 105,  65),
        "left_arm":  (140, 105,  65),
        "arms":      (130,  95,  55),  # crossed arms = body/robe colour
        "right_leg": ( 90,  80,  70),
        "left_leg":  ( 90,  80,  70),
        "detail":    ( 60,  45,  30),
    },
    "elemental": {
        "head":      (200, 120,  50),
        "body":      (180,  80,  30),
        "right_arm": (220, 150,  60),
        "left_arm":  (220, 150,  60),
        "arms":      (180,  80,  30),  # crossed arms = body colour
        "right_leg": (140,  50,  20),
        "left_leg":  (140,  50,  20),
        "detail":    (255, 200,  80),
    },
    "neutral": {
        "head":      (160, 160, 170),
        "body":      (130, 130, 140),
        "right_arm": (140, 140, 150),
        "left_arm":  (140, 140, 150),
        "arms":      (130, 130, 140),  # crossed arms = body colour
        "right_leg": (110, 110, 120),
        "left_leg":  (110, 110, 120),
        "detail":    ( 80,  80,  90),
    },
}


# ── Low-level helpers ─────────────────────────────────────────────────────────

def _clamp(v: int) -> int:
    return max(0, min(255, v))


def _shade_color(base: tuple, factor: float) -> tuple:
    return tuple(_clamp(int(c * factor)) for c in base)


def _blend(c1: tuple, c2: tuple, t: float) -> tuple:
    """Linear interpolate. t=0→c1, t=1→c2."""
    return tuple(_clamp(int(c1[i] * (1 - t) + c2[i] * t)) for i in range(3))


def _px(img: Image.Image, x: int, y: int, color: tuple) -> None:
    """Safe single-pixel write."""
    if 0 <= x < img.size[0] and 0 <= y < img.size[1]:
        img.putpixel((x, y), (color[0], color[1], color[2], 255))


def _rect(img: Image.Image, x: int, y: int, w: int, h: int, color: tuple) -> None:
    """Safe filled rectangle."""
    for xi in range(x, x + w):
        for yi in range(y, y + h):
            _px(img, xi, yi, color)


def _hline(img: Image.Image, x: int, y: int, w: int, color: tuple) -> None:
    for xi in range(x, x + w):
        _px(img, xi, y, color)


def _vline(img: Image.Image, x: int, y: int, h: int, color: tuple) -> None:
    for yi in range(y, y + h):
        _px(img, x, yi, color)


# ── Jittered variants (per-pixel shade variation — no flat lines) ─────────

def _jpx(img: Image.Image, x: int, y: int, color: tuple, rng, jitter: int = 6) -> None:
    """Single pixel with per-channel random shade jitter."""
    n = rng.randint(-jitter, jitter)
    c = tuple(_clamp(v + n) for v in color)
    _px(img, x, y, c)


def _jhline(img: Image.Image, x: int, y: int, w: int, color: tuple, rng,
            jitter: int = 6) -> None:
    """Horizontal line where every pixel gets its own shade jitter."""
    for xi in range(x, x + w):
        _jpx(img, xi, y, color, rng, jitter)


def _jvline(img: Image.Image, x: int, y: int, h: int, color: tuple, rng,
            jitter: int = 6) -> None:
    """Vertical line where every pixel gets its own shade jitter."""
    for yi in range(y, y + h):
        _jpx(img, x, yi, color, rng, jitter)


def _jrect(img: Image.Image, x: int, y: int, w: int, h: int, color: tuple, rng,
           jitter: int = 6) -> None:
    """Filled rectangle where every pixel gets its own shade jitter."""
    for xi in range(x, x + w):
        for yi in range(y, y + h):
            _jpx(img, xi, yi, color, rng, jitter)


def _apply_face_shading(base_color: tuple, face: str) -> tuple:
    factors = {
        "top":    1.05,
        "front":  0.90,
        "right":  0.76,
        "left":   0.72,
        "back":   0.60,
        "bottom": 0.45,
    }
    return _shade_color(base_color, factors.get(face, 0.85))


def _fill_face_region(img, region, base_color, rng, add_noise: bool) -> None:
    """
    Fill a face region with:
      - base_color (pre-shaded for face direction)
      - very mild edge-darkening (max 8% at corners — vanilla is nearly flat)
      - low noise ±4 (vanilla textures are almost uniform per face)
    """
    x0, y0 = region.x, region.y
    w, h = region.width, region.height
    if w <= 0 or h <= 0:
        return

    for px_ in range(x0, x0 + w):
        for py_ in range(y0, y0 + h):
            # Very subtle edge softening (nowhere near 22%)
            ex = abs((px_ - x0) / max(w - 1, 1) * 2 - 1)
            ey = abs((py_ - y0) / max(h - 1, 1) * 2 - 1)
            edge = max(ex, ey)
            factor = 1.0 - edge * 0.08
            c = _shade_color(base_color, factor)

            if add_noise:
                noise = rng.randint(-4, 4)
                c = tuple(_clamp(v + noise) for v in c)

            if 0 <= px_ < img.size[0] and 0 <= py_ < img.size[1]:
                img.putpixel((px_, py_), (c[0], c[1], c[2], 255))


# ── Detail painters ───────────────────────────────────────────────────────────

def _get_face(archetype: EntityArchetype, bone_name: str, cube_index: int, face: str):
    """
    Return the UVRegion for a specific bone/cube/face, or None.
    Uses compute_uv_regions which returns regions in order:
    top, bottom, left, front, right, back
    """
    for bone in archetype.bones:
        if bone.name != bone_name:
            continue
        if cube_index >= len(bone.cubes):
            return None
        regions = compute_uv_regions(bone.name, bone.cubes[cube_index])
        for r in regions:
            if r.face == face:
                return r
    return None


def _paint_illager_details(img: Image.Image, archetype: EntityArchetype,
                            palette: dict, rng) -> None:
    """
    Illager/evoker pixel-art detail pass.

    Derived from pixel-accurate analysis of the vanilla Java Edition evoker
    texture. All feature positions match vanilla conventions.

    Features painted:
      head      front  — vanilla-style 3×2 eyes (outer-edge), subtle brow row,
                         open-mouth area, cheek gradient
      head      top    — dark hood fill (evil mage)
      head      back   — dark hood fill
      body      front  — single-pixel collar highlight, bottom shadow
      body[1]   front  — two-column centre decoration (robe clasp/tome motif)
      right_arm front  — corner-bracket cuff at bottom rows
      right_leg front  — alternating stripe breeches + grey boot
    """

    skin    = palette.get("head",      (155, 145, 130))
    robe_c  = palette.get("body",      ( 35,  20,  65))
    arm_c   = palette.get("right_arm", ( 45,  25,  80))
    leg_c   = palette.get("right_leg", ( 30,  18,  55))
    detail  = palette.get("detail",    (130,  60, 180))

    # Derived shades
    eye_dark   = ( 25,  22,  20)        # near-black neutral pupil/shadow
    eye_vdark  = ( 12,  10,   8)        # darkest corner pixel
    eye_sclera = _shade_color(skin, 1.12)  # inner sclera — slightly lighter skin
    eye_white  = (230, 225, 235)        # lower highlight
    eye_iris   = _shade_color(detail, 0.65)  # dark iris — muted gold

    skin_mid   = _shade_color(skin, 0.88)   # cheek/jaw slightly darker
    skin_dark  = _shade_color(skin, 0.68)   # mouth interior darker
    skin_corn  = _shade_color(skin, 0.58)   # mouth corner darkest

    deco_dark  = _shade_color(detail, 0.55)  # darker decoration
    deco_mid   = _shade_color(detail, 0.75)  # mid decoration
    deco_light = _shade_color(detail, 0.95)  # lighter decoration

    # ── HEAD FRONT ───────────────────────────────────────────────
    fr = _get_face(archetype, "head", 0, "front")
    if fr:
        x, y = fr.x, fr.y

        # Row 3: very subtle brow shadow
        _jhline(img, x + 1, y + 3, 7, _shade_color(skin, 0.95), rng, 3)

        # ── Eyes at ROWS 4-6, OUTER COLUMNS ──────────────────────
        # LEFT EYE  (cols 0-2)
        _jpx(img, x + 0, y + 4, eye_dark, rng, 3)
        _jpx(img, x + 1, y + 4, eye_dark, rng, 3)
        _jpx(img, x + 2, y + 4, eye_sclera, rng, 4)
        _jpx(img, x + 0, y + 5, eye_vdark, rng, 2)
        _jpx(img, x + 1, y + 5, eye_dark, rng, 3)
        _jpx(img, x + 2, y + 5, eye_dark, rng, 3)
        _px(img, x + 1, y + 6, eye_white)
        _px(img, x + 2, y + 6, eye_iris)

        # RIGHT EYE (cols 5-7, mirrored)
        _jpx(img, x + 5, y + 4, eye_sclera, rng, 4)
        _jpx(img, x + 6, y + 4, eye_dark, rng, 3)
        _jpx(img, x + 7, y + 4, eye_dark, rng, 3)
        _jpx(img, x + 5, y + 5, eye_dark, rng, 3)
        _jpx(img, x + 6, y + 5, eye_dark, rng, 3)
        _jpx(img, x + 7, y + 5, eye_vdark, rng, 2)
        _px(img, x + 5, y + 6, eye_iris)
        _px(img, x + 6, y + 6, eye_white)

        # ── Cheek / jaw row 7 ─────────────────────────────────────
        _jpx(img, x + 0, y + 7, skin_mid, rng, 5)
        _jpx(img, x + 7, y + 7, skin_mid, rng, 5)
        for cx in range(x + 1, x + 7):
            _jpx(img, cx, y + 7, _shade_color(skin, 0.93), rng, 4)

        # ── Open mouth rows 8-9 ───────────────────────────────────
        for row in (8, 9):
            _jpx(img, x + 0, y + row, skin_corn, rng, 4)
            _jpx(img, x + 1, y + row, skin_mid, rng, 4)
            for cx in range(x + 2, x + 6):
                _jpx(img, cx, y + row, skin_dark, rng, 3)
            _jpx(img, x + 6, y + row, skin_mid, rng, 4)
            _jpx(img, x + 7, y + row, skin_corn, rng, 4)

    # ── HEAD TOP / BACK / SIDES — no hood, bare skin ──────────────
    # Left as-is from the base fill pass (skin tone with natural shading).
    # No overpainting needed — the head reads as uncovered.

    # ── BODY TORSO FRONT ─────────────────────────────────────────
    fr = _get_face(archetype, "body", 0, "front")
    if fr:
        x, y = fr.x, fr.y
        # Collar highlight — jittered gold band
        _jhline(img, x + 1, y + 0, 6, _shade_color(detail, 1.10), rng, 8)
        _jhline(img, x + 1, y + 1, 6, _shade_color(detail, 0.85), rng, 8)
        # Centre gold vertical stripe (cols 3-4, rows 2-9)
        for row in range(2, 10):
            shade = deco_mid if (row % 2 == 0) else deco_light
            _jpx(img, x + 3, y + row, shade, rng, 10)
            _jpx(img, x + 4, y + row, shade, rng, 10)
        # Gold edge piping (cols 0 and 7)
        for row in range(2, 10):
            _jpx(img, x + 0, y + row, deco_dark, rng, 8)
            _jpx(img, x + 7, y + row, deco_dark, rng, 8)
        # Bottom shadow — jittered
        _jhline(img, x, y + 10, 8, _shade_color(robe_c, 0.82), rng, 5)
        _jhline(img, x, y + 11, 8, _shade_color(robe_c, 0.72), rng, 5)

    # ── BODY TORSO SIDES — gold edge stripe ────────────────────
    for side in ("left", "right"):
        fr_s = _get_face(archetype, "body", 0, side)
        if fr_s:
            sx, sy = fr_s.x, fr_s.y
            ec = 0 if side == "left" else fr_s.width - 1
            for row in range(1, fr_s.height - 1):
                _jpx(img, sx + ec, sy + row, deco_dark, rng, 8)

    # ── ROBE OVERLAY FRONT ───────────────────────────────────────
    fr = _get_face(archetype, "body", 1, "front")
    if fr:
        x, y = fr.x, fr.y
        # Collar — jittered gold
        _jhline(img, x + 1, y + 0, 6, _shade_color(detail, 1.10), rng, 8)
        _jhline(img, x + 1, y + 1, 6, _shade_color(detail, 0.85), rng, 8)

        # Wide centre gold decoration — cols 2-5, rows 2-16
        for row_off in range(2, 17):
            bright = deco_light if (row_off % 3 != 0) else detail
            dim    = deco_mid if (row_off % 3 != 0) else deco_dark
            _jpx(img, x + 2, y + row_off, dim, rng, 10)
            _jpx(img, x + 3, y + row_off, bright, rng, 10)
            _jpx(img, x + 4, y + row_off, bright, rng, 10)
            _jpx(img, x + 5, y + row_off, dim, rng, 10)

        # Gem/clasp accent rows 4-5
        gem = _shade_color(detail, 1.30)
        _jpx(img, x + 3, y + 4, gem, rng, 5)
        _jpx(img, x + 4, y + 4, gem, rng, 5)
        _jpx(img, x + 3, y + 5, _shade_color(detail, 1.15), rng, 5)
        _jpx(img, x + 4, y + 5, _shade_color(detail, 1.15), rng, 5)

        # Gold edge piping (cols 0 and 7)
        for row_off in range(2, 17):
            _jpx(img, x + 0, y + row_off, deco_dark, rng, 8)
            _jpx(img, x + 7, y + row_off, deco_dark, rng, 8)

        # Hem band — jittered
        _jhline(img, x + 1, y + 17, 6, deco_dark, rng, 8)

    # ── ROBE OVERLAY SIDES — gold trim visible from side ───────
    for side in ("left", "right"):
        fr_s = _get_face(archetype, "body", 1, side)
        if fr_s:
            sx, sy = fr_s.x, fr_s.y
            ec = 0 if side == "right" else fr_s.width - 1
            for row in range(2, fr_s.height - 1):
                _jpx(img, sx + ec, sy + row, deco_dark, rng, 8)

    # ── ARM FRONT ────────────────────────────────────────────────
    fr = _get_face(archetype, "right_arm", 0, "front")
    if not fr:
        fr = _get_face(archetype, "left_arm", 0, "front")
    if fr:
        x, y = fr.x, fr.y
        cuff_bright = _shade_color(detail, 0.95)
        cuff_mid    = _shade_color(detail, 0.70)
        cuff_dark   = _shade_color(detail, 0.50)
        # Shoulder band — jittered
        _jhline(img, x, y + 0, 4, cuff_mid, rng, 8)
        _jhline(img, x, y + 1, 4, cuff_dark, rng, 8)
        # Cuff band — jittered
        _jhline(img, x, y + 9,  4, cuff_dark, rng, 8)
        _jhline(img, x, y + 10, 4, cuff_bright, rng, 8)
        _jhline(img, x, y + 11, 4, cuff_mid, rng, 8)

    # ── ARM SIDES — gold stripe running down ───────────────────
    for side in ("left", "right"):
        fr_s = _get_face(archetype, "right_arm", 0, side)
        if not fr_s:
            fr_s = _get_face(archetype, "left_arm", 0, side)
        if fr_s:
            sx, sy = fr_s.x, fr_s.y
            ec = fr_s.width - 1 if side == "right" else 0
            for row in range(2, fr_s.height - 3):
                _jpx(img, sx + ec, sy + row, deco_dark, rng, 8)

    # ── LEG FRONT ────────────────────────────────────────────────
    fr = _get_face(archetype, "right_leg", 0, "front")
    if not fr:
        fr = _get_face(archetype, "left_leg", 0, "front")
    if fr:
        x, y = fr.x, fr.y
        stripe_light = leg_c
        stripe_dark  = _shade_color(leg_c, 0.78)
        boot_col     = _shade_color(leg_c, 0.48)
        knee_gold    = _shade_color(detail, 0.65)

        # Alternating stripe pairs — each pixel jittered
        for row in range(8):
            pair = (row // 2) % 2
            col = stripe_dark if pair == 1 else stripe_light
            _jhline(img, x, y + row, 4, col, rng, 6)

        # Gold knee band — jittered
        _jhline(img, x, y + 8, 4, knee_gold, rng, 8)
        _jhline(img, x, y + 9, 4, _shade_color(detail, 0.50), rng, 8)

        # Dark boot — jittered
        _jhline(img, x, y + 10, 4, boot_col, rng, 5)
        _jhline(img, x, y + 11, 4, _shade_color(boot_col, 0.85), rng, 5)


def _paint_standard_details(img: Image.Image, archetype: EntityArchetype,
                              palette: dict, rng) -> None:
    """
    Generic humanoid details: basic cuffs, boot bands, collar line.
    Used as a fallback for standard/slim archetypes.
    """
    detail = palette.get("detail", (80, 80, 90))
    arm_col = palette.get("right_arm", palette.get("body", (100, 100, 100)))
    leg_col = palette.get("right_leg", (80, 80, 80))

    # Right arm cuff
    fr = _get_face(archetype, "right_arm", 0, "front")
    if fr:
        _hline(img, fr.x, fr.y + fr.height - 2, fr.width, _shade_color(detail, 0.80))
        _hline(img, fr.x, fr.y + fr.height - 1, fr.width, detail)

    # Right leg boot top
    fr = _get_face(archetype, "right_leg", 0, "front")
    if fr:
        boot = _shade_color(leg_col, 0.65)
        _rect(img, fr.x, fr.y + fr.height - 3, fr.width, 3, boot)
        _hline(img, fr.x, fr.y + fr.height - 3, fr.width, _shade_color(detail, 0.70))


# ── Dispatch table ────────────────────────────────────────────────────────────

_DETAIL_PAINTERS = {
    "illager":          _paint_illager_details,
    "villager":         _paint_illager_details,   # shares UV layout
    "standard":         _paint_standard_details,
    "slim":             _paint_standard_details,
    "standard_humanoid": _paint_standard_details,
    "slim_humanoid":    _paint_standard_details,
}


# ── Public API ────────────────────────────────────────────────────────────────

def generate_base_texture(
    archetype: EntityArchetype,
    palette_name: str = "neutral",
    custom_palette: dict = None,
    add_shading: bool = True,
    add_noise: bool = True,
) -> Image.Image:
    """
    Generate a detailed base texture at actual MC resolution.

    Two-pass approach:
      1. Fill every face region with shaded colour + gradient edge darkening + noise
      2. Paint archetype-specific pixel-art detail features on top

    Args:
        archetype:      Entity archetype specs (bones, cubes, UV layout)
        palette_name:   Preset palette name
        custom_palette: Optional override — dict of bone_name → (R, G, B)
        add_shading:    Apply per-face directional shading
        add_noise:      Add brightness-scaled pixel noise

    Returns:
        PIL Image at archetype texture resolution (RGBA)
    """
    palette = custom_palette or PALETTES.get(palette_name, PALETTES["neutral"])
    w, h = archetype.texture_width, archetype.texture_height

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(42)  # deterministic

    # ── Pass 1: base fill with shading + gradient + noise ────────
    for bone in archetype.bones:
        for cube in bone.cubes:
            regions = compute_uv_regions(bone.name, cube)
            # Smart colour fallback: skin bones → "head" colour,
            # clothing bones → "body" colour, unknown → grey
            if bone.name in palette:
                base_color = palette[bone.name]
            elif bone.name in SKIN_BONES:
                base_color = palette.get("head", (155, 130, 110))
            else:
                base_color = palette.get("body", (128, 128, 128))

            for region in regions:
                color = base_color
                if add_shading:
                    color = _apply_face_shading(color, region.face)
                _fill_face_region(img, region, color, rng, add_noise)

    # ── Pass 2: archetype-specific pixel-art details ─────────────
    painter = _DETAIL_PAINTERS.get(archetype.name)
    if painter:
        painter(img, archetype, palette, rng)

    return img


def list_palettes() -> list:
    """Return available palette names."""
    return list(PALETTES.keys())
