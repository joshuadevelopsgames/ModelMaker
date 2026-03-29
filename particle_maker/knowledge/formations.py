"""
3D particle formation mathematics.

Every formation is a function that takes parameters (count, size, time, etc.)
and returns a list of (x, y, z, vx, vy, vz) tuples — positions and velocities
ready to feed into Minecraft's particle spawning system.

Coordinates use Minecraft's system: X=east, Y=up, Z=south.
All positions are relative to a center point (0, 0, 0).
"""

import math
import random
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Callable

# Type alias: (x, y, z, velocity_x, velocity_y, velocity_z)
ParticlePoint = Tuple[float, float, float, float, float, float]

# Golden angle for fibonacci sphere
GOLDEN_ANGLE = math.pi * (3.0 - math.sqrt(5.0))


# ═══════════════════════════════════════════════════════════════
# EASING FUNCTIONS
# ═══════════════════════════════════════════════════════════════

def ease_linear(t: float) -> float:
    return t

def ease_in_quad(t: float) -> float:
    return t * t

def ease_out_quad(t: float) -> float:
    return t * (2.0 - t)

def ease_in_out_quad(t: float) -> float:
    return 2 * t * t if t < 0.5 else -1 + (4 - 2 * t) * t

def ease_out_bounce(t: float) -> float:
    if t < 1 / 2.75:
        return 7.5625 * t * t
    elif t < 2 / 2.75:
        t -= 1.5 / 2.75
        return 7.5625 * t * t + 0.75
    elif t < 2.5 / 2.75:
        t -= 2.25 / 2.75
        return 7.5625 * t * t + 0.9375
    else:
        t -= 2.625 / 2.75
        return 7.5625 * t * t + 0.984375

def ease_out_elastic(t: float) -> float:
    if t == 0 or t == 1:
        return t
    return math.pow(2, -10 * t) * math.sin((t - 0.075) * (2 * math.pi) / 0.3) + 1

EASING_FUNCTIONS = {
    "linear": ease_linear,
    "ease_in": ease_in_quad,
    "ease_out": ease_out_quad,
    "ease_in_out": ease_in_out_quad,
    "bounce": ease_out_bounce,
    "elastic": ease_out_elastic,
}


# ═══════════════════════════════════════════════════════════════
# FORMATION SPEC (metadata for each formation)
# ═══════════════════════════════════════════════════════════════

@dataclass
class FormationSpec:
    """Describes a formation's properties and parameter ranges."""
    name: str
    description: str
    category: str            # basic, advanced, spell
    min_particles: int = 4
    typical_particles: int = 20
    max_particles: int = 100
    animated: bool = False   # changes over time?
    has_velocity: bool = True  # particles move after spawn?
    parameters: dict = field(default_factory=dict)  # {name: description}


# ═══════════════════════════════════════════════════════════════
# BASIC FORMATIONS
# ═══════════════════════════════════════════════════════════════

def sphere_surface(count: int = 30, radius: float = 1.5,
                   speed: float = 0.0) -> List[ParticlePoint]:
    """Fibonacci sphere — uniformly distributed points on sphere surface.

    Uses golden angle algorithm for optimal uniformity regardless of count.
    """
    points = []
    for i in range(count):
        # Fibonacci sphere sampling
        y = 1.0 - (2.0 * i / (count - 1)) if count > 1 else 0.0
        r_ring = math.sqrt(1.0 - y * y)
        theta = GOLDEN_ANGLE * i

        x = r_ring * math.cos(theta) * radius
        z = r_ring * math.sin(theta) * radius
        y_pos = y * radius

        # Velocity: outward from center
        if speed > 0 and radius > 0:
            nx, ny, nz = x / radius, y_pos / radius, z / radius
            vx, vy, vz = nx * speed, ny * speed, nz * speed
        else:
            vx = vy = vz = 0.0

        points.append((x, y_pos, z, vx, vy, vz))
    return points

SPHERE_SURFACE_SPEC = FormationSpec(
    name="sphere_surface", description="Uniform points on a sphere surface (Fibonacci)",
    category="basic", typical_particles=30, max_particles=200,
    parameters={"radius": "Sphere radius in blocks", "speed": "Outward velocity"},
)


