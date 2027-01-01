# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""The girls' school uniform, fitted to the girl body."""
import math

import numpy as np
from mathutils import Vector

from character_mesh import OUTFIT_AREAS, OUTFIT_SIZE, Part, angle_point, curve, interpolate, rgb, smoothstep, soft_noise

# Shape of the upper body: height, half width, front, back.
TORSO = ((.90, .143, -.113, .105), (.95, .120, -.113, .084), (1.00, .101, -.113, .062), (1.04, .099, -.115, .058),
         (1.08, .105, -.120, .060), (1.12, .114, -.122, .065), (1.155, .120, -.118, .068), (1.19, .120, -.103, .071),
         (1.22, .112, -.080, .072), (1.245, .094, -.057, .070), (1.265, .068, -.036, .065), (1.28, .046, -.020, .058))
SKIRT = ((.53, .208, -.196, .204), (.62, .190, -.176, .184), (.70, .172, -.152, .160), (.78, .155, -.126, .132),
         (.85, .152, -.112, .114), (.90, .137, -.107, .099), (.935, .120, -.105, .084))
HEM, WAIST, PLEATS = .53, .935, 22
VEST_LOW, VEST_SPAN = .875, .42
COLORS = {"navy": "#26304F", "wine": "#74263A", "white": "#FBFAF6", "sock": "#2B2A33", "shoe": "#4A3228",
          "sole": "#2E211C", "gold": "#D8B36A", "lining": "#1B2238", "ribbon": "#1E1B22", "bow": "#A52A43",
          "frame": "#3A2B30", "lace": "#2A1C17"}


def ring(table, z: float, grow: float, count: int, power: float = 2.35) -> list:
    half, front, back = interpolate(table, z)
    middle, depth = (front + back) / 2, (back - front) / 2
    points = []
    for k in range(count):
        a = 2 * math.pi * k / count
        s, c = math.sin(a), -math.cos(a)
        points.append((math.copysign(abs(s) ** (2 / power), s) * (half + grow),
                       middle + math.copysign(abs(c) ** (2 / power), c) * (depth + grow), z))
    return points


def bow(part: Part, middle, right, up, size: float, area: str, weight, tails=0.0) -> None:
    """Two loops and a knot. right and up are the directions of the bow on the surface."""
    middle, right, up = Vector(middle), Vector(right).normalized(), Vector(up).normalized()
    out = right.cross(up).normalized()
    for side in (-1, 1):
        rings = []
        loops = 5 if part.simple else 8
        for i in range(loops + 1):
            t = i / loops
            high = size * (.10 + .30 * math.sin(math.pi * min(t * .62 + .03, 1)) ** 1.2) * (1 if t < .97 else .55)
            deep = size * (.05 + .13 * math.sin(math.pi * min(t, .93)))
            center = middle + right * side * size * .62 * t + up * size * .07 * t + out * size * .10 * math.sin(math.pi * t)
            if i in (0, loops):
                high, deep = high * .12, deep * .12
            rings.append([center + up * high * math.sin(2 * math.pi * k / 10) * side + out * deep * math.cos(2 * math.pi * k / 10)
                          for k in range(10)])
        part.solid(rings, area, weight)
        if tails:
            path = curve([middle, middle + right * side * size * .20 - up * tails * .5 + out * size * .03,
                          middle + right * side * size * .34 - up * tails], 6)
            rows = [[p + right * w * size * (.07 + .07 * i / 5) + up * (abs(w) * size * .06 if i == 5 else 0)
                     + out * d for w, d in ((-1, .0005), (0, .0025), (1, .0005))] for i, p in enumerate(path)]
            part.grid(rows, area, weight, closed=False)
    rings = []
    for i in range(6):
        t = i / 5
        r = size * .14 * (math.sin(math.pi * (.08 + .84 * t)) ** .5 if 0 < i < 5 else .1)
        rings.append([middle + up * size * .17 * (1 - 2 * t) * -1 + right * r * .85 * math.cos(2 * math.pi * k / 8)
                      + out * (size * .08 + r * math.sin(2 * math.pi * k / 8)) for k in range(8)])
    part.solid(rings, area, weight)


