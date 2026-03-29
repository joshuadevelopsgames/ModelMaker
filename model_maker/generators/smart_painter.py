"""
Smart Pixel Art Painter — Body-part-aware texture generation.

Instead of just filling UV regions with flat colors, this module
understands what each face represents and paints appropriate details:
- Head front: eyes, mouth, skin/helmet features
- Body front: armor plates, belts, tunics
- Arms: gauntlets, sleeves, skin
- Legs: boots, pants, greaves

Works at actual MC resolution (64x64 etc.) where each face is only
a few pixels — so we use pixel-level placement patterns.
"""

from PIL import Image
from ..knowledge.humanoid import EntityArchetype, compute_uv_regions, UVRegion
import random


# ═══════════════════════════════════════════════════════════════════
# COLOR PALETTE SYSTEM
# ═══════════════════════════════════════════════════════════════════

class Palette:
    """A themed color palette for a character archetype."""
    def __init__(self, **kwargs):
        self.skin_light = kwargs.get("skin_light", (210, 170, 130))
        self.skin_mid = kwargs.get("skin_mid", (185, 145, 110))
        self.skin_dark = kwargs.get("skin_dark", (155, 120, 90))
        self.skin_shadow = kwargs.get("skin_shadow", (120, 90, 65))

        self.eye_white = kwargs.get("eye_white", (240, 240, 240))
        self.eye_iris = kwargs.get("eye_iris", (60, 80, 140))
        self.eye_pupil = kwargs.get("eye_pupil", (20, 20, 30))

        self.hair = kwargs.get("hair", (60, 40, 25))
        self.hair_light = kwargs.get("hair_light", (85, 60, 40))

        self.armor_light = kwargs.get("armor_light", (160, 160, 175))
        self.armor_mid = kwargs.get("armor_mid", (120, 120, 135))
        self.armor_dark = kwargs.get("armor_dark", (80, 80, 95))
        self.armor_shadow = kwargs.get("armor_shadow", (50, 50, 60))
        self.armor_highlight = kwargs.get("armor_highlight", (200, 200, 215))

        self.cloth_light = kwargs.get("cloth_light", (130, 95, 60))
        self.cloth_mid = kwargs.get("cloth_mid", (105, 75, 45))
        self.cloth_dark = kwargs.get("cloth_dark", (75, 50, 30))

        self.accent = kwargs.get("accent", (180, 150, 50))
        self.accent_dark = kwargs.get("accent_dark", (140, 110, 35))

        self.boot_light = kwargs.get("boot_light", (90, 70, 50))
        self.boot_mid = kwargs.get("boot_mid", (65, 50, 35))
        self.boot_dark = kwargs.get("boot_dark", (40, 30, 20))