def sphere_volume(count: int = 30, radius: float = 1.5,
                  speed: float = 0.0) -> List[ParticlePoint]:
    """Random points filling a sphere volume."""
    points = []
    for _ in range(count):
        # Uniform volume sampling via cube rejection
        while True:
            x = random.uniform(-radius, radius)
            y = random.uniform(-radius, radius)
            z = random.uniform(-radius, radius)
            if x * x + y * y + z * z <= radius * radius:
                break
        dist = math.sqrt(x * x + y * y + z * z)
        if speed > 0 and dist > 0:
            vx, vy, vz = x / dist * speed, y / dist * speed, z / dist * speed
        else:
            vx = vy = vz = 0.0
        points.append((x, y, z, vx, vy, vz))
    return points


def ring(count: int = 20, radius: float = 1.5, y_offset: float = 0.0,
         tilt_x: float = 0.0, tilt_z: float = 0.0,
         speed: float = 0.0, phase: float = 0.0) -> List[ParticlePoint]:
    """Circle/ring of particles in the XZ plane.

    Args:
        tilt_x, tilt_z: rotation in radians around X and Z axes.
        phase: angular offset for animation (radians).
    """
    points = []
    for i in range(count):
        angle = (2.0 * math.pi * i / count) + phase
        x = math.cos(angle) * radius
        z = math.sin(angle) * radius
        y = y_offset

        # Apply tilts (rotation around X then Z)
        if tilt_x != 0:
            y2 = y * math.cos(tilt_x) - z * math.sin(tilt_x)
            z = y * math.sin(tilt_x) + z * math.cos(tilt_x)
            y = y2
        if tilt_z != 0:
            x2 = x * math.cos(tilt_z) - y * math.sin(tilt_z)
            y = x * math.sin(tilt_z) + y * math.cos(tilt_z)
            x = x2

        # Tangential velocity (orbiting)
        if speed > 0:
            tx = -math.sin(angle) * speed
            tz = math.cos(angle) * speed
            vx, vy, vz = tx, 0.0, tz
        else:
            vx = vy = vz = 0.0
        points.append((x, y, z, vx, vy, vz))
    return points

RING_SPEC = FormationSpec(
    name="ring", description="Flat or tilted circle of particles",
    category="basic", typical_particles=20,
    parameters={"radius": "Ring radius", "tilt_x": "Tilt radians", "phase": "Rotation offset"},
)


def helix(count: int = 40, radius: float = 1.0, height: float = 3.0,
          turns: float = 2.0, phase: float = 0.0,
          speed: float = 0.02) -> List[ParticlePoint]:
    """Single helix (spiral) winding upward."""
    points = []
    for i in range(count):
        t = i / max(count - 1, 1)
        angle = 2.0 * math.pi * turns * t + phase
        x = math.cos(angle) * radius
        z = math.sin(angle) * radius
        y = t * height

        # Upward + tangential velocity
        vx = -math.sin(angle) * speed
        vy = speed * 0.5
        vz = math.cos(angle) * speed
        points.append((x, y, z, vx, vy, vz))
    return points


def double_helix(count_per_strand: int = 30, radius: float = 1.0,
                 height: float = 3.0, turns: float = 2.0,
                 phase: float = 0.0, speed: float = 0.02) -> List[ParticlePoint]:
    """DNA-style double helix — two interleaved spirals."""
    strand1 = helix(count_per_strand, radius, height, turns, phase, speed)
    strand2 = helix(count_per_strand, radius, height, turns, phase + math.pi, speed)
    return strand1 + strand2


def cone(count: int = 30, radius: float = 1.5, height: float = 2.0,
         surface_only: bool = True, speed: float = 0.0) -> List[ParticlePoint]:
    """Cone pointing upward. Apex at (0, height, 0), base ring at y=0."""
    points = []
    for i in range(count):
        if surface_only:
            t = i / max(count - 1, 1)  # 0=base, 1=apex
        else:
            t = random.random()

        r = radius * (1.0 - t)
        angle = GOLDEN_ANGLE * i
        x = math.cos(angle) * r
        z = math.sin(angle) * r
        y = t * height

        # Outward + upward velocity
        if speed > 0:
            dist = math.sqrt(x * x + z * z) if (x * x + z * z) > 0 else 1
            vx = (x / dist) * speed * 0.5
            vy = speed
            vz = (z / dist) * speed * 0.5
        else:
            vx = vy = vz = 0.0
        points.append((x, y, z, vx, vy, vz))
    return points