def dome(part, middle, out, radius, height, area, weight) -> None:
    out = Vector(out).normalized()
    side = out.orthogonal().normalized()
    up = out.cross(side)
    rings = [[Vector(middle) + out * h * height + (side * math.cos(k * math.pi / 5) + up * math.sin(k * math.pi / 5)) * radius * r
              for k in range(10)] for h, r in ((0, 1), (.7, .92), (1, .6), (.9, .02))]
    part.solid(rings, area, weight)


def uniform_girl(part: Part, source) -> None:
    """source copies joint weights from the skin."""
    count = 24 if part.simple else 48
    heights = [.902, .95, 1.0, 1.06, 1.12, 1.17, 1.2, 1.23, 1.255, 1.276] if part.simple else [
        .902, .93, .96, 1.0, 1.04, 1.08, 1.12, 1.155, 1.18, 1.2, 1.22, 1.24, 1.255, 1.268, 1.276]

    def vest_uv(row, column, point) -> tuple:
        front = not count // 4 <= part.face_column < count * 3 // 4
        return ("vest_front" if front else "vest_back", .5 + point.x / VEST_SPAN, (point.z - VEST_LOW) / VEST_SPAN)

    part.grid([ring(TORSO, z, 0, count) for z in heights[4:]], "shirt", source,
              uv=lambda i, k, p: ("shirt", .5, .35))
    part.grid([ring(TORSO, z, .0065 + .004 * float(smoothstep(1.12, 1.18, z)), count) for z in heights], "vest_front", source, uv=vest_uv,
              keep=None)

    for side in (1, -1):
        rows, steps, around = [], 13 if part.simple else 22, 10 if part.simple else 16
        for i in range(steps):
            t = i / (steps - 1)
            x = .070 + t * .462
            r = float(np.interp(x, (.07, .095, .125, .24, .31, .42, .490, .498, .532), (.030, .0365, .0475, .0405, .0385, .0400, .0410, .0310, .0300)))
            fold = .0022 * math.sin(x * 90) * (1 if x < .48 else 0)
            lift = float(np.interp(x, (.07, .12, .2, .6), (-.012, -.004, 0, 0)))
            rows.append([(side * x, .024 + (r + fold * math.sin(a * 2 + x * 30)) * math.sin(a), 1.2265 + lift + (r * 1.02 + fold) * math.cos(a))
                         for a in (side * 2 * math.pi * k / around for k in range(around))])
        part.grid(rows, "shirt", source, uv=lambda i, k, p: ("shirt", k / around, 1 - (abs(p.x) - .07) / .47))

    # Collar: a stand around the neck, folded outwards, with two points in front.
    rows = [[], [], [], []]
    for k in range(29):
        a = math.radians(4 + 352 * k / 28)
        s, c, near = math.sin(a), -math.cos(a), max(0, math.cos(a)) ** 3
        for row, (rx, ry, z) in zip(rows, ((.040, .046, 1.268), (.041, .047, 1.299), (.045, .051, 1.300), (.058, .060, 1.270))):
            drop = near * (.040 if z == 1.270 else .026 if z > 1.29 else .012)
            wide = 1 + (near * .30 if z == 1.270 else 0)
            row.append((s * rx * wide, .019 + c * (ry + (near * .022 if z == 1.270 else 0)), z - drop))
    part.grid([r[::-1] for r in rows][::-1], "shirt", source, closed=False, uv=lambda i, k, p: ("white", .5, .25 + .2 * i))

    bow(part, (0, -.061, 1.246), (1, 0, 0), (0, .62, 1), .066, "navy", source, tails=.078)
    for x in (-.021, .021):
        for z in (1.035, .985):
            y = min(p[1] for p in ring(TORSO, z, .0065, count) if abs(p[0] - x) < .02)
            dome(part, (x, y + .0015, z), (0, -1, 0), .0068, .004, "gold", source)

    # Pleated skirt.
    # While sitting, the lower part lies close to the thighs instead of standing out like a cone.
    rows, columns, base, sitting = [], PLEATS * 4, len(part.points), []
    levels = 5 if part.simple else 8
    for i in range(levels + 1):
        z = WAIST + (HEM - WAIST) * i / levels
        depth = .0015 + .012 * (i / levels) ** 1.1
        row, close = [], 1 - float(smoothstep(.77, .90, z))
        behind = (.104 if part.simple else .092) + .042 * float(smoothstep(.66, .80, z))
        flat = ring(((z, .158, -.082, behind), (z + 1, .158, -.082, behind)), z, 0, columns, 3)
        for k, point in enumerate(ring(SKIRT, z, 0, columns, 2.1)):
            p, phase = Vector(point), k % 4
            fold = Vector((p.x, p.y, 0)).normalized() * depth * (.5, 1, .75, -.9)[phase]
            row.append(p + fold)
            sitting.append((p + fold).lerp(Vector(flat[k]) + fold * .35, close))
        rows.append(row)
    sitting = [p for i in reversed(range(len(rows))) for p in sitting[i * columns:(i + 1) * columns]]
    part.sitting = {base + i: p for i, p in enumerate(sitting)}
    part.grid(rows[::-1], "skirt", skirt_weight, uv=lambda i, k, p: ("skirt", (.3, 0, .5, 1)[k % 4], (p.z - HEM) / (WAIST - HEM)))

    for side in (1, -1):
        shoe(part, side, source)


