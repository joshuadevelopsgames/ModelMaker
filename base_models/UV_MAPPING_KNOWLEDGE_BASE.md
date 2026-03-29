# Minecraft Java Edition — Box UV Mapping (Mob Skins & GeckoLib)

## Box-UV System

**Java Edition** mob skins and GeckoLib-style JSON box models use **box UV**: each cube unwraps into a cross-shaped pattern on the texture atlas. (The same layout appears in Bedrock resource JSON; this doc targets Java mods and vanilla skin mapping.) For a cube of size **(W, H, D)** placed at UV origin **(u, v)**, the six faces map as follows:

```
              ┌─────────┬─────────┐
              │  Top     │  Bottom  │
              │  (W × D) │  (W × D) │
              │ (u+D, v) │(u+D+W,v)│
┌─────────────┼─────────┼─────────┼──────────┐
│  Left       │  Front   │  Right   │  Back     │
│  (D × H)    │  (W × H) │  (D × H) │  (W × H)  │
│  (u, v+D)   │(u+D,v+D)│(u+D+W,  │(u+2D+W,  │
│             │         │  v+D)    │  v+D)     │
└─────────────┼─────────┼─────────┼──────────┘
              └─────────┴─────────┘
```

### Face Positions (exact formulas)

| Face   | UV Origin         | Size   |
|--------|-------------------|--------|
| Top    | (u + D, v)        | W × D  |
| Bottom | (u + D + W, v)    | W × D  |
| Left   | (u, v + D)        | D × H  |
| Front  | (u + D, v + D)    | W × H  |
| Right  | (u + D + W, v + D)| D × H  |
| Back   | (u + 2D + W, v+D) | W × H  |

**Total UV footprint**: width = 2*(D + W), height = D + H

---

## Coordinate System

- **X**: right (positive) / left (negative)
- **Y**: up (positive) / down (negative)
- **Z**: forward toward camera (negative) / backward away (positive)
- All measurements in **pixels** (1 pixel = 1/16 of a block in-game)
- Pivot points define the rotation center for each bone

---

## Standard Humanoid (Steve/Zombie/Skeleton archetype)

### Texture Layout (64×64)

The classic Steve skin layout. Upper half (rows 0–31) contains the main body. Lower half (rows 32–63) contains the second layer and mirrored limbs.

```
Texture Map (64×64):
Row 0–15:   Head (0,0)  |  Hat overlay (32,0)
Row 16–31:  Right Leg (0,16) | Body (16,16) | Right Arm (40,16)
Row 32–47:  Left Leg (16,48) | Left Arm (32,48)
Row 48–63:  Left Leg overlay (0,48) | Left Arm overlay (48,48)
```

### Head (8×8×8 cube, UV origin 0,0)

The head is 8 pixels wide, 8 tall, 8 deep.

**UV footprint**: 32 pixels wide × 16 pixels tall

```
Pixel map of head region (0,0) to (31,15):
Cols 0–7:    (unused/left padding)
Cols 8–15:   Top of head (8×8)     ← hair/top of skull
Cols 16–23:  Bottom of head (8×8)  ← chin underside
Row 0–7:     Top + Bottom faces
Row 8–15:    Left(0,8) | Front(8,8) | Right(16,8) | Back(24,8)
```

#### Facial Features on Front Face (8,8) — 8×8 pixels

```
Row 8:   ████████  forehead (skin color)
Row 9:   ████████  forehead (skin color, sometimes eyebrow)
Row 10:  █▓██▓███  EYES — pixels (9,10) and (12,10) are pupils
Row 11:  ████████  eye-level (white of eye at (10,10), (11,10), (13,10))
Row 12:  ████████  nose bridge (slightly darker pixel at (11,12))
Row 13:  ████████  mouth level — (10,13) to (13,13) darker for mouth
Row 14:  ████████  chin
Row 15:  ████████  chin/jawline
```

**Key facial feature positions (on 8×8 front face starting at texture pixel 8,8):**

| Feature     | Local X  | Local Y | Texture X | Texture Y | Notes |
|-------------|----------|---------|-----------|-----------|-------|
| Left eye    | 1–2      | 2–3     | 9–10      | 10–11     | 2×2 px, dark pupil |
| Right eye   | 5–6      | 2–3     | 13–14     | 10–11     | 2×2 px, dark pupil |
| Nose        | 3–4      | 4       | 11–12     | 12        | 1–2 px, darker shade |
| Mouth       | 2–5      | 5       | 10–13     | 13        | 4 px wide, dark |

### Body (8×12×4 cube, UV origin 16,16)

UV footprint: 24 pixels wide × 16 pixels tall

```
(16,16) to (39,31):
Cols 16–19:  Left side (4×12)
Cols 20–27:  Front torso (8×12)
Cols 28–31:  Right side (4×12)
Cols 32–39:  Back torso (8×12)
Top: (20,16) 8×4
Bottom: (28,16) 8×4
```

**Front torso features (20,20) — 8×12:**
- Rows 0–3: chest/collar area
- Rows 4–7: mid-torso (belt line often at row 8)
- Rows 8–11: lower torso/waist

