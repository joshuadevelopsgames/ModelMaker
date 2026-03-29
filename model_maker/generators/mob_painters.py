"""
Smart painters for vanilla mob archetypes.

Each painter knows the anatomy of its mob type and places pixels
appropriately for each face of each bone at the correct UV coordinates.

Mob-specific painters handle non-standard dimensions:
- Skeleton: 2px-wide limbs
- Creeper: 4 legs, no arms, short legs (4x6x4)
- Villager: 8x10 head, nose (2x4x2), crossed arms, 6-deep body
- Iron Golem: 128x128 texture, huge body (18x12x11), 4x30 arms
- Zombie: same as player humanoid but 64x32 texture
"""

from PIL import Image
from ..knowledge.humanoid import EntityArchetype, compute_uv_regions
import random


# ═══════════════════════════════════════════════════════════════════
# PALETTE DEFINITIONS FOR EACH MOB TYPE
# ═══════════════════════════════════════════════════════════════════

class MobPalette:
    """Generic palette holder — stores named colors as a dict."""
    def __init__(self, **colors):
        self._colors = colors
        for k, v in colors.items():
            setattr(self, k, v)

    def get(self, name, default=(128, 128, 128)):
        return self._colors.get(name, default)


ZOMBIE_PALETTE = MobPalette(
    skin_light=(110, 145, 90),
    skin_mid=(88, 120, 72),
    skin_dark=(65, 95, 52),
    skin_shadow=(45, 68, 35),
    eye_white=(140, 160, 110),
    eye_iris=(80, 10, 10),
    eye_pupil=(30, 5, 5),
    hair=(40, 55, 30),
    shirt_light=(72, 140, 140),
    shirt_mid=(55, 110, 110),
    shirt_dark=(38, 80, 80),
    pants_light=(58, 50, 80),
    pants_mid=(42, 36, 60),
    pants_dark=(28, 24, 42),
    shoe_dark=(35, 28, 22),
)

SKELETON_PALETTE = MobPalette(
    bone_light=(210, 205, 195),
    bone_mid=(185, 180, 170),
    bone_dark=(155, 148, 138),
    bone_shadow=(120, 112, 102),
    eye_socket=(15, 15, 18),
    eye_glow=(40, 40, 45),
    rib_light=(195, 190, 180),
    rib_dark=(140, 135, 125),
    joint=(130, 122, 112),
)

CREEPER_PALETTE = MobPalette(
    skin_light=(95, 165, 75),
    skin_mid=(72, 140, 55),
    skin_dark=(50, 115, 38),
    skin_shadow=(32, 85, 22),
    spot_light=(55, 125, 42),
    spot_dark=(35, 95, 25),
    eye_black=(8, 8, 8),
    mouth_dark=(15, 15, 15),
    belly_light=(85, 150, 68),
    belly_dark=(60, 120, 45),
    foot_dark=(40, 90, 28),
)

VILLAGER_PALETTE = MobPalette(
    skin_light=(185, 155, 120),
    skin_mid=(160, 130, 98),
    skin_dark=(130, 105, 78),
    skin_shadow=(100, 78, 55),
    eye_white=(230, 230, 220),
    eye_iris=(55, 100, 50),
    eye_pupil=(20, 30, 15),
    nose_light=(170, 140, 108),
    nose_mid=(150, 120, 90),
    nose_dark=(125, 98, 72),
    robe_light=(120, 85, 50),
    robe_mid=(95, 65, 35),
    robe_dark=(68, 45, 22),
    robe_trim=(75, 108, 55),
    belt=(60, 45, 25),
    hair=(50, 38, 25),
)

IRON_GOLEM_PALETTE = MobPalette(
    iron_light=(195, 190, 180),
    iron_mid=(168, 162, 150),
    iron_dark=(135, 128, 118),
    iron_shadow=(100, 94, 85),
    iron_highlight=(220, 216, 208),
    crack_dark=(80, 72, 62),
    vine_light=(65, 120, 45),
    vine_dark=(42, 85, 28),
    eye_white=(200, 200, 195),
    eye_red=(140, 40, 35),
    nose_light=(180, 175, 165),
    nose_dark=(145, 138, 128),
    rust=(160, 110, 70),
)