def skirt_weight(point, *_) -> dict:
    """The waist follows the hips. Lower parts follow six chains of two joints around the body."""
    chains = ("L_SkirtFront", "L_SkirtSide", "L_SkirtBack", "R_SkirtBack", "R_SkirtSide", "R_SkirtFront")
    place = (angle_point(point.x, point.y) - 30) / 60 % 6
    first, blend = int(place), place % 1
    blend = blend * blend * (3 - 2 * blend)
    leg = float(1 - smoothstep(.80, .905, point.z))
    low = float(1 - smoothstep(.62, .74, point.z))
    result = {"J_Bip_C_Hips": 1 - leg}
    for chain, share in ((chains[first % 6], 1 - blend), (chains[(first + 1) % 6], blend)):
        result[f"J_Sec_{chain}_01"] = leg * share * (1 - low)
        result[f"J_Sec_{chain}_02"] = leg * share * low
    return {j: w for j, w in result.items() if w > .001} or {"J_Bip_C_Hips": 1}


def shoe(part, side, source) -> None:
    # Distance from the heel: depth, half width, top.
    table = ((.0835, .0005, .006), (.083, .010, .030), (.079, .024, .066), (.062, .032, .082), (.030, .0345, .086), (-.005, .0355, .083), (-.03, .0365, .070),
             (-.06, .0385, .055), (-.09, .0385, .043), (-.115, .033, .036), (-.130, .022, .028), (-.136, .008, .018), (-.1365, .0005, .006))
    rows = []
    for y, half, top in table:
        rows.append([(side * (.0745 + half * math.copysign(abs(math.sin(a)) ** .8, math.sin(a)) * side), y,
                      .003 if math.cos(a) < -.35 else .003 + (top - .003) * ((math.cos(a) + .35) / 1.35) ** .55)
                     for a in (2 * math.pi * k / 16 for k in range(16))])
    if side > 0:
        rows = [row[::-1] for row in rows]
    weight = source
    part.grid(rows, "shoe", weight, uv=lambda i, k, p: ("sole" if p.z < .012 else "shoe", .5, min(1, p.z / .085)))
    for i in range(3):
        y, top = -.018 - .016 * i, .0715 - .0066 * i
        bar = [[(side * .0745 + x, y + .0035 * math.cos(a), top - 30 * x * x + .003 * math.sin(a))
                for a in (2 * math.pi * k / 5 for k in range(5))] for x in (-.017, -.009, 0, .009, .017)]
        part.grid(bar, "lace", weight)