PALETTES = {
    "dark_knight": Palette(
        skin_light=(190, 165, 135),
        skin_mid=(165, 140, 110),
        skin_dark=(135, 110, 85),
        skin_shadow=(100, 80, 60),
        eye_iris=(180, 40, 40),
        eye_pupil=(60, 10, 10),
        hair=(30, 25, 25),
        hair_light=(50, 40, 35),
        armor_light=(90, 90, 100),
        armor_mid=(60, 60, 72),
        armor_dark=(40, 40, 50),
        armor_shadow=(25, 25, 32),
        armor_highlight=(120, 120, 135),
        cloth_light=(50, 35, 35),
        cloth_mid=(35, 22, 22),
        cloth_dark=(22, 14, 14),
        accent=(140, 50, 50),
        accent_dark=(100, 35, 35),
        boot_light=(55, 45, 40),
        boot_mid=(38, 30, 25),
        boot_dark=(22, 18, 15),
    ),
    "knight": Palette(
        armor_light=(170, 170, 185),
        armor_mid=(130, 130, 148),
        armor_dark=(95, 95, 110),
        armor_shadow=(60, 60, 72),
        armor_highlight=(210, 210, 225),
        accent=(200, 170, 50),
        accent_dark=(160, 130, 35),
        cloth_light=(60, 50, 120),
        cloth_mid=(45, 35, 95),
        cloth_dark=(30, 22, 65),
    ),
    "mage": Palette(
        skin_light=(200, 180, 165),
        skin_mid=(175, 155, 140),
        skin_dark=(145, 125, 110),
        eye_iris=(120, 50, 180),
        hair=(240, 230, 215),
        hair_light=(250, 245, 235),
        armor_light=(80, 50, 130),   # Robe = "armor" slot
        armor_mid=(60, 35, 100),
        armor_dark=(42, 22, 72),
        armor_shadow=(28, 14, 50),
        armor_highlight=(110, 75, 165),
        cloth_light=(80, 50, 130),
        cloth_mid=(60, 35, 100),
        cloth_dark=(42, 22, 72),
        accent=(220, 190, 50),
        accent_dark=(180, 150, 35),
    ),
    "undead": Palette(
        skin_light=(130, 160, 110),
        skin_mid=(105, 135, 88),
        skin_dark=(80, 110, 68),
        skin_shadow=(55, 80, 45),
        eye_white=(180, 200, 160),
        eye_iris=(160, 180, 50),
        eye_pupil=(40, 50, 15),
        hair=(55, 70, 40),
        hair_light=(70, 88, 52),
        armor_light=(100, 120, 80),
        armor_mid=(75, 95, 58),
        armor_dark=(52, 68, 38),
        armor_shadow=(35, 48, 25),
        armor_highlight=(125, 148, 100),
        cloth_light=(90, 108, 72),
        cloth_mid=(68, 82, 52),
        cloth_dark=(48, 58, 35),
        accent=(120, 100, 55),
        accent_dark=(90, 72, 38),
        boot_light=(72, 85, 55),
        boot_mid=(52, 62, 38),
        boot_dark=(35, 42, 25),
    ),
    "elemental": Palette(
        skin_light=(255, 200, 80),
        skin_mid=(240, 160, 50),
        skin_dark=(200, 120, 30),
        skin_shadow=(160, 80, 15),
        eye_white=(255, 255, 200),
        eye_iris=(255, 100, 20),
        eye_pupil=(180, 40, 5),
        hair=(255, 120, 30),
        hair_light=(255, 160, 60),
        armor_light=(220, 140, 40),
        armor_mid=(190, 100, 25),
        armor_dark=(150, 65, 15),
        armor_shadow=(110, 40, 8),
        armor_highlight=(255, 180, 60),
        cloth_light=(200, 110, 30),
        cloth_mid=(170, 80, 18),
        cloth_dark=(130, 55, 10),
        accent=(255, 240, 100),
        accent_dark=(230, 200, 60),
    ),
}


# ═══════════════════════════════════════════════════════════════════
# PIXEL PATTERN SYSTEM — Small 2D arrays for body part features
# ═══════════════════════════════════════════════════════════════════
# Legend: None = transparent (use base), string = palette color name
# These are relative to the face region, not the full texture

def _head_front_8x8(pal: Palette) -> list[list]:
    """Standard humanoid head front — 8w x 8h pixels."""
    S = pal.skin_light; Sm = pal.skin_mid; Sd = pal.skin_dark; Ss = pal.skin_shadow
    Ew = pal.eye_white; Ei = pal.eye_iris; Ep = pal.eye_pupil
    H = pal.hair; Hl = pal.hair_light
    return [
        [H,  H,  H,  H,  H,  H,  H,  H ],   # Row 0: Hair top
        [H,  Hl, H,  H,  H,  H,  Hl, H ],   # Row 1: Hair
        [Sd, S,  S,  Sm, Sm, S,  S,  Sd],    # Row 2: Forehead
        [Sd, Ew, Ei, Sm, Sm, Ew, Ei, Sd],    # Row 3: Eyes
        [Sd, Sm, Ep, S,  S,  Sm, Ep, Sd],    # Row 4: Under-eye
        [Ss, Sm, S,  Sm, Sm, S,  Sm, Ss],    # Row 5: Nose area
        [Ss, S,  Sd, Sd, Sd, Sd, S,  Ss],    # Row 6: Mouth
        [Ss, Ss, Sm, Sm, Sm, Sm, Ss, Ss],    # Row 7: Chin
    ]