ILLAGER_PALETTE = MobPalette(
    skin_light=(175, 170, 160),
    skin_mid=(150, 145, 135),
    skin_dark=(120, 115, 105),
    skin_shadow=(90, 85, 78),
    eye_white=(220, 220, 210),
    eye_iris=(100, 180, 100),
    eye_pupil=(20, 25, 15),
    nose_light=(160, 155, 145),
    nose_dark=(130, 125, 115),
    robe_light=(60, 55, 72),
    robe_mid=(42, 38, 55),
    robe_dark=(28, 25, 38),
    robe_trim=(140, 115, 50),
    belt=(80, 65, 30),
    brow=(70, 65, 58),
    hair=(45, 42, 38),
)


# ═══════════════════════════════════════════════════════════════════
# GENERIC PATTERN GENERATION HELPERS
# ═══════════════════════════════════════════════════════════════════

def _fill(w, h, color):
    """Create a solid fill pattern."""
    return [[color] * w for _ in range(h)]


def _gradient_v(w, h, color_top, color_bottom):
    """Create a vertical gradient pattern."""
    pattern = []
    for y in range(h):
        t = y / max(h - 1, 1)
        r = int(color_top[0] + (color_bottom[0] - color_top[0]) * t)
        g = int(color_top[1] + (color_bottom[1] - color_top[1]) * t)
        b = int(color_top[2] + (color_bottom[2] - color_top[2]) * t)
        pattern.append([(r, g, b)] * w)
    return pattern


def _bordered(w, h, fill_color, border_color, border_width=1):
    """Create a bordered rectangle pattern."""
    pattern = []
    for y in range(h):
        row = []
        for x in range(w):
            if x < border_width or x >= w - border_width or y < border_width or y >= h - border_width:
                row.append(border_color)
            else:
                row.append(fill_color)
        pattern.append(row)
    return pattern


# ═══════════════════════════════════════════════════════════════════
# ZOMBIE PAINTER
# ═══════════════════════════════════════════════════════════════════

def _zombie_pattern(bone, face, w, h, p):
    """Paint zombie-specific patterns."""
    if bone == "head":
        if face == "front" and w == 8 and h == 8:
            S = p.skin_light; Sm = p.skin_mid; Sd = p.skin_dark; Ss = p.skin_shadow
            Ew = p.eye_white; Ei = p.eye_iris; H = p.hair
            return [
                [H,  H,  H,  H,  H,  H,  H,  H ],
                [H,  Sd, H,  H,  H,  H,  Sd, H ],
                [Sd, Sm, Sm, S,  S,  Sm, Sm, Sd],
                [Sd, Ew, Ei, Sm, Sm, Ew, Ei, Sd],
                [Ss, Sm, Sd, S,  S,  Sm, Sd, Ss],
                [Ss, S,  Sm, Sd, Sd, Sm, S,  Ss],
                [Ss, Sm, Ss, Ss, Ss, Ss, Sm, Ss],
                [Ss, Ss, Sd, Sm, Sm, Sd, Ss, Ss],
            ]
        if face == "back" and w == 8 and h == 8:
            H = p.hair; Sd = p.skin_dark
            return [[H]*8, [H]*8, [H]*8, [Sd]*8, [Sd]*8, [Sd]*8, [Sd]*8, [Sd]*8]
        if face == "top":
            return _fill(w, h, p.hair)
        if face == "bottom":
            return _fill(w, h, p.skin_shadow)
        if face in ("left", "right"):
            S = p.skin_mid; Sd = p.skin_dark; H = p.hair; Ss = p.skin_shadow
            return [[H]*w, [H]*w, [Sd]*w, [S]*w, [S]*w, [Sd]*w, [Ss]*w, [Ss]*w]

    if bone == "body":
        Sl = p.shirt_light; Sm = p.shirt_mid; Sd = p.shirt_dark
        if face == "front" and w == 8 and h == 12:
            return [
                [Sd, Sm, Sm, Sl, Sl, Sm, Sm, Sd],
                [Sd, Sl, Sm, Sm, Sm, Sm, Sl, Sd],
                [Sd, Sm, Sl, Sl, Sl, Sl, Sm, Sd],
                [Sd, Sm, Sl, Sm, Sm, Sl, Sm, Sd],
                [Sd, Sm, Sm, Sl, Sl, Sm, Sm, Sd],
                [Sd, Sd, Sm, Sm, Sm, Sm, Sd, Sd],
            ] + [[p.pants_mid]*8, [p.pants_light]*8, [p.pants_mid]*8,
                 [p.pants_mid]*8, [p.pants_dark]*8, [p.pants_dark]*8]
        if face == "back" and w == 8:
            return _gradient_v(w, h, Sd, p.pants_dark)
        return _gradient_v(w, h, Sm, Sd)

    if bone in ("right_arm", "left_arm"):
        Sl = p.shirt_light; Sm = p.shirt_mid; Sd = p.shirt_dark
        Sk = p.skin_mid; Skd = p.skin_dark
        if face in ("front", "back") and h == 12:
            return ([[Sm]*w]*3 + [[Sl]*w]*3 + [[Sm]*w]*2 +
                    [[Skd]*w] + [[Sk]*w]*2 + [[Skd]*w])
        return _gradient_v(w, h, Sm, Skd)

    if bone in ("right_leg", "left_leg"):
        Pl = p.pants_light; Pm = p.pants_mid; Pd = p.pants_dark
        Sh = p.shoe_dark
        if face in ("front", "back") and h == 12:
            return ([[Pm]*w]*2 + [[Pl]*w]*2 + [[Pm]*w]*2 +
                    [[Pd]*w]*2 + [[Sh]*w]*4)
        return _gradient_v(w, h, Pm, Sh)

    return None