def outfit_texture(bow_color: str) -> np.ndarray:
    size = OUTFIT_SIZE
    sheet = np.ones((size, size, 4))
    colors = {**COLORS, "bow": bow_color}

    def cut(name):
        left, bottom, width, height = OUTFIT_AREAS[name]
        return sheet[bottom:bottom + height, left:left + width]

    for name, code in colors.items():
        area = cut(name)
        area[..., :3] = rgb(code) * (1 + .05 * np.linspace(-1, 1, area.shape[0])[:, None, None])
    wine, navy, gold = rgb(COLORS["wine"]), rgb(COLORS["navy"]), rgb(COLORS["gold"])
    line = np.linspace(0, 1, 1024)
    x, z = (line[None] - .5) * VEST_SPAN, VEST_LOW + line[:, None] * VEST_SPAN
    x, z = np.broadcast_arrays(x, z)
    arm = .0985 + .05 * np.clip((1.207 - z) / .045, 0, 9) ** 1.5 - np.abs(x)  # Distance to the armhole
    for name in ("vest_front", "vest_back"):
        area = cut(name)
        if name == "vest_front":
            neck = (np.abs(x) - (z - 1.140) * .40) * .93
        else:
            neck = 1.266 - z
        edge = np.minimum(np.minimum(arm, neck), z - .9025)
        color = wine * (1 + .05 * soft_noise(x.shape, 96, 3) + .02 * soft_noise(x.shape, 12, 4))[..., None]
        color *= (1 - .16 * smoothstep(.06, .13, np.abs(x)))[..., None]
        color *= (1 - .10 * np.exp(-((z - 1.045) / .03) ** 2))[..., None]
        if name == "vest_front":
            color *= (1 - .28 * np.exp(-(x / .0009) ** 2) * (z < 1.140))[..., None]
            # Crest on the left chest: a shield with a five-petal flower.
            cx, cz = x - .060, z - 1.168
            shield = np.maximum(np.abs(cx) / .0125, np.where(cz > 0, cz / .0125, np.hypot(cx / .0125, cz / .0175)))
            color = np.where((shield < 1.18)[..., None], gold, color)
            color = np.where((shield < 1)[..., None], navy, color)
            flower = np.hypot(cx, cz + .001) < .0042 + .0032 * np.abs(np.cos(2.5 * np.arctan2(cx, cz + .001)))
            color = np.where(flower[..., None], gold, color)
        color = np.where((edge < .0075)[..., None], navy, color)
        color = np.where((np.abs(edge - .0078) < .0006)[..., None], wine * .6, color)
        area[..., :3] = color
        area[..., 3] = edge > 0
    area = cut("skirt")
    u, v = np.meshgrid(np.linspace(0, 1, 512), np.linspace(0, 1, 512))
    u = np.clip((u * 512 - 224) / 64, 0, 1)
    fold = 1.12 - .34 * smoothstep(.55, 1, u) - .16 * (1 - smoothstep(0, .10, u))
    color = navy * (fold * (1 - .12 * v) * (1 + .03 * soft_noise(u.shape, 32, 7)))[..., None]
    color = np.where((np.abs(v - .085) < .011)[..., None], rgb("#9A3A52") * fold[..., None], color)
    area[..., :3] = color
    area = cut("shirt")
    u, v = np.meshgrid(np.linspace(0, 1, 512), np.linspace(0, 1, 512))
    shade = 1 - .05 * (soft_noise(u.shape, 40, 9) * .5 + .5)
    shade -= .16 * np.exp(-((v - .085) / .008) ** 2)
    area[..., :3] = rgb(COLORS["white"]) * shade[..., None] * np.array([.985, .99, 1.0])
    return sheet