def _head_back_8x8(pal: Palette) -> list[list]:
    """Head back — mostly hair."""
    H = pal.hair; Hl = pal.hair_light
    return [
        [H,  H,  H,  H,  H,  H,  H,  H ],
        [H,  Hl, H,  H,  H,  H,  Hl, H ],
        [H,  H,  Hl, H,  H,  Hl, H,  H ],
        [H,  H,  H,  H,  H,  H,  H,  H ],
        [Hl, H,  H,  Hl, Hl, H,  H,  Hl],
        [H,  H,  H,  H,  H,  H,  H,  H ],
        [H,  Hl, H,  H,  H,  H,  Hl, H ],
        [H,  H,  H,  H,  H,  H,  H,  H ],
    ]


def _head_top_8x8(pal: Palette) -> list[list]:
    """Head top — hair crown."""
    H = pal.hair; Hl = pal.hair_light
    return [
        [H,  H,  H,  H,  H,  H,  H,  H ],
        [H,  Hl, H,  H,  H,  H,  Hl, H ],
        [H,  H,  H,  Hl, Hl, H,  H,  H ],
        [H,  H,  Hl, H,  H,  Hl, H,  H ],
        [H,  Hl, H,  H,  H,  H,  Hl, H ],
        [H,  H,  H,  Hl, Hl, H,  H,  H ],
        [H,  Hl, H,  H,  H,  H,  Hl, H ],
        [H,  H,  H,  H,  H,  H,  H,  H ],
    ]


def _head_side_8x8(pal: Palette, flip: bool = False) -> list[list]:
    """Head side (left or right)."""
    S = pal.skin_light; Sm = pal.skin_mid; Sd = pal.skin_dark; Ss = pal.skin_shadow
    H = pal.hair; Hl = pal.hair_light; Ew = pal.eye_white; Ei = pal.eye_iris
    pattern = [
        [H,  H,  H,  H,  H,  H,  H,  H ],
        [H,  H,  H,  H,  H,  Hl, H,  H ],
        [H,  H,  S,  S,  Sm, Sm, Sd, Sd],
        [H,  Sd, Ew, Ei, Sm, Sm, Sd, Sd],
        [H,  Sd, S,  Sm, S,  S,  Sd, Ss],
        [Sd, Sm, S,  S,  Sm, Sm, Ss, Ss],
        [Ss, S,  Sd, Sd, Sd, S,  Ss, Ss],
        [Ss, Sm, Sm, Sm, Sm, Ss, Ss, Ss],
    ]
    if flip:
        return [row[::-1] for row in pattern]
    return pattern


def _head_bottom_8x8(pal: Palette) -> list[list]:
    """Head bottom — chin/jaw."""
    Sm = pal.skin_mid; Sd = pal.skin_dark; Ss = pal.skin_shadow
    return [[Ss]*8, [Sd]*8, [Sd]*8, [Sm]*8, [Sm]*8, [Sd]*8, [Ss]*8, [Ss]*8]


# ── BODY patterns ────────────────────────────────────────────────