# ═══════════════════════════════════════════════════════════════════
# SKELETON PAINTER
# ═══════════════════════════════════════════════════════════════════

def _skeleton_pattern(bone, face, w, h, p):
    """Paint skeleton-specific patterns."""
    if bone == "head":
        if face == "front" and w == 8 and h == 8:
            B = p.bone_light; Bm = p.bone_mid; Bd = p.bone_dark; Bs = p.bone_shadow
            E = p.eye_socket; Eg = p.eye_glow
            return [
                [Bs, Bd, Bm, B,  B,  Bm, Bd, Bs],
                [Bd, B,  B,  B,  B,  B,  B,  Bd],
                [Bd, B,  Bm, B,  B,  Bm, B,  Bd],
                [Bs, E,  E,  Bm, Bm, E,  E,  Bs],
                [Bs, Eg, E,  B,  B,  Eg, E,  Bs],
                [Bd, Bm, B,  Bd, Bd, B,  Bm, Bd],
                [Bs, Bd, Bs, Bd, Bd, Bs, Bd, Bs],
                [Bs, Bs, Bd, Bm, Bm, Bd, Bs, Bs],
            ]
        if face == "top":
            return _fill(w, h, p.bone_mid)
        if face == "bottom":
            return _bordered(w, h, p.bone_dark, p.bone_shadow)
        return _gradient_v(w, h, p.bone_light, p.bone_dark)

    if bone == "body":
        B = p.bone_light; Bm = p.bone_mid; Bd = p.bone_dark; Bs = p.bone_shadow
        R = p.rib_light; Rd = p.rib_dark
        if face == "front" and w == 8 and h == 12:
            return [
                [Bs, Bd, Bm, B,  B,  Bm, Bd, Bs],
                [Bs, R,  Rd, Bm, Bm, Rd, R,  Bs],
                [Bs, Rd, R,  Bm, Bm, R,  Rd, Bs],
                [Bs, R,  Rd, Bm, Bm, Rd, R,  Bs],
                [Bs, Rd, R,  Bm, Bm, R,  Rd, Bs],
                [Bs, R,  Rd, Bm, Bm, Rd, R,  Bs],
                [Bs, Bd, Bm, B,  B,  Bm, Bd, Bs],
                [Bs, Bs, Bd, Bm, Bm, Bd, Bs, Bs],
                [Bs, Bs, Bd, Bm, Bm, Bd, Bs, Bs],
                [Bs, Bs, Bd, Bm, Bm, Bd, Bs, Bs],
                [Bs, Bs, Bd, Bd, Bd, Bd, Bs, Bs],
                [Bs, Bs, Bs, Bd, Bd, Bs, Bs, Bs],
            ]
        return _gradient_v(w, h, Bm, Bs)

    # Thin limbs (2px wide)
    if bone in ("right_arm", "left_arm", "right_leg", "left_leg"):
        B = p.bone_mid; Bd = p.bone_dark; J = p.joint
        if w == 2 and h == 12:
            return [[B, Bd]]*3 + [[J, J]] + [[B, Bd]]*4 + [[J, J]] + [[Bd, Bd]]*3
        if w == 2 and h == 2:
            return [[J, J], [Bd, Bd]]
        return _fill(w, h, p.bone_dark)

    return None