### Arms (4×12×4 cubes)

Right Arm UV origin: (40,16) — 16 px wide × 16 px tall
Left Arm UV origin: (32,48) — 16 px wide × 16 px tall

```
Arm face layout at (40,16):
(40,16)–(43,19): Top of arm
(44,16)–(47,19): Bottom of arm
(40,20)–(43,27): Inner side (4×12)
(44,20)–(47,27): Front of arm (4×12)
(48,20)–(51,27): Outer side (4×12)
(52,20)–(55,27): Back of arm (4×12)
```

### Legs (4×12×4 cubes)

Right Leg UV origin: (0,16) — 16 px wide × 16 px tall
Left Leg UV origin: (16,48) — 16 px wide × 16 px tall

---

## Mob-Specific UV Maps

### Zombie

**Identical to Steve layout.** 64×64 texture. Same UV positions for all body parts. The visual difference is purely in the painted texture (green skin, torn clothes).

Zombie-specific painting conventions:
- Skin: green tones (#5a8731 base, #3d6b21 shadow, #79a34f highlight)
- Eyes: dark pits — no white sclera, just dark pupils at (9,10)/(13,10)
- Shirt: typically teal (#3eb19f) with darker torn edges
- Pants: dark blue/indigo (#2c2ea3)
- Shoes: dark gray (#444444)

### Skeleton

**64×32 texture** (half height — no second layer).

Thin limbs: arms are 2×12×2, legs are 2×12×2.

For a 2×12×2 arm cube at UV (40,16):
- UV footprint: 8 px wide × 14 px tall (2D+2W=8, D+H=14)
- Front face at (42,18): only 2×12 pixels!

Skeleton painting:
- Entire texture is bone-white (#c1c1c1) with gray shadows (#a0a0a0)
- Head: skull features — dark eye sockets at (9,10)/(13,10), no nose, horizontal mouth line
- Ribs visible on body front face
- Joints slightly darker at limb connections

### Creeper

**64×32 texture.** Unique body plan — no arms.

Head (8×8×8) at UV (0,0): same layout as humanoid.
Body (8×12×4) at UV (16,16): same layout as humanoid.
All 4 legs (4×6×4) share UV (0,16): 16 px wide × 10 px tall.

Leg UV footprint for 4×6×4 cube:
- Top: (4,16) 4×4
- Front: (4,20) 4×6
- Left: (0,20) 4×6
- Right: (8,20) 4×6
- Back: (12,20) 4×6

Creeper painting:
- All-over green mottled pattern (#4aa84a base, #2e8b2e dark, #5cc55c light)
- Face is ICONIC: dark pixels forming sad/angry expression
  - Eyes: (9,10) and (12,10) — 2×2 dark squares, NO gap between brow and eye
  - Mouth: (9,13) to (14,15) — distinctive frown shape, open rectangle

```
Creeper face (front of head, 8×8 at pixel 8,8):
Row 10: ··██··██  (eyes)
Row 11: ··██··██  (eyes lower)
Row 12: ········  (bridge)
Row 13: ·██████·  (mouth top)
Row 14: ·█····█·  (mouth sides)
Row 15: ·██████·  (mouth bottom)
```

### Villager

**64×64 texture.** Distinctive features: 10-unit tall head, nose, brim hat, crossed arms.

Head (8×10×8) at UV (0,0):
- UV footprint: 32 px wide × 18 px tall (vs humanoid's 16 tall)
- Front face at (8,8): 8×10 pixels (taller face!)

Nose (2×4×2) at UV (24,0):
- Tiny cross unwrap at (24,0)
- Front face at (26,2): 2×4 pixels

```
Villager face (front of head 8×10 at pixel 8,8):
Row 8–9:   forehead (skin color, partially hidden by hat brim)
Row 10:     ·█····█·  eyebrows
Row 11:     ██····██  eyes (green iris typical)
Row 12:     ········  gap
Row 13–16:  nose protrudes (rendered by separate nose bone)
Row 17:     ········  chin
```

**Villager eye positions (on 8×10 front face):**
- Left eye: local (1,3)–(2,3) → texture (9,11)–(10,11)
- Right eye: local (5,3)–(6,3) → texture (13,11)–(14,11)
- Eyes are typically GREEN (#2e8b2e) with dark pupil

Body (8×12×6) at UV (16,20):
- Deeper body (6 instead of 4) — robe appearance
- UV footprint: 28 px wide × 18 px tall

Arms — crossed arms are THREE cubes sharing the "arms" bone:
- Right arm piece at UV (44,22)
- Left arm piece at UV (44,22) (mirrored)
- Connecting piece at UV (40,38)
- Default rotation [-42.97°, 0, 0] crosses them in front of body

Hat brim (16×1×16) at UV (0,32):
- Huge flat brim
- UV footprint: 64 px wide × 17 px tall (takes up most of row 32–48)

### Iron Golem

**128×128 texture** — double resolution for the large mob.

Head (8×10×8) at UV (0,0): similar to villager proportions.
Nose (2×4×2) at UV (24,0): same as villager — iron golems have noses too!

Body (18×12×11) at UV (0,40):
- Massive body
- UV footprint: 58 px wide × 23 px tall
- Front face at (11,51): 18×12 pixels — enough room for crack/vine details

Arms (4×30×6) at UV (60,21) / (60,58):
- Extremely tall arms (30 pixels!)
- UV footprint: 20 px wide × 36 px tall per arm

Legs (6×16×5) at UV (37,0) / (60,0):
- UV footprint: 22 px wide × 21 px tall per leg

Iron Golem painting:
- Body: iron gray (#a3a39e) with rust stains (#8b6d43)
- Vine/crack details on torso and limbs
- Eyes: small red dots typical for golems — slightly menacing
- Nose: similar to villager's nose shape
- No visible mouth

### Phantom

**64×64 texture.** Flying mob — wings instead of limbs.

Body (5×3×9) at UV (0,8):
- UV footprint: 28 px wide × 12 px tall
- Front face at (9,11): 5×3 pixels (very small)

Head (7×3×5) at UV (0,0):
- UV footprint: 24 px wide × 8 px tall
- Front face at (5,5): 7×3 pixels
- Eyes: GREEN glowing dots on the tiny face

Wings (6×2×9) at UV (23,12):
- UV footprint: 30 px wide × 11 px tall per wing
- Right wing mirrors left

Wing tips (13×1×9) at UV (16,24):
- Very wide, thin membrane

Tail base (3×2×6) at UV (3,20)
Tail tip (1×1×6) at UV (4,29)

Phantom painting:
- Body: dark blue-gray (#3b4152)
- Wing membrane: deep blue (#2a3a5c) with lighter edges
- Eyes: bright green (#00ff00) — 2 pixels on the tiny head face
- Underbelly: slightly lighter
- Wing tips: gradient from body color to near-transparent

---

## Universal Painting Rules

### Color Palette Construction
Every mob texture uses 3–5 shades per material:
1. **Highlight** — top/light-facing surfaces
2. **Base** — primary color
3. **Shadow** — underside/creases
4. **Dark** — deepest recesses
5. **Accent** — eyes, details, markings

### Shading Conventions
- **Top faces**: lightest shade (lit from above)
- **Front faces**: base color
- **Side faces**: one shade darker
- **Bottom faces**: darkest shade
- **Back faces**: slightly darker than front

### Eye Conventions Across Mobs

| Mob          | Eye Size | Eye Color      | Position (on front face) | Style |
|-------------|----------|----------------|-------------------------|-------|
| Zombie      | 2×2      | Dark (#1a1a1a) | rows 2–3, cols 1–2/5–6  | Hollow dark pits |
| Skeleton    | 2×1      | Dark (#0a0a0a) | row 2, cols 1–2/5–6     | Empty sockets |
| Creeper     | 2×2      | Dark (#0d0d0d) | rows 2–3, cols 1–2/4–5  | Iconic sad face |
| Villager    | 2×1      | Green (#2e8b2e)| row 3, cols 1–2/5–6     | Green with pupil |
| Iron Golem  | 1×1      | Red (#b02e26)  | row 3, cols 2/5         | Tiny red dots |
| Phantom     | 1×1      | Green (#00ff00)| row 1, cols 2/5         | Bright green glow |

### Feature Placement Scaling

For different head sizes, facial features scale proportionally:

| Head Size | Eye Row | Eye Cols | Mouth Row | Notes |
|-----------|---------|----------|-----------|-------|
| 8×8       | 2–3     | 1–2/5–6  | 5         | Standard humanoid |
| 8×10      | 3–4     | 1–2/5–6  | 7         | Villager (taller head) |
| 7×3       | 1       | 2/5      | N/A       | Phantom (tiny head) |

---

## Animation Bone Mapping

### Standard Humanoid Walk Cycle
- `body`: slight Y bounce (±0.5 units, sinusoidal)
- `leftLeg`: X rotation -45° to +45° (opposite phase to rightLeg)
- `rightLeg`: X rotation +45° to -45°
- `leftArm`: X rotation +45° to -45° (opposite to left leg for natural gait)
- `rightArm`: X rotation -45° to +45°
- `head`: independent (faces movement direction)

### Creeper Walk
- All 4 legs alternate in diagonal pairs (like a quadruped)
- `leg0`+`leg3` move together, `leg1`+`leg2` move together
- Shorter range: ±30° (shorter legs)

### Phantom Flight
- `left_wing`/`right_wing`: Z rotation ±20° (flapping)
- `left_wing_tip`/`right_wing_tip`: Z rotation ±10° (delayed, creates wave)
- `tail_base`: X rotation ±5° (gentle sway)
- `tail_tip`: X rotation ±10° (amplified tail motion)
- `body`: slight Y oscillation (hover bob)

---

## Mirror Flag Behavior

When `"mirror": true` is set on a cube:
- The U texture coordinates are flipped horizontally
- This lets left/right pairs share the same UV region
- Commonly used for: skeleton limbs, phantom wings

Without mirror, left and right limbs need separate UV regions (as in zombie/Steve format where left limbs have their own UV space at rows 32–63).