def _body_front_8x12(pal: Palette) -> list[list]:
    """Body front — armor/tunic with belt."""
    Al = pal.armor_light; Am = pal.armor_mid; Ad = pal.armor_dark
    As = pal.armor_shadow; Ah = pal.armor_highlight
    Ac = pal.accent; Acd = pal.accent_dark
    Cl = pal.cloth_light; Cm = pal.cloth_mid; Cd = pal.cloth_dark
    return [
        [Ad, Am, Am, Ah, Ah, Am, Am, Ad],    # Collar
        [Ad, Al, Am, Am, Am, Am, Al, Ad],    # Upper chest
        [As, Am, Al, Ah, Ah, Al, Am, As],    # Chest plate
        [As, Am, Al, Am, Am, Al, Am, As],    # Mid chest
        [Ad, Am, Am, Am, Am, Am, Am, Ad],    # Lower chest
        [Ad, Ad, Am, Am, Am, Am, Ad, Ad],    # Waist
        [Acd,Ac, Ac, Ac, Ac, Ac, Ac, Acd],   # Belt
        [Acd,Ac, Acd,Ac, Ac, Acd,Ac, Acd],   # Belt buckle
        [Cd, Cm, Cl, Cm, Cm, Cl, Cm, Cd],    # Below belt
        [Cd, Cl, Cm, Cl, Cl, Cm, Cl, Cd],    # Tunic
        [Cd, Cm, Cl, Cm, Cm, Cl, Cm, Cd],    # Tunic fold
        [Cd, Cd, Cm, Cm, Cm, Cm, Cd, Cd],    # Tunic hem
    ]


def _body_back_8x12(pal: Palette) -> list[list]:
    """Body back."""
    Al = pal.armor_light; Am = pal.armor_mid; Ad = pal.armor_dark
    As = pal.armor_shadow; Cl = pal.cloth_light; Cm = pal.cloth_mid; Cd = pal.cloth_dark
    Ac = pal.accent; Acd = pal.accent_dark
    return [
        [Ad, Am, Am, Am, Am, Am, Am, Ad],
        [As, Ad, Am, Am, Am, Am, Ad, As],
        [As, Ad, Am, Ad, Ad, Am, Ad, As],
        [As, Ad, Am, Am, Am, Am, Ad, As],
        [Ad, Ad, Am, Am, Am, Am, Ad, Ad],
        [Ad, Ad, Ad, Am, Am, Ad, Ad, Ad],
        [Acd,Ac, Ac, Ac, Ac, Ac, Ac, Acd],
        [Acd,Ac, Acd,Ac, Ac, Acd,Ac, Acd],
        [Cd, Cm, Cm, Cm, Cm, Cm, Cm, Cd],
        [Cd, Cm, Cl, Cm, Cm, Cl, Cm, Cd],
        [Cd, Cm, Cm, Cl, Cl, Cm, Cm, Cd],
        [Cd, Cd, Cm, Cm, Cm, Cm, Cd, Cd],
    ]


def _body_side_4x12(pal: Palette) -> list[list]:
    """Body left/right side."""
    Am = pal.armor_mid; Ad = pal.armor_dark; As = pal.armor_shadow
    Ac = pal.accent; Acd = pal.accent_dark
    Cm = pal.cloth_mid; Cd = pal.cloth_dark
    return [
        [Ad, Am, Am, Ad],
        [As, Am, Am, Ad],
        [As, Ad, Am, Ad],
        [As, Am, Am, Ad],
        [Ad, Am, Am, Ad],
        [Ad, Ad, Ad, Ad],
        [Acd,Ac, Ac, Acd],
        [Acd,Ac, Ac, Acd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cd, Cd, Cd],
    ]


def _body_top_8x4(pal: Palette) -> list[list]:
    """Body top (shoulders)."""
    Am = pal.armor_mid; Ad = pal.armor_dark; As = pal.armor_shadow
    return [
        [As, Ad, Ad, Ad, Ad, Ad, Ad, As],
        [Ad, Am, Am, Am, Am, Am, Am, Ad],
        [Ad, Am, Am, Am, Am, Am, Am, Ad],
        [As, Ad, Ad, Ad, Ad, Ad, Ad, As],
    ]