# ═══════════════════════════════════════════════════════════════════
# CREEPER PAINTER
# ═══════════════════════════════════════════════════════════════════

def _creeper_pattern(bone, face, w, h, p):
    """Paint creeper-specific patterns — the iconic mottled green skin + face."""
    S = p.skin_light; Sm = p.skin_mid; Sd = p.skin_dark; Ss = p.skin_shadow
    Sp = p.spot_light; Spd = p.spot_dark

    if bone == "head":
        if face == "front" and w == 8 and h == 8:
            E = p.eye_black; M = p.mouth_dark
            return [
                [Sm, S,  Sp, S,  S,  Sp, S,  Sm],
                [Sd, Sm, S,  Sm, Sm, S,  Sm, Sd],
                [Sd, E,  E,  Sm, Sm, E,  E,  Sd],
                [Sm, E,  E,  Sd, Sd, E,  E,  Sm],
                [S,  Sm, Sd, M,  M,  Sd, Sm, S ],
                [Sm, S,  M,  M,  M,  M,  S,  Sm],
                [Sd, Sm, M,  Sm, Sm, M,  Sm, Sd],
                [Ss, Sd, Sm, M,  M,  Sm, Sd, Ss],
            ]
        if face == "top":
            # Mottled top
            return [
                [Sm, S,  Sp, S,  S,  Sp, S,  Sm],
                [S,  Sp, S,  Sm, Sm, S,  Sp, S ],
                [Sp, S,  Sm, S,  S,  Sm, S,  Sp],
                [S,  Sm, S,  Sp, Sp, S,  Sm, S ],
                [Sm, S,  Sp, S,  S,  Sp, S,  Sm],
                [S,  Sp, S,  Sm, Sm, S,  Sp, S ],
                [Sp, S,  Sm, S,  S,  Sm, S,  Sp],
                [Sm, S,  S,  Sm, Sm, S,  S,  Sm],
            ]
        # Other head faces — mottled green
        pattern = []
        for y in range(h):
            row = []
            for x in range(w):
                if (x + y) % 3 == 0:
                    row.append(Sp)
                elif (x + y) % 5 == 0:
                    row.append(Sd)
                else:
                    row.append(Sm)
            pattern.append(row)
        return pattern

    if bone == "body":
        Bl = p.belly_light; Bd2 = p.belly_dark
        if face == "front" and w == 8 and h == 12:
            return [
                [Sd, Sm, S,  Sp, Sp, S,  Sm, Sd],
                [Sd, S,  Sm, S,  S,  Sm, S,  Sd],
                [Sm, Sp, S,  Sm, Sm, S,  Sp, Sm],
                [S,  Sm, Bl, Bl, Bl, Bl, Sm, S ],
                [Sm, S,  Bl, Bl, Bl, Bl, S,  Sm],
                [Sd, Sm, Bl, Bl, Bl, Bl, Sm, Sd],
                [Sd, S,  Bd2,Bl, Bl, Bd2,S,  Sd],
                [Sm, Sd, Bd2,Bd2,Bd2,Bd2,Sd, Sm],
                [Sd, Sm, S,  Sm, Sm, S,  Sm, Sd],
                [Ss, Sd, Sm, S,  S,  Sm, Sd, Ss],
                [Ss, Sd, Sm, Sd, Sd, Sm, Sd, Ss],
                [Ss, Ss, Sd, Sd, Sd, Sd, Ss, Ss],
            ]
        # Other body faces
        pattern = []
        for y in range(h):
            row = []
            for x in range(w):
                if (x + y * 2) % 4 == 0:
                    row.append(Sp)
                elif y < h // 3:
                    row.append(Sm)
                elif y < 2 * h // 3:
                    row.append(S)
                else:
                    row.append(Sd)
            pattern.append(row)
        return pattern

    # Creeper legs (4x6x4) — all 4 use same UV
    if "leg" in bone:
        F = p.foot_dark
        if face == "front" and w == 4 and h == 6:
            return [
                [Sd, Sm, Sm, Sd],
                [Sd, S,  S,  Sd],
                [Sm, Sp, S,  Sm],
                [Sd, Sm, Sp, Sd],
                [Ss, Sd, Sm, Ss],
                [F,  F,  F,  F ],
            ]
        if face == "bottom":
            return _fill(w, h, F)
        if face == "top":
            return _fill(w, h, Sd)
        # Side faces
        if h == 6:
            return [[Sd]*w, [Sm]*w, [S]*w, [Sm]*w, [Sd]*w, [p.foot_dark]*w]
        return _fill(w, h, Sm)

    return None