def cylinder(count: int = 30, radius: float = 1.0, height: float = 3.0,
             surface_only: bool = True, speed: float = 0.0) -> List[ParticlePoint]:
    """Vertical cylinder / pillar."""
    points = []
    for i in range(count):
        angle = GOLDEN_ANGLE * i
        y = random.uniform(0, height)
        if surface_only:
            r = radius
        else:
            r = radius * math.sqrt(random.random())
        x = math.cos(angle) * r
        z = math.sin(angle) * r

        vx = vy = vz = 0.0
        if speed > 0:
            vx = math.cos(angle) * speed
            vz = math.sin(angle) * speed
        points.append((x, y, z, vx, vy, vz))
    return points


def line(count: int = 10, start: Tuple[float, float, float] = (0, 0, 0),
         end: Tuple[float, float, float] = (0, 3, 0),
         spread: float = 0.0, speed: float = 0.0) -> List[ParticlePoint]:
    """Straight line of particles between two points."""
    points = []
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    dz = end[2] - start[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    nx, ny, nz = dx / length, dy / length, dz / length

    for i in range(count):
        t = i / max(count - 1, 1)
        x = start[0] + dx * t + random.uniform(-spread, spread)
        y = start[1] + dy * t + random.uniform(-spread, spread)
        z = start[2] + dz * t + random.uniform(-spread, spread)

        vx = nx * speed
        vy = ny * speed
        vz = nz * speed
        points.append((x, y, z, vx, vy, vz))
    return points


def cube(count: int = 50, size: float = 2.0,
         surface_only: bool = True, speed: float = 0.0) -> List[ParticlePoint]:
    """Cube or box formation."""
    half = size / 2.0
    points = []
    for _ in range(count):
        if surface_only:
            face = random.randint(0, 5)
            u = random.uniform(-half, half)
            v = random.uniform(-half, half)
            if face == 0:   x, y, z = half, u, v     # +X
            elif face == 1: x, y, z = -half, u, v    # -X
            elif face == 2: x, y, z = u, half, v     # +Y
            elif face == 3: x, y, z = u, -half, v    # -Y
            elif face == 4: x, y, z = u, v, half     # +Z
            else:           x, y, z = u, v, -half    # -Z
        else:
            x = random.uniform(-half, half)
            y = random.uniform(-half, half)
            z = random.uniform(-half, half)
        vx = vy = vz = 0.0
        if speed > 0:
            dist = math.sqrt(x * x + y * y + z * z) or 1
            vx, vy, vz = x / dist * speed, y / dist * speed, z / dist * speed
        points.append((x, y, z, vx, vy, vz))
    return points


# ═══════════════════════════════════════════════════════════════
# ADVANCED FORMATIONS
# ═══════════════════════════════════════════════════════════════

def vortex(count: int = 50, radius: float = 1.5, height: float = 4.0,
           turns: float = 3.0, taper: float = 0.3,
           speed: float = 0.05) -> List[ParticlePoint]:
    """Tornado/vortex — spiral with increasing radius toward top.

    Args:
        taper: bottom radius multiplier (0.0=pointed, 1.0=cylinder).
    """
    points = []
    for i in range(count):
        t = i / max(count - 1, 1)
        y = t * height
        r = radius * (taper + (1.0 - taper) * t)  # widens upward
        angle = 2.0 * math.pi * turns * t

        x = math.cos(angle) * r
        z = math.sin(angle) * r

        # Tangential + upward velocity
        vx = -math.sin(angle) * speed
        vy = speed * 2
        vz = math.cos(angle) * speed
        points.append((x, y, z, vx, vy, vz))
    return points


def shockwave(count: int = 30, radius: float = 2.0, y_offset: float = 0.0,
              thickness: float = 0.2, speed: float = 0.1) -> List[ParticlePoint]:
    """Expanding ring / pulse wave in XZ plane.

    Spawn at `radius` and give outward velocity for expansion effect.
    Call repeatedly with increasing radius for animated expansion.
    """
    points = []
    for i in range(count):
        angle = 2.0 * math.pi * i / count
        r = radius + random.uniform(-thickness, thickness)
        x = math.cos(angle) * r
        z = math.sin(angle) * r
        y = y_offset + random.uniform(-thickness / 2, thickness / 2)

        vx = math.cos(angle) * speed
        vy = 0.0
        vz = math.sin(angle) * speed
        points.append((x, y, z, vx, vy, vz))
    return points


def orbit(count: int = 8, radius: float = 1.5, y_offset: float = 1.0,
          phase: float = 0.0, orbit_speed: float = 0.1,
          tilt: float = 0.0) -> List[ParticlePoint]:
    """Particles orbiting a center point.

    Animate by incrementing `phase` each tick. Velocity is tangential.
    """
    points = []
    for i in range(count):
        angle = (2.0 * math.pi * i / count) + phase
        x = math.cos(angle) * radius
        z = math.sin(angle) * radius
        y = y_offset

        if tilt != 0:
            y2 = y * math.cos(tilt) - z * math.sin(tilt)
            z = y * math.sin(tilt) + z * math.cos(tilt)
            y = y2

        vx = -math.sin(angle) * orbit_speed
        vy = 0.0
        vz = math.cos(angle) * orbit_speed
        points.append((x, y, z, vx, vy, vz))
    return points


def fountain(count: int = 20, spread: float = 0.3, height: float = 2.0,
             gravity: float = 0.05) -> List[ParticlePoint]:
    """Upward spray with randomized spread. Gravity applied client-side."""
    points = []
    for _ in range(count):
        x = random.gauss(0, spread * 0.3)
        z = random.gauss(0, spread * 0.3)
        y = 0.0

        vx = random.gauss(0, spread * 0.1)
        vy = random.uniform(height * 0.3, height * 0.6)
        vz = random.gauss(0, spread * 0.1)
        points.append((x, y, z, vx, vy, vz))
    return points


def dome(count: int = 40, radius: float = 2.0,
         speed: float = 0.0) -> List[ParticlePoint]:
    """Hemisphere dome / shield — top half of a fibonacci sphere."""
    points = []
    full = sphere_surface(count * 2, radius, speed)
    for p in full:
        if p[1] >= 0:  # only top half
            points.append(p)
    return points[:count]


def lightning(start: Tuple[float, float, float] = (0, 3, 0),
             end: Tuple[float, float, float] = (0, 0, 0),
             segments: int = 8, jitter: float = 0.5,
             particles_per_segment: int = 3) -> List[ParticlePoint]:
    """Jagged lightning bolt using midpoint displacement.

    Fractal subdivision creates realistic branching.
    """
    # Build midpoint-displaced path
    path = [start, end]
    for _ in range(int(math.log2(max(segments, 2)))):
        new_path = [path[0]]
        for i in range(len(path) - 1):
            mid = (
                (path[i][0] + path[i + 1][0]) / 2 + random.uniform(-jitter, jitter),
                (path[i][1] + path[i + 1][1]) / 2 + random.uniform(-jitter, jitter),
                (path[i][2] + path[i + 1][2]) / 2 + random.uniform(-jitter, jitter),
            )
            new_path.append(mid)
            new_path.append(path[i + 1])
        path = new_path
        jitter *= 0.5  # reduce jitter each subdivision

    # Fill segments with particles
    points = []
    for i in range(len(path) - 1):
        seg_points = line(particles_per_segment, path[i], path[i + 1], spread=0.05)
        points.extend(seg_points)
    return points


def wings(count_per_wing: int = 25, span: float = 2.5, height: float = 2.0,
          curve: float = 0.3, flap_angle: float = 0.2) -> List[ParticlePoint]:
    """Butterfly/angel wing shapes behind entity.

    Two mirrored wings in the XY plane, offset behind (negative Z).
    """
    points = []
    for side in [1, -1]:  # left and right wing
        for i in range(count_per_wing):
            t = i / max(count_per_wing - 1, 1)
            # Wing profile: wider at middle, narrow at tip
            wing_width = math.sin(t * math.pi) * span * 0.5
            x = side * (0.3 + wing_width)
            y = height * (1.0 - t) + curve * math.sin(t * math.pi * 2)
            z = -0.3 + math.sin(flap_angle) * wing_width * 0.3

            vx = vy = vz = 0.0
            points.append((x, y, z, vx, vy, vz))
    return points


def rune_circle(count: int = 40, radius: float = 2.0,
                inner_radius: float = 1.5,
                y_offset: float = 0.01,
                points_count: int = 5,
                rotation: float = 0.0) -> List[ParticlePoint]:
    """Flat arcane rune / magic circle on the ground.

    Draws outer ring + inner ring + star (pentagram/hexagram based on points_count).
    """
    pts = []
    # Outer ring
    ring_count = count // 3
    for i in range(ring_count):
        angle = 2.0 * math.pi * i / ring_count + rotation
        x = math.cos(angle) * radius
        z = math.sin(angle) * radius
        pts.append((x, y_offset, z, 0.0, 0.0, 0.0))

    # Inner ring
    for i in range(ring_count):
        angle = 2.0 * math.pi * i / ring_count + rotation
        x = math.cos(angle) * inner_radius
        z = math.sin(angle) * inner_radius
        pts.append((x, y_offset, z, 0.0, 0.0, 0.0))

    # Star connections
    star_particles = count - ring_count * 2
    per_line = max(star_particles // points_count, 2)
    for i in range(points_count):
        angle_from = 2.0 * math.pi * i / points_count + rotation
        # Connect to vertex 2 positions ahead (pentagram skip-1)
        skip = 2 if points_count == 5 else (points_count // 2)
        angle_to = 2.0 * math.pi * ((i + skip) % points_count) / points_count + rotation
        start_pt = (math.cos(angle_from) * radius, y_offset, math.sin(angle_from) * radius)
        end_pt = (math.cos(angle_to) * radius, y_offset, math.sin(angle_to) * radius)
        seg = line(per_line, start_pt, end_pt)
        pts.extend(seg)
    return pts


def meteor_trail(count: int = 30, direction: Tuple[float, float, float] = (1, -1, 0),
                 trail_length: float = 3.0,
                 spread: float = 0.15, speed: float = 0.3) -> List[ParticlePoint]:
    """Comet/meteor trail — particles along a direction vector, denser at head."""
    # Normalize direction
    dx, dy, dz = direction
    mag = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    dx, dy, dz = dx / mag, dy / mag, dz / mag

    points = []
    for i in range(count):
        # Exponential distribution: more particles near the head (t=0)
        t = (i / count) ** 0.5 * trail_length
        x = -dx * t + random.gauss(0, spread * (t / trail_length + 0.1))
        y = -dy * t + random.gauss(0, spread * (t / trail_length + 0.1))
        z = -dz * t + random.gauss(0, spread * (t / trail_length + 0.1))

        vx = dx * speed
        vy = dy * speed
        vz = dz * speed
        points.append((x, y, z, vx, vy, vz))
    return points


def explosion_burst(count: int = 40, radius: float = 0.5,
                    speed: float = 0.3, gravity: float = 0.0) -> List[ParticlePoint]:
    """Radial outward burst — all particles spawn near center, fly outward."""
    points = []
    surface = sphere_surface(count, radius * 0.2, speed=0.0)
    for p in surface:
        x, y, z = p[0], p[1], p[2]
        dist = math.sqrt(x * x + y * y + z * z) or 1.0
        vx = (x / dist) * speed + random.uniform(-0.02, 0.02)
        vy = (y / dist) * speed + random.uniform(-0.02, 0.02)
        vz = (z / dist) * speed + random.uniform(-0.02, 0.02)
        points.append((x, y, z, vx, vy, vz))
    return points


def breath_cone(count: int = 30, length: float = 4.0, angle_deg: float = 30.0,
                direction: Tuple[float, float, float] = (0, 0, 1),
                turbulence: float = 0.1, speed: float = 0.2) -> List[ParticlePoint]:
    """Dragon breath / flame cone — directed cone with turbulence."""
    dx, dy, dz = direction
    mag = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    dx, dy, dz = dx / mag, dy / mag, dz / mag

    half_angle = math.radians(angle_deg / 2.0)
    points = []

    for _ in range(count):
        t = random.random()  # 0=source, 1=far end
        dist = t * length
        cone_radius = dist * math.tan(half_angle)

        # Random offset perpendicular to direction
        rand_angle = random.uniform(0, 2 * math.pi)
        # Simple perpendicular (assumes direction isn't purely vertical)
        px = -dz
        pz = dx
        py = 0
        pmag = math.sqrt(px * px + py * py + pz * pz) or 1.0
        px, py, pz = px / pmag, py / pmag, pz / pmag

        # Second perpendicular via cross product
        qx = dy * pz - dz * py
        qy = dz * px - dx * pz
        qz = dx * py - dy * px

        offset_r = random.uniform(0, cone_radius)
        ox = (px * math.cos(rand_angle) + qx * math.sin(rand_angle)) * offset_r
        oy = (py * math.cos(rand_angle) + qy * math.sin(rand_angle)) * offset_r
        oz = (pz * math.cos(rand_angle) + qz * math.sin(rand_angle)) * offset_r

        x = dx * dist + ox + random.gauss(0, turbulence)
        y = dy * dist + oy + random.gauss(0, turbulence)
        z = dz * dist + oz + random.gauss(0, turbulence)

        vx = dx * speed + random.gauss(0, turbulence * 0.3)
        vy = dy * speed + random.gauss(0, turbulence * 0.3)
        vz = dz * speed + random.gauss(0, turbulence * 0.3)
        points.append((x, y, z, vx, vy, vz))
    return points


def aura(count: int = 8, radius: float = 0.8, height: float = 2.0,
         drift_speed: float = 0.01) -> List[ParticlePoint]:
    """Gentle ambient particles floating around a point / entity."""
    points = []
    for _ in range(count):
        angle = random.uniform(0, 2 * math.pi)
        r = random.uniform(0, radius)
        x = math.cos(angle) * r
        z = math.sin(angle) * r
        y = random.uniform(0, height)

        vx = random.gauss(0, drift_speed)
        vy = random.uniform(0, drift_speed * 2)
        vz = random.gauss(0, drift_speed)
        points.append((x, y, z, vx, vy, vz))
    return points


def ground_crack(count: int = 30, length: float = 3.0, branches: int = 3,
                 jitter: float = 0.3, y_offset: float = 0.05) -> List[ParticlePoint]:
    """Ground fissure / crack spreading outward from center.

    Uses random walk with branching for organic crack patterns.
    """
    points = []
    particles_per_branch = count // max(branches, 1)

    for b in range(branches):
        angle = 2.0 * math.pi * b / branches + random.uniform(-0.3, 0.3)
        x, z = 0.0, 0.0
        step = length / particles_per_branch

        for _ in range(particles_per_branch):
            angle += random.gauss(0, jitter)
            x += math.cos(angle) * step
            z += math.sin(angle) * step
            y = y_offset
            points.append((x, y, z, 0.0, 0.0, 0.0))
    return points


def beam(count: int = 20, start: Tuple[float, float, float] = (0, 1, 0),
         end: Tuple[float, float, float] = (0, 1, 5),
         width: float = 0.1, pulse_phase: float = 0.0) -> List[ParticlePoint]:
    """Focused beam/ray between two points with optional pulse."""
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    dz = end[2] - start[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    nx, ny, nz = dx / length, dy / length, dz / length

    points = []
    for i in range(count):
        t = i / max(count - 1, 1)
        # Pulse: vary width sinusoidally along beam
        w = width * (1.0 + 0.3 * math.sin(t * math.pi * 4 + pulse_phase))
        x = start[0] + dx * t + random.gauss(0, w)
        y = start[1] + dy * t + random.gauss(0, w)
        z = start[2] + dz * t + random.gauss(0, w)

        points.append((x, y, z, 0.0, 0.0, 0.0))
    return points


# ═══════════════════════════════════════════════════════════════
# FORMATION REGISTRY
# ═══════════════════════════════════════════════════════════════

FORMATIONS = {
    "sphere_surface": sphere_surface,
    "sphere_volume": sphere_volume,
    "ring": ring,
    "helix": helix,
    "double_helix": double_helix,
    "cone": cone,
    "cylinder": cylinder,
    "line": line,
    "cube": cube,
    "vortex": vortex,
    "shockwave": shockwave,
    "orbit": orbit,
    "fountain": fountain,
    "dome": dome,
    "lightning": lightning,
    "wings": wings,
    "rune_circle": rune_circle,
    "meteor_trail": meteor_trail,
    "explosion_burst": explosion_burst,
    "breath_cone": breath_cone,
    "aura": aura,
    "ground_crack": ground_crack,
    "beam": beam,
}

FORMATION_SPECS = {
    "sphere_surface": FormationSpec("sphere_surface", "Uniform sphere surface (Fibonacci)", "basic", 8, 30, 200),
    "sphere_volume": FormationSpec("sphere_volume", "Random fill inside sphere", "basic", 8, 30, 200),
    "ring": FormationSpec("ring", "Flat or tilted circle", "basic", 6, 20, 80, animated=True),
    "helix": FormationSpec("helix", "Spiral winding upward", "basic", 10, 40, 100, animated=True),
    "double_helix": FormationSpec("double_helix", "DNA-style dual spiral", "basic", 20, 60, 150, animated=True),
    "cone": FormationSpec("cone", "Cone shape, apex up", "basic", 8, 30, 100),
    "cylinder": FormationSpec("cylinder", "Vertical pillar/tube", "basic", 8, 30, 100),
    "line": FormationSpec("line", "Straight line between points", "basic", 4, 10, 50),
    "cube": FormationSpec("cube", "Box shape, surface or filled", "basic", 12, 50, 200),
    "vortex": FormationSpec("vortex", "Tornado spiral widening upward", "advanced", 15, 50, 150, animated=True),
    "shockwave": FormationSpec("shockwave", "Expanding ring pulse", "advanced", 12, 30, 80, animated=True),
    "orbit": FormationSpec("orbit", "Particles circling a point", "advanced", 4, 8, 20, animated=True),
    "fountain": FormationSpec("fountain", "Upward spray with gravity", "advanced", 8, 20, 60),
    "dome": FormationSpec("dome", "Hemisphere shield", "advanced", 10, 40, 120),
    "lightning": FormationSpec("lightning", "Jagged bolt (midpoint displacement)", "advanced", 12, 30, 80),
    "wings": FormationSpec("wings", "Mirrored angel/butterfly wings", "advanced", 20, 50, 100),
    "rune_circle": FormationSpec("rune_circle", "Flat pentagram/hexagram magic circle", "spell", 20, 40, 120, animated=True),
    "meteor_trail": FormationSpec("meteor_trail", "Comet trail with dense head", "spell", 10, 30, 80),
    "explosion_burst": FormationSpec("explosion_burst", "Radial outward burst", "spell", 10, 40, 100),
    "breath_cone": FormationSpec("breath_cone", "Directed cone (dragon breath)", "spell", 10, 30, 80),
    "aura": FormationSpec("aura", "Gentle floating ambient", "spell", 4, 8, 20),
    "ground_crack": FormationSpec("ground_crack", "Branching fissure on ground", "spell", 10, 30, 80),
    "beam": FormationSpec("beam", "Focused ray between points", "spell", 8, 20, 60, animated=True),
}


def list_formations() -> list:
    """Return all formation names."""
    return list(FORMATIONS.keys())

def get_formation(name: str):
    """Get a formation function by name."""
    if name not in FORMATIONS:
        raise ValueError(f"Unknown formation '{name}'. Available: {list(FORMATIONS.keys())}")
    return FORMATIONS[name]

def get_formation_spec(name: str) -> FormationSpec:
    """Get the spec/metadata for a formation."""
    if name not in FORMATION_SPECS:
        raise ValueError(f"Unknown formation '{name}'.")
    return FORMATION_SPECS[name]