def _body_bottom_8x4(pal: Palette) -> list[list]:
    """Body bottom (hips)."""
    Cm = pal.cloth_mid; Cd = pal.cloth_dark
    return [
        [Cd, Cd, Cm, Cm, Cm, Cm, Cd, Cd],
        [Cd, Cm, Cm, Cm, Cm, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cm, Cm, Cm, Cm, Cd],
        [Cd, Cd, Cd, Cd, Cd, Cd, Cd, Cd],
    ]


# ── ARM patterns ─────────────────────────────────────────────────

def _arm_front_4x12(pal: Palette) -> list[list]:
    """Arm front — shoulder armor → sleeve → gauntlet."""
    Al = pal.armor_light; Am = pal.armor_mid; Ad = pal.armor_dark
    As = pal.armor_shadow; Ah = pal.armor_highlight
    Cl = pal.cloth_light; Cm = pal.cloth_mid; Cd = pal.cloth_dark
    S = pal.skin_light; Sm = pal.skin_mid
    return [
        [Ad, Am, Am, Ad],    # Shoulder plate
        [As, Al, Ah, Am],    # Shoulder
        [As, Am, Al, Ad],    # Upper arm armor
        [Ad, Am, Am, Ad],    # Arm armor
        [Cd, Cm, Cm, Cd],    # Sleeve
        [Cd, Cl, Cl, Cd],    # Sleeve
        [Cd, Cm, Cl, Cd],    # Sleeve
        [Ad, Am, Am, Ad],    # Gauntlet top
        [As, Am, Al, Am],    # Gauntlet
        [As, Al, Ah, Am],    # Gauntlet highlight
        [Ad, Am, Am, Ad],    # Gauntlet
        [Sm, S,  S,  Sm],    # Hand
    ]


def _arm_back_4x12(pal: Palette) -> list[list]:
    """Arm back."""
    Am = pal.armor_mid; Ad = pal.armor_dark; As = pal.armor_shadow
    Cm = pal.cloth_mid; Cd = pal.cloth_dark
    Sm = pal.skin_mid; Sd = pal.skin_dark
    return [
        [Ad, Am, Am, Ad],
        [As, Ad, Am, Ad],
        [As, Am, Ad, Ad],
        [Ad, Ad, Am, Ad],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Ad, Am, Am, Ad],
        [As, Ad, Am, Ad],
        [As, Am, Ad, Ad],
        [Ad, Ad, Am, Ad],
        [Sd, Sm, Sm, Sd],
    ]


def _arm_side_4x12(pal: Palette) -> list[list]:
    """Arm outer/inner side."""
    Am = pal.armor_mid; Ad = pal.armor_dark; As = pal.armor_shadow
    Cm = pal.cloth_mid; Cd = pal.cloth_dark
    Sm = pal.skin_mid; Sd = pal.skin_dark
    return [
        [Ad, Am, Am, Ad],
        [As, Am, Am, Ad],
        [As, Ad, Am, Ad],
        [Ad, Am, Am, Ad],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Ad, Am, Am, Ad],
        [As, Am, Am, Ad],
        [As, Ad, Am, Ad],
        [Ad, Am, Am, Ad],
        [Sd, Sm, Sm, Sd],
    ]


def _arm_top_4x4(pal: Palette) -> list[list]:
    """Arm top (shoulder cap)."""
    Am = pal.armor_mid; Ad = pal.armor_dark; Ah = pal.armor_highlight
    return [
        [Ad, Ad, Ad, Ad],
        [Ad, Am, Ah, Ad],
        [Ad, Ah, Am, Ad],
        [Ad, Ad, Ad, Ad],
    ]


def _arm_bottom_4x4(pal: Palette) -> list[list]:
    """Arm bottom (hand/wrist underside)."""
    S = pal.skin_light; Sm = pal.skin_mid; Sd = pal.skin_dark
    return [
        [Sd, Sm, Sm, Sd],
        [Sm, S,  S,  Sm],
        [Sm, S,  S,  Sm],
        [Sd, Sm, Sm, Sd],
    ]


# ── LEG patterns ─────────────────────────────────────────────────