# ═══════════════════════════════════════════════════════════════════
# VILLAGER PAINTER
# ═══════════════════════════════════════════════════════════════════

def _villager_pattern(bone, face, w, h, p):
    """Paint villager-specific patterns — big head, nose, robes."""
    if bone == "head":
        # Villager head is 8x10x8 (taller than player)
        if face == "front" and w == 8 and h == 10:
            S = p.skin_light; Sm = p.skin_mid; Sd = p.skin_dark; Ss = p.skin_shadow
            Ew = p.eye_white; Ei = p.eye_iris; Ep = p.eye_pupil; H = p.hair
            return [
                [H,  H,  H,  H,  H,  H,  H,  H ],
                [H,  H,  H,  H,  H,  H,  H,  H ],
                [Sd, S,  S,  S,  S,  S,  S,  Sd],
                [Sd, Sm, S,  S,  S,  S,  Sm, Sd],
                [Sd, Ew, Ei, Sm, Sm, Ew, Ei, Sd],
                [Sd, Sm, Ep, S,  S,  Sm, Ep, Sd],
                [Ss, Sm, S,  S,  S,  S,  Sm, Ss],
                [Ss, S,  S,  Sm, Sm, S,  S,  Ss],
                [Ss, Sm, Sd, Sd, Sd, Sd, Sm, Ss],
                [Ss, Ss, Sm, Sm, Sm, Sm, Ss, Ss],
            ]
        if face == "top":
            return _fill(w, h, p.hair)
        if face == "bottom":
            return _fill(w, h, p.skin_shadow)
        # Sides (8x10)
        if h == 10:
            H = p.hair; S = p.skin_mid; Sd = p.skin_dark; Ss = p.skin_shadow
            return ([[H]*w]*2 + [[Sd]*w] + [[S]*w]*4 + [[Sd]*w] + [[Ss]*w]*2)
        return _gradient_v(w, h, p.skin_mid, p.skin_shadow)

    if bone == "nose":
        Nl = p.nose_light; Nm = p.nose_mid; Nd = p.nose_dark
        if face == "front" and w == 2 and h == 4:
            return [[Nl, Nl], [Nm, Nl], [Nm, Nm], [Nd, Nd]]
        if w == 2 and h == 4:
            return [[Nl]*2, [Nm]*2, [Nm]*2, [Nd]*2]
        return _fill(w, h, Nm)

    if bone == "body":
        Rl = p.robe_light; Rm = p.robe_mid; Rd = p.robe_dark; Rt = p.robe_trim; B = p.belt
        if face == "front" and w == 8:
            if h == 12:  # Main body
                return [
                    [Rd, Rm, Rl, Rm, Rm, Rl, Rm, Rd],
                    [Rd, Rl, Rm, Rl, Rl, Rm, Rl, Rd],
                    [Rd, Rm, Rl, Rl, Rl, Rl, Rm, Rd],
                    [Rd, Rm, Rl, Rm, Rm, Rl, Rm, Rd],
                    [Rd, Rm, Rm, Rl, Rl, Rm, Rm, Rd],
                    [B,  B,  B,  B,  B,  B,  B,  B ],
                    [Rd, Rm, Rl, Rm, Rm, Rl, Rm, Rd],
                    [Rd, Rl, Rm, Rl, Rl, Rm, Rl, Rd],
                    [Rd, Rm, Rl, Rl, Rl, Rl, Rm, Rd],
                    [Rd, Rm, Rl, Rm, Rm, Rl, Rm, Rd],
                    [Rt, Rt, Rt, Rt, Rt, Rt, Rt, Rt],
                    [Rd, Rd, Rm, Rm, Rm, Rm, Rd, Rd],
                ]
                # Robe overlay (18 tall, inflated) — use similar robe pattern
            if h == 18:
                rows = []
                for y in range(18):
                    t = y / 17
                    if y == 8:
                        rows.append([B]*w)
                    elif y == 16:
                        rows.append([Rt]*w)
                    else:
                        base = tuple(int(Rl[i] + (Rd[i] - Rl[i]) * t) for i in range(3))
                        rows.append([base]*w)
                return rows
        # Other body faces
        return _gradient_v(w, h, Rm, Rd)

    if bone == "arms":
        Rl = p.robe_light; Rm = p.robe_mid; Rd = p.robe_dark
        Sk = p.skin_mid; Skd = p.skin_dark
        if w == 8 and h == 4:  # Shoulder bridge
            return [[Rd]*8, [Rm]*8, [Rm]*8, [Rd]*8]
        if w == 4 and h == 8:  # Individual arms
            return ([[Rm]*4]*2 + [[Rl]*4]*2 + [[Rm]*4]*2 + [[Skd]*4] + [[Sk]*4])
        return _fill(w, h, Rm)

    if bone in ("right_leg", "left_leg"):
        Rl = p.robe_light; Rm = p.robe_mid; Rd = p.robe_dark
        if h == 12:
            return ([[Rm]*w]*4 + [[Rl]*w]*4 + [[Rm]*w]*2 + [[Rd]*w]*2)
        return _fill(w, h, Rm)

    return None