def _leg_front_4x12(pal: Palette) -> list[list]:
    """Leg front — boot → pants."""
    Bl = pal.boot_light; Bm = pal.boot_mid; Bd = pal.boot_dark
    Cl = pal.cloth_light; Cm = pal.cloth_mid; Cd = pal.cloth_dark
    Ac = pal.accent; Acd = pal.accent_dark
    return [
        [Cd, Cm, Cm, Cd],    # Hip
        [Cd, Cl, Cl, Cd],    # Upper leg
        [Cd, Cm, Cl, Cd],    # Leg
        [Cd, Cl, Cm, Cd],    # Leg
        [Cd, Cm, Cl, Cd],    # Knee
        [Cd, Cl, Cl, Cd],    # Below knee
        [Acd,Ac, Ac, Acd],   # Boot top trim
        [Bd, Bm, Bm, Bd],    # Boot
        [Bd, Bl, Bm, Bd],    # Boot
        [Bd, Bm, Bl, Bd],    # Boot
        [Bd, Bl, Bm, Bd],    # Boot
        [Bd, Bd, Bd, Bd],    # Sole
    ]


def _leg_back_4x12(pal: Palette) -> list[list]:
    """Leg back."""
    Bm = pal.boot_mid; Bd = pal.boot_dark
    Cm = pal.cloth_mid; Cd = pal.cloth_dark
    Acd = pal.accent_dark
    return [
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Acd,Acd,Acd,Acd],
        [Bd, Bm, Bm, Bd],
        [Bd, Bm, Bm, Bd],
        [Bd, Bm, Bm, Bd],
        [Bd, Bm, Bm, Bd],
        [Bd, Bd, Bd, Bd],
    ]


def _leg_side_4x12(pal: Palette) -> list[list]:
    """Leg side."""
    Bm = pal.boot_mid; Bd = pal.boot_dark
    Cl = pal.cloth_light; Cm = pal.cloth_mid; Cd = pal.cloth_dark
    Acd = pal.accent_dark
    return [
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cl, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cl, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Acd,Acd,Acd,Acd],
        [Bd, Bm, Bm, Bd],
        [Bd, Bm, Bm, Bd],
        [Bd, Bm, Bm, Bd],
        [Bd, Bm, Bm, Bd],
        [Bd, Bd, Bd, Bd],
    ]


def _leg_top_4x4(pal: Palette) -> list[list]:
    """Leg top (waist)."""
    Cm = pal.cloth_mid; Cd = pal.cloth_dark
    return [
        [Cd, Cd, Cd, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cm, Cm, Cd],
        [Cd, Cd, Cd, Cd],
    ]


def _leg_bottom_4x4(pal: Palette) -> list[list]:
    """Leg bottom (sole)."""
    Bd = pal.boot_dark; Bdd = tuple(max(0, c - 15) for c in pal.boot_dark)
    return [
        [Bdd, Bd,  Bd,  Bdd],
        [Bd,  Bdd, Bdd, Bd ],
        [Bd,  Bdd, Bdd, Bd ],
        [Bdd, Bd,  Bd,  Bdd],
    ]


# ═══════════════════════════════════════════════════════════════════
# PATTERN DISPATCH — Maps (bone_name, face, width, height) → pattern
# ═══════════════════════════════════════════════════════════════════