# ═══════════════════════════════════════════════════════════════════
# IRON GOLEM PAINTER
# ═══════════════════════════════════════════════════════════════════

def _iron_golem_pattern(bone, face, w, h, p):
    """Paint iron golem patterns — cracked iron, vines, glowing eyes."""
    Il = p.iron_light; Im = p.iron_mid; Id = p.iron_dark
    Is = p.iron_shadow; Ih = p.iron_highlight; Cr = p.crack_dark
    Vl = p.vine_light; Vd = p.vine_dark; Ru = p.rust

    if bone == "head":
        # Head has two cubes: main head (8x10x8) and nose (2x4x2)
        if face == "front" and w == 8 and h == 10:
            Er = p.eye_red; Ew = p.eye_white
            return [
                [Is, Id, Im, Il, Il, Im, Id, Is],
                [Id, Im, Il, Ih, Ih, Il, Im, Id],
                [Id, Il, Im, Il, Il, Im, Il, Id],
                [Is, Ew, Er, Im, Im, Ew, Er, Is],
                [Is, Id, Im, Il, Il, Im, Id, Is],
                [Id, Im, Il, Im, Im, Il, Im, Id],
                [Is, Id, Im, Cr, Cr, Im, Id, Is],
                [Is, Cr, Id, Id, Id, Id, Cr, Is],
                [Is, Id, Cr, Im, Im, Cr, Id, Is],
                [Is, Is, Id, Id, Id, Id, Is, Is],
            ]
        if w == 2 and h == 4:  # Nose
            Nl = p.nose_light; Nd = p.nose_dark
            return [[Nl, Nl], [Nl, Nd], [Nd, Nd], [Nd, Nd]]
        if face == "top":
            return _fill(w, h, Im)
        return _gradient_v(w, h, Im, Is)

    if bone == "body":
        # Body: 18x12x11 (main) and 9x5x6 (waist)
        if w == 18 and h == 12:
            if face == "front":
                pattern = []
                for y in range(12):
                    row = []
                    for x in range(18):
                        if x < 2 or x >= 16:
                            row.append(Is)
                        elif y < 2:
                            row.append(Im)
                        elif y == 5 and 6 <= x <= 11:
                            row.append(Vl if x % 2 == 0 else Vd)
                        elif y == 6 and 7 <= x <= 10:
                            row.append(Vd)
                        elif (x + y * 3) % 11 == 0:
                            row.append(Cr)
                        elif (x + y) % 7 == 0:
                            row.append(Ru)
                        elif y < 4:
                            row.append(Il)
                        elif y < 8:
                            row.append(Im)
                        else:
                            row.append(Id)
                    pattern.append(row)
                return pattern
            return _gradient_v(w, h, Im, Is)
        if w == 9:  # Waist piece
            return _gradient_v(w, h, Id, Is)
        return _gradient_v(w, h, Im, Id)

    if bone in ("right_arm", "left_arm"):
        # Arms: 4x30x6 — very long!
        if face == "front" and h == 30:
            pattern = []
            for y in range(30):
                row = []
                for x in range(w):
                    if y < 3:
                        row.append(Im)
                    elif y == 3:
                        row.append(Cr if x % 2 == 0 else Im)
                    elif y < 10:
                        row.append(Il if x % 2 == (y % 2) else Im)
                    elif y < 20:
                        c = Im if (x + y) % 3 != 0 else Id
                        if y == 15 and x < w:
                            c = Ru
                        row.append(c)
                    elif y < 27:
                        row.append(Id if x % 2 == (y % 2) else Is)
                    else:
                        row.append(Is)
                pattern.append(row)
            return pattern
        if h == 30:
            return _gradient_v(w, h, Im, Is)
        return _fill(w, h, Id)

    if bone in ("right_leg", "left_leg"):
        # Legs: 6x16x5
        if h == 16:
            pattern = []
            for y in range(16):
                row = []
                for x in range(w):
                    if y < 2:
                        row.append(Im)
                    elif y < 10:
                        c = Il if (x + y) % 3 != 0 else Im
                        row.append(c)
                    elif y < 14:
                        row.append(Id if x % 2 == (y % 2) else Im)
                    else:
                        row.append(Is)
                pattern.append(row)
            return pattern
        return _fill(w, h, Id)

    return None


# ═══════════════════════════════════════════════════════════════════
# ILLAGER PAINTER
# ═══════════════════════════════════════════════════════════════════

def _illager_pattern(bone, face, w, h, p):
    """Paint illager (evoker/vindicator) patterns."""
    if bone == "head":
        if face == "front" and w == 8 and h == 10:
            S = p.skin_light; Sm = p.skin_mid; Sd = p.skin_dark; Ss = p.skin_shadow
            Ew = p.eye_white; Ei = p.eye_iris; Ep = p.eye_pupil
            Bw = p.brow; H = p.hair
            return [
                [H,  H,  H,  H,  H,  H,  H,  H ],
                [H,  H,  H,  H,  H,  H,  H,  H ],
                [Bw, Bw, Bw, S,  S,  Bw, Bw, Bw],
                [Sd, Bw, Bw, Sm, Sm, Bw, Bw, Sd],
                [Sd, Ew, Ei, Sm, Sm, Ew, Ei, Sd],
                [Sd, Sm, Ep, S,  S,  Sm, Ep, Sd],
                [Ss, Sm, S,  S,  S,  S,  Sm, Ss],
                [Ss, S,  Sm, Sd, Sd, Sm, S,  Ss],
                [Ss, Sm, Sd, Sd, Sd, Sd, Sm, Ss],
                [Ss, Ss, Sm, Sm, Sm, Sm, Ss, Ss],
            ]
        if face == "top":
            return _fill(w, h, p.hair)
        if face == "bottom":
            return _fill(w, h, p.skin_shadow)
        if h == 10:
            H = p.hair; S = p.skin_mid; Sd = p.skin_dark; Ss = p.skin_shadow
            return ([[H]*w]*2 + [[Sd]*w] + [[S]*w]*4 + [[Sd]*w] + [[Ss]*w]*2)
        return _gradient_v(w, h, p.skin_mid, p.skin_shadow)

    if bone == "nose":
        Nl = p.nose_light; Nd = p.nose_dark
        if w == 2 and h == 4:
            return [[Nl, Nl], [Nl, Nd], [Nd, Nd], [Nd, Nd]]
        return _fill(w, h, Nl)

    if bone == "body":
        Rl = p.robe_light; Rm = p.robe_mid; Rd = p.robe_dark; Rt = p.robe_trim; B = p.belt
        if face == "front" and w == 8 and h == 12:
            return [
                [Rd, Rm, Rm, Rt, Rt, Rm, Rm, Rd],
                [Rd, Rl, Rm, Rm, Rm, Rm, Rl, Rd],
                [Rd, Rm, Rl, Rl, Rl, Rl, Rm, Rd],
                [Rd, Rm, Rl, Rm, Rm, Rl, Rm, Rd],
                [Rd, Rm, Rm, Rl, Rl, Rm, Rm, Rd],
                [B,  B,  B,  B,  B,  B,  B,  B ],
                [Rd, Rm, Rl, Rm, Rm, Rl, Rm, Rd],
                [Rd, Rl, Rm, Rl, Rl, Rm, Rl, Rd],
                [Rd, Rm, Rl, Rl, Rl, Rl, Rm, Rd],
                [Rd, Rm, Rm, Rm, Rm, Rm, Rm, Rd],
                [Rt, Rt, Rt, Rt, Rt, Rt, Rt, Rt],
                [Rd, Rd, Rm, Rm, Rm, Rm, Rd, Rd],
            ]
        if w == 8 and h == 18:
            return _gradient_v(w, h, Rm, Rd)
        return _gradient_v(w, h, Rm, Rd)

    if bone in ("right_arm", "left_arm"):
        Rl = p.robe_light; Rm = p.robe_mid; Rd = p.robe_dark
        Sk = p.skin_mid; Skd = p.skin_dark
        if h == 12:
            return ([[Rd]*w]*2 + [[Rm]*w]*3 + [[Rl]*w]*3 + [[Rm]*w]*2 + [[Skd]*w] + [[Sk]*w])
        return _fill(w, h, Rm)

    if bone in ("right_leg", "left_leg"):
        Rm = p.robe_mid; Rd = p.robe_dark
        return _gradient_v(w, h, Rm, Rd)

    return None