def _get_pattern(bone_name: str, face: str, w: int, h: int, pal: Palette) -> list[list] | None:
    """Look up the hand-crafted pixel pattern for a given face."""

    # HEAD (8x8 cube)
    if bone_name == "head":
        if face == "front" and w == 8 and h == 8:
            return _head_front_8x8(pal)
        if face == "back" and w == 8 and h == 8:
            return _head_back_8x8(pal)
        if face == "top" and w == 8 and h == 8:
            return _head_top_8x8(pal)
        if face == "bottom" and w == 8 and h == 8:
            return _head_bottom_8x8(pal)
        if face == "left" and w == 8 and h == 8:
            return _head_side_8x8(pal, flip=False)
        if face == "right" and w == 8 and h == 8:
            return _head_side_8x8(pal, flip=True)

    # BODY (8x12x4 cube)
    if bone_name == "body":
        if face == "front" and w == 8 and h == 12:
            return _body_front_8x12(pal)
        if face == "back" and w == 8 and h == 12:
            return _body_back_8x12(pal)
        if face in ("left", "right") and w == 4 and h == 12:
            return _body_side_4x12(pal)
        if face == "top" and w == 8 and h == 4:
            return _body_top_8x4(pal)
        if face == "bottom" and w == 8 and h == 4:
            return _body_bottom_8x4(pal)

    # ARMS (4x12x4 cube)
    if bone_name in ("right_arm", "left_arm"):
        if face == "front" and w == 4 and h == 12:
            return _arm_front_4x12(pal)
        if face == "back" and w == 4 and h == 12:
            return _arm_back_4x12(pal)
        if face in ("left", "right") and w == 4 and h == 12:
            return _arm_side_4x12(pal)
        if face == "top" and w == 4 and h == 4:
            return _arm_top_4x4(pal)
        if face == "bottom" and w == 4 and h == 4:
            return _arm_bottom_4x4(pal)

    # LEGS (4x12x4 cube)
    if bone_name in ("right_leg", "left_leg"):
        if face == "front" and w == 4 and h == 12:
            return _leg_front_4x12(pal)
        if face == "back" and w == 4 and h == 12:
            return _leg_back_4x12(pal)
        if face in ("left", "right") and w == 4 and h == 12:
            return _leg_side_4x12(pal)
        if face == "top" and w == 4 and h == 4:
            return _leg_top_4x4(pal)
        if face == "bottom" and w == 4 and h == 4:
            return _leg_bottom_4x4(pal)

    return None


# ═══════════════════════════════════════════════════════════════════
# MAIN PAINTER
# ═══════════════════════════════════════════════════════════════════

def paint_smart_texture(
    archetype: EntityArchetype,
    palette_name: str = "dark_knight",
    add_noise: bool = True,
    noise_amount: int = 4,
    seed: int = 42,
) -> Image.Image:
    """
    Generate a detailed, body-part-aware texture using hand-crafted
    pixel patterns for each face of each bone.

    Args:
        archetype: Entity model archetype
        palette_name: Key in PALETTES dict
        add_noise: Add subtle per-pixel noise for texture
        noise_amount: Max noise offset per channel (±)
        seed: Random seed for deterministic noise

    Returns:
        PIL Image at actual texture resolution (e.g., 64x64)
    """
    pal = PALETTES.get(palette_name, PALETTES["dark_knight"])
    w, h = archetype.texture_width, archetype.texture_height

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(seed)

    for bone in archetype.bones:
        for cube in bone.cubes:
            regions = compute_uv_regions(bone.name, cube)

            for region in regions:
                pattern = _get_pattern(
                    bone.name, region.face,
                    region.width, region.height, pal
                )

                if pattern is None:
                    continue

                # Validate pattern dimensions
                if len(pattern) != region.height or any(len(row) != region.width for row in pattern):
                    # Pattern size mismatch — skip (shouldn't happen with correct specs)
                    continue

                # Paint pixels
                for py in range(region.height):
                    for px in range(region.width):
                        color = pattern[py][px]
                        if color is None:
                            continue

                        ix = region.x + px
                        iy = region.y + py
                        if 0 <= ix < w and 0 <= iy < h:
                            if add_noise:
                                noise = tuple(
                                    max(0, min(255, c + rng.randint(-noise_amount, noise_amount)))
                                    for c in color
                                )
                                img.putpixel((ix, iy), (*noise, 255))
                            else:
                                img.putpixel((ix, iy), (*color, 255))

    return img


def list_smart_palettes() -> list[str]:
    """Return available smart palette names."""
    return list(PALETTES.keys())