# ═══════════════════════════════════════════════════════════════════
# MASTER DISPATCH
# ═══════════════════════════════════════════════════════════════════

MOB_PAINTERS = {
    "zombie":     (_zombie_pattern,     ZOMBIE_PALETTE),
    "skeleton":   (_skeleton_pattern,   SKELETON_PALETTE),
    "creeper":    (_creeper_pattern,    CREEPER_PALETTE),
    "villager":   (_villager_pattern,   VILLAGER_PALETTE),
    "illager":    (_illager_pattern,    ILLAGER_PALETTE),
    "iron_golem": (_iron_golem_pattern, IRON_GOLEM_PALETTE),
}


def paint_mob_texture(
    archetype: EntityArchetype,
    mob_type: str,
    add_noise: bool = True,
    noise_amount: int = 3,
    seed: int = 42,
) -> Image.Image:
    """
    Generate a mob-specific texture using the appropriate painter.

    Args:
        archetype: The entity archetype (from knowledge base)
        mob_type: Key in MOB_PAINTERS (zombie, skeleton, creeper, etc.)
        add_noise: Add subtle per-pixel noise
        noise_amount: Max noise offset per channel
        seed: Random seed for deterministic output

    Returns:
        PIL Image at actual texture resolution
    """
    if mob_type not in MOB_PAINTERS:
        raise ValueError(f"Unknown mob type '{mob_type}'. Available: {list(MOB_PAINTERS.keys())}")

    painter_fn, palette = MOB_PAINTERS[mob_type]
    w, h = archetype.texture_width, archetype.texture_height

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(seed)

    for bone in archetype.bones:
        for cube in bone.cubes:
            regions = compute_uv_regions(bone.name, cube)

            for region in regions:
                pattern = painter_fn(bone.name, region.face, region.width, region.height, palette)

                if pattern is None:
                    continue

                # Validate dimensions
                if len(pattern) != region.height:
                    continue
                if any(len(row) != region.width for row in pattern):
                    continue

                for py in range(region.height):
                    for px in range(region.width):
                        color = pattern[py][px]
                        if color is None:
                            continue

                        ix = region.x + px
                        iy = region.y + py
                        if 0 <= ix < w and 0 <= iy < h:
                            if add_noise:
                                c = tuple(
                                    max(0, min(255, v + rng.randint(-noise_amount, noise_amount)))
                                    for v in color
                                )
                                img.putpixel((ix, iy), (*c, 255))
                            else:
                                img.putpixel((ix, iy), (*color, 255))

    return img
