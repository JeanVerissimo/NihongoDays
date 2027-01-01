# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the furniture, kitchen line, machines, signs and meals of the school cafeteria.
Paint the textures first with school_materials.py, home_materials.py and cafeteria_print.py.

blender --background --python-exit-code 1 --python tools/blender/build_cafeteria_kit.py [-- <id> ...]

- The serving counter stands around its center. Visitors are on the side of the tray rail, toward -Y. Units join side by side.
- Kitchen pieces and machines against a wall have their back at y = 0.
- Hanging signs have their pivot on the ceiling.
- Every meal is one mesh on its tray, and its front is toward the person who eats.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Matrix  # noqa: E402

import cafeteria_print as prints  # noqa: E402
import home_materials as shared  # noqa: E402
import nd_build as build  # noqa: E402
from build_home_furniture import mirrored, wood  # noqa: E402
from build_kitchen_furniture import bowl_profile  # noqa: E402
from build_kitchen_props import ball, bounds_collider, moved, rounded_block  # noqa: E402
from build_school_furniture import tube  # noqa: E402
from build_small_props import FRONT, UP, block, turned  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402

METAL, WOOD, PALE, DARK, WHITE = "M_Metal_Aluminum", "M_Wood_Light", "M_Wood_Pale", "M_Ink_Dark", "M_Ceramic_White"
TABLE_TOP, COUNTER_TOP = 0.70, 0.88
HALF = 0.90  # Half the width of a serving unit


def food(profile, region, target, origin=(0, 0, 0), direction=(0, 0, 1), sides=14, view=None, other="white"):
    obj = build.lathe("Food", profile, target, origin, direction, sides)
    build.soften(obj, 0)
    prints.project(obj, region, view, other)
    return obj


def slab(low, high, region, target, view=None, other="white", bevel=0.0):
    obj = block(low, high, target)
    build.soften(obj, bevel, 1)
    prints.project(obj, region, view, other)
    return obj


def sign_plate(low, high, region, target, view=FRONT, other="white"):
    obj = block(low, high, target)
    build.soften(obj, 0)
    prints.project(obj, region, view, other, food=False)
    return obj


def pairs(radius_x, radius_y):
    return [(x, y) for x in (-radius_x, radius_x) for y in (-radius_y, radius_y)]


# Furniture

def table(name, target):
    half_x, half_y, top = 0.90, 0.40, TABLE_TOP
    edge = 0.014
    rim = boards([span((-half_x, -half_y, top - 0.028), (half_x, -half_y + edge, top)), span((-half_x, half_y - edge, top - 0.028), (half_x, half_y, top)),
                  span((-half_x, -half_y + edge, top - 0.028), (-half_x + edge, half_y - edge, top)),
                  span((half_x - edge, -half_y + edge, top - 0.028), (half_x, half_y - edge, top))], target, WOOD, 0.004)
    plate = boards([span((-half_x + edge, -half_y + edge, top - 0.026), (half_x - edge, half_y - edge, top - 0.0005))], target, WHITE, 0)
    frame = [boards([span((-half_x + 0.10, -0.03, top - 0.066), (half_x - 0.10, 0.03, top - 0.027))], target, WHITE, 0.003)]
    for x in (-half_x + 0.12, half_x - 0.12):
        frame.append(tube([(x, 0, 0.04), (x, 0, top - 0.040)], target, 0.030, 0.01, 14, WHITE))
        frame.append(boards([span((x - 0.03, -half_y + 0.05, 0), (x + 0.03, half_y - 0.05, 0.045)),
                             span((x - 0.025, -half_y + 0.08, top - 0.060), (x + 0.025, half_y - 0.08, top - 0.027))], target, WHITE, 0.006, 2))
    finish([rim, plate, *frame], f"SM_{name}_LOD0")
    colliders(name, [span((-half_x, -half_y, top - 0.066), (half_x, half_y, top)),
                     *(span((x - 0.03, -half_y + 0.05, 0), (x + 0.03, half_y - 0.05, top - 0.066)) for x in (-half_x + 0.12, half_x - 0.12))], target)


def chair(name, target):
    """A bent shell on two steel loops. A cafeteria has more than 50 of them, so it has only one material."""
    line = [(-0.205, 0.416), (-0.175, 0.430), (-0.06, 0.424), (0.06, 0.420), (0.140, 0.428), (0.182, 0.462), (0.200, 0.540), (0.214, 0.650), (0.232, 0.775)]
    rows = []
    for k, (y, z) in enumerate(line):
        half = 0.205 - 0.020 * max(0, k - 5) / 3
        seat = k < 5
        rows.append([(half * s, y - (0 if seat else 0.022 * s * s), z + (0.012 * s * s if seat else 0)) for s in (-1, -0.55, 0, 0.55, 1)])
    shell = surface(build.sheet("Shell", rows, 0.009, target), "M_Paint_Sage", bevel=0)
    legs = [tube([(x, -0.185, 0.0), (x * 0.90, -0.150, 0.405), (x * 0.90, 0.120, 0.405), (x, 0.190, 0.0)], target, 0.0105, 0.045, 7, "M_Paint_Sage") for x in (-0.185, 0.185)]
    legs += [tube([(-0.170, y, 0.403), (0.170, y, 0.403)], target, 0.009, 0.01, 6, "M_Paint_Sage") for y in (-0.090, 0.080)]
    finish([shell, *legs], f"SM_{name}_LOD0")
    low = min(v.co.z for o in target.objects for v in o.data.vertices)
    for o in target.objects:
        o.data.transform(Matrix.Translation((0, 0, -low)))
    colliders(name, [span((-0.20, -0.20, 0), (0.20, 0.20, 0.43)), span((-0.19, 0.17, 0.43), (0.19, 0.235, 0.775))], target)


def counter(name, target):
    front, back, top = -0.36, 0.36, COUNTER_TOP
    body = [span((-HALF, front + 0.03, 0.08), (HALF, front + 0.05, top - 0.03)), span((-HALF, front + 0.07, 0), (HALF, front + 0.09, 0.08))]
    body += mirrored((HALF - 0.02, front + 0.05, 0), (HALF, back - 0.01, top - 0.03))
    body += [span((-HALF + 0.02, front + 0.05, z), (HALF - 0.02, back - 0.02, z + 0.02)) for z in (0.08, 0.46)]
    tiles = boards([span((-HALF, front + 0.018, 0.10), (HALF, front + 0.031, top - 0.05))], target, "M_Tile_Pale", 0)
    steel = boards([span((-HALF, front, top - 0.03), (HALF, back, top))], target, METAL, 0.004)
    rails = [tube([(-HALF, y, top - 0.055), (HALF, y, top - 0.055)], target, 0.011, 0.01, 8) for y in (front - 0.05, front - 0.14, front - 0.23)]
    arms = boards([span((x - 0.008, front - 0.25, top - 0.080), (x + 0.008, front + 0.020, top - 0.064)) for x in (-0.55, 0.55)], target, METAL, 0.002)
    posts = boards([span((x - 0.012, y - 0.012, top - 0.002), (x + 0.012, y + 0.012, 1.34)) for x in (-HALF + 0.05, HALF - 0.05) for y in (-0.06, 0.10)],
                   target, METAL, 0.002)
    shelf = wood([span((-HALF + 0.01, -0.16, 1.34), (HALF - 0.01, 0.16, 1.365))], target, 0.004, PALE)
    glass = surface(block((-HALF + 0.03, -0.155, 1.13), (HALF - 0.03, -0.147, 1.338), target), "M_Glass_Clear", bevel=0)
    finish([wood(body, target, 0.004, PALE), tiles, steel, *rails, arms, posts, shelf, glass], f"SM_{name}_LOD0")
    colliders(name, [span((-HALF, front - 0.25, 0), (HALF, back, top)), span((-HALF, -0.16, top), (HALF, 0.16, 1.365))], target)


def station_return(name, target):
    """A hatch for used trays, with two openings and a few dishes that wait to be washed."""
    front, back, top, high = -0.36, 0.36, COUNTER_TOP, 1.95
    body = mirrored((HALF - 0.04, front, 0), (HALF, back, high))
    body += [span((-HALF + 0.04, front, 1.52), (HALF - 0.04, front + 0.03, high)), span((-HALF + 0.04, front + 0.03, high - 0.03), (HALF - 0.04, back, high)),
             span((-0.02, front, top), (0.02, back, 1.52)), span((-HALF + 0.04, front + 0.032, 0), (HALF - 0.04, front + 0.05, top - 0.03))]
    tiles = boards([span((-HALF + 0.04, front + 0.018, 0.10), (HALF - 0.04, front + 0.0325, top - 0.05))], target, "M_Tile_Pale", 0)
    steel = boards([span((-HALF + 0.04, front - 0.06, top - 0.03), (HALF - 0.04, back, top))], target, METAL, 0.004)
    pieces = [wood(body, target, 0.004, PALE), tiles, steel]
    pieces += [slab((-0.66, -0.17, top + 0.018 * k), (-0.26, 0.13, top + 0.018 * k + 0.014), "tray", target, UP, "brown") for k in range(5)]
    for k in range(4):
        pieces.append(food(bowl_profile(0.060, 0.050, 0.026), "white", target, (0.28, -0.05, top + 0.016 * k), sides=12))
    for k in range(3):
        pieces.append(food(bowl_profile(0.058, 0.050, 0.026), "wine", target, (0.45, -0.08, top + 0.016 * k), sides=12))
    pieces += [food([(0.06, 0), (0.105, 0.016), (0.105, 0.019), (0.06, 0.008)], "white", target, (0.60, 0.12, top + 0.010 * k), sides=16) for k in range(5)]
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-HALF, front - 0.06, 0), (HALF, back, top)), span((-HALF, front, top), (HALF, back, high))], target)


# Kitchen line behind the counter

def range_(name, target):
    deep, top = 0.70, 0.85
    body = [span((-HALF + 0.005, -deep, 0.10), (HALF - 0.005, 0, top)), span((-HALF + 0.005, -0.03, top - 0.002), (HALF - 0.005, 0, 1.25))]
    body += [span((x - 0.02, y - 0.02, 0), (x + 0.02, y + 0.02, 0.102)) for x in (-HALF + 0.05, HALF - 0.05) for y in (-deep + 0.05, -0.05)]
    steel = [boards(body, target, METAL, 0.006, 2)]
    doors = boards([span((x0, -deep - 0.014, 0.16), (x0 + 0.56, -deep + 0.004, 0.70)) for x0 in (-0.875, -0.28, 0.315)], target, METAL, 0.006, 2)
    grips = [tube([(x0 + 0.08, -deep - 0.012, 0.64), (x0 + 0.08, -deep - 0.045, 0.64), (x0 + 0.48, -deep - 0.045, 0.64), (x0 + 0.48, -deep - 0.012, 0.64)],
                  target, 0.008, 0.02, 6, DARK) for x0 in (-0.875, -0.28, 0.315)]
    dials = [turned([(0.022, 0), (0.020, 0.018)], target, DARK, (x, -deep, 0.775), FRONT, 12) for x in (-0.66, -0.50, -0.08, 0.08, 0.50, 0.66)]
    grates = []
    for x in (-0.58, 0, 0.58):
        grates += [span((x - 0.20, -0.36 + s * 0.20 - 0.008, top), (x + 0.20, -0.36 + s * 0.20 + 0.008, top + 0.025)) for s in (-1, 0, 1)]
        grates += [span((x + s * 0.19 - 0.008, -0.56, top), (x + s * 0.19 + 0.008, -0.16, top + 0.024)) for s in (-1, 1)]
    pots = []
    for x, radius, high, region in ((-0.58, 0.19, 0.32, "curry"), (0.0, 0.17, 0.26, "broth")):
        z = top + 0.025
        pots.append(turned([(radius - 0.01, 0), (radius, 0.01), (radius, high), (radius + 0.008, high + 0.003), (radius - 0.005, high + 0.003), (radius - 0.006, high - 0.06)],
                           target, METAL, (x, -0.36, z), sides=24))
        pots.append(food([(radius - 0.005, high - 0.055), (radius - 0.005, high - 0.045)], region, target, (x, -0.36, z), sides=20))
        pots += [tube([(x + s * (radius - 0.004), -0.41, z + high - 0.06), (x + s * (radius + 0.035), -0.41, z + high - 0.06), (x + s * (radius + 0.035), -0.31, z + high - 0.06),
                       (x + s * (radius - 0.004), -0.31, z + high - 0.06)], target, 0.007, 0.015, 6) for s in (-1, 1)]
    kettle = turned([(0.13, 0), (0.15, 0.02), (0.15, 0.09), (0.10, 0.15), (0.03, 0.165), (0.03, 0.185), (0.018, 0.190)], target, METAL, (0.58, -0.36, top + 0.025), sides=20)
    hood = surface(build.prism("Hood", [(-0.80, 1.95), (-0.80, 2.07), (-0.35, 2.45), (0, 2.45), (0, 1.95)], -HALF + 0.005, HALF - 0.005, target, "x"), METAL, bevel=0.006)
    finish([*steel, doors, *grips, *dials, boards(grates, target, DARK, 0), *pots, kettle, hood], f"SM_{name}_LOD0")
    colliders(name, [span((-HALF, -deep - 0.045, 0), (HALF, 0, top + 0.03)), span((-HALF, -0.80, 1.95), (HALF, 0, 2.45))], target)


def worktable(name, target):
    """A steel table with dishes on two wall shelves."""
    deep, top = 0.70, 0.85
    steel = [span((-HALF + 0.005, -deep, top - 0.035), (HALF - 0.005, 0, top)), span((-HALF + 0.005, -0.02, top - 0.002), (HALF - 0.005, 0, top + 0.15)),
             span((-HALF + 0.03, -deep + 0.04, 0.20), (HALF - 0.03, -0.03, 0.22))]
    steel += [span((x - 0.02, y - 0.02, 0), (x + 0.02, y + 0.02, top - 0.034)) for x in (-HALF + 0.05, HALF - 0.05) for y in (-deep + 0.05, -0.05)]
    for z in (1.40, 1.78):
        steel += [span((-HALF + 0.02, -0.32, z), (HALF - 0.02, 0, z + 0.018))]
        steel += [span((x - 0.006, -0.28, z - 0.07), (x + 0.006, 0, z + 0.001)) for x in (-0.6, 0.6)]
    pieces = [boards(steel, target, METAL, 0.002)]

    def plates(x, y, z, radius, count):
        pieces.extend(food([(radius * 0.55, 0.010 * k), (radius, 0.010 * k + 0.015), (radius, 0.010 * k + 0.018), (radius * 0.55, 0.010 * k + 0.008)], "white", target,
                           (x, y, z), sides=14) for k in range(count))

    for x in (-0.66, -0.40):
        plates(x, -0.16, 1.418, 0.11, 7)
    for x, z, region in ((0.0, 1.418, "wine"), (0.17, 1.418, "wine"), (0.45, 1.418, "white"), (0.62, 1.418, "white"), (-0.6, 1.798, "wine"), (-0.42, 1.798, "wine")):
        for k in range(4):
            pieces.append(food([(0.028, 0), (0.060, 0.045), (0.060, 0.050), (0.052, 0.046)], region, target, (x, -0.16, z + 0.018 * k), sides=12))
    for x, radius, high in ((0.15, 0.13, 0.17), (0.55, 0.15, 0.13)):
        pieces.append(turned([(radius - 0.01, 0), (radius, 0.01), (radius, high), (radius * 0.4, high + 0.02), (0.012, high + 0.022), (0.020, high + 0.045)], target, METAL,
                             (x, -0.16, 1.798), sides=18))
    pieces.append(slab((-0.62, -0.50, top), (-0.12, -0.20, top + 0.020), "cream", target, bevel=0.003))
    for x, region in ((-0.50, "carrot"), (-0.44, "carrot"), (-0.30, "tomato"), (-0.22, "tomato")):
        pieces.append(food(ball(0.026, 0.9, 4), region, target, (x, -0.35, top + 0.019), sides=10))
    pieces.append(turned([(0.10, 0), (0.17, 0.10), (0.175, 0.10), (0.165, 0.095)], target, METAL, (0.45, -0.36, top), sides=20))
    pieces.append(food([(0.155, 0.085), (0.10, 0.115), (0.02, 0.125)], "cabbage", target, (0.45, -0.36, top), sides=16))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-HALF, -deep, 0), (HALF, 0, top + 0.02)), span((-HALF, -0.32, 1.33), (HALF, 0, 2.02))], target)


def fridge(name, target):
    half, deep, high = 0.44, 0.74, 1.90
    body = boards([span((-half, -deep, 0.10), (half, 0, high))], target, METAL, 0.006, 2)
    low, mid, x = 0.14, 0.94, 0.004
    doors = boards([span((a, -deep - 0.030, c), (b, -deep + 0.002, d)) for a, b in ((-half + 0.006, -x), (x, half - 0.006)) for c, d in ((low, mid - x), (mid + x, 1.70))],
                   target, METAL, 0.008, 2)
    grips = boards([span((s * 0.045 - 0.010, -deep - 0.055, z), (s * 0.045 + 0.010, -deep - 0.028, z + 0.20)) for s in (-1, 1) for z in (0.68, 1.00)], target, DARK, 0.004)
    vents = boards([span((-0.34 + 0.05 * k, -deep - 0.004, 1.76), (-0.34 + 0.05 * k + 0.030, -deep + 0.002, 1.85)) for k in range(8)], target, DARK, 0)
    feet = boards([span((px - 0.025, y - 0.025, 0), (px + 0.025, y + 0.025, 0.102)) for px in (-half + 0.06, half - 0.06) for y in (-deep + 0.06, -0.06)], target, DARK, 0)
    finish([body, doors, grips, vents, feet], f"SM_{name}_LOD0")
    colliders(name, [span((-half, -deep - 0.03, 0), (half, 0, high))], target)


# Things on the counter

def pans(name, target):
    """Curry, fried chicken and salad in a warmer."""
    half, deep, high = 0.48, 0.19, 0.085
    edges = [-half, -half / 3, half / 3, half]
    parts = [span((-half, -deep, 0), (half, deep, 0.030)), span((-half, -deep, 0.030), (half, -deep + 0.022, high)), span((-half, deep - 0.022, 0.030), (half, deep, high))]
    parts += [span((max(x - 0.011, -half), -deep + 0.022, 0.030), (min(x + 0.011, half), deep - 0.022, high)) for x in edges]
    pieces = [boards(parts, target, METAL, 0.002)]
    for k, region in enumerate(("pan_curry", "karaage", "pan_salad")):
        pieces.append(slab((edges[k] + 0.009, -deep + 0.020, 0.029), (edges[k + 1] - 0.009, deep - 0.020, 0.058 if k == 0 else 0.046), region, target))
    for k in range(12):
        x, y = -0.105 + 0.070 * (k % 4), -0.105 + 0.100 * (k // 4) + 0.012 * (k % 2)
        pieces.append(food(ball(0.034, 0.72, 4), "karaage", target, (x, y, 0.042 + 0.006 * (k % 3)), sides=8))
    for k in range(6):
        region = ("potato", "carrot")[k % 2]
        pieces.append(moved(slab((-0.014, -0.014, 0.050), (0.014, 0.014, 0.066), region, target, bevel=0.003), (-0.41 + 0.085 * (k % 3), -0.07 + 0.13 * (k // 3), 0), 25 * k))
    for k in range(5):
        pieces.append(food(ball(0.024, 0.9, 4), "tomato", target, (0.22 + 0.055 * k, 0.06 * (-1) ** k, 0.040), sides=8))
    ladle = tube([(-0.30, 0.02, 0.062), (-0.27, 0.10, 0.17), (-0.26, 0.16, 0.24)], target, 0.005, 0.03, 6)
    tongs = boards([span((0.235, -0.15, 0.086), (0.247, 0.09, 0.092)), span((0.262, -0.15, 0.086), (0.274, 0.09, 0.092))], target, METAL, 0.001)
    finish([*pieces, ladle, tongs], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def rice_jar(name, target):
    body = turned([(0.155, 0), (0.170, 0.015), (0.170, 0.25), (0.176, 0.255), (0.176, 0.275), (0.168, 0.280)], target, WHITE, sides=28)
    band = turned([(0.1715, 0.10), (0.1725, 0.105), (0.1725, 0.135), (0.1715, 0.14)], target, "M_Paint_Sage", sides=28)
    lid = turned([(0.172, 0.279), (0.172, 0.292), (0.120, 0.330), (0.030, 0.342), (0.030, 0.346)], target, WHITE, sides=28)
    knob = turned([(0.014, 0.342), (0.014, 0.356), (0.028, 0.364), (0.026, 0.380), (0.012, 0.384)], target, DARK, sides=14)
    grips = [tube([(s * 0.166, -0.05, 0.19), (s * 0.205, -0.05, 0.19), (s * 0.205, 0.05, 0.19), (s * 0.166, 0.05, 0.19)], target, 0.008, 0.02, 6, DARK) for s in (-1, 1)]
    finish([body, band, lid, knob, *grips], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def trays(name, target):
    pieces = []
    for k in range(14):
        z, shift = 0.014 * k, 0.003 * math.sin(k * 2.3)
        pieces.append(slab((-0.20 + shift, -0.15, z), (0.20 + shift, 0.15, z + 0.011), "tray", target, UP, "brown", 0.002))
        if k < 13:
            pieces.append(slab((-0.185, -0.135, z + 0.0105), (0.185, 0.135, z + 0.0145), "soy", target))
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def condiments(name, target):
    """Soy sauce, spice, chopsticks and napkins in a small box for the middle of a table."""
    half, deep = 0.125, 0.052
    pieces = [slab((-half, -deep, 0), (half, deep, 0.010), "brown", target)]
    pieces += [slab(low, high, "brown", target) for low, high in (((-half, -deep, 0.010), (half, -deep + 0.007, 0.045)), ((-half, deep - 0.007, 0.010), (half, deep, 0.045)),
                                                                  ((-half, -deep + 0.007, 0.010), (-half + 0.007, deep - 0.007, 0.045)), ((half - 0.007, -deep + 0.007, 0.010), (half, deep - 0.007, 0.045)))]
    pieces.append(food([(0.024, 0.0), (0.026, 0.070), (0.012, 0.092), (0.012, 0.098)], "soy", target, (-0.090, 0, 0.010), sides=10))
    pieces.append(food([(0.014, 0.097), (0.013, 0.116)], "tomato", target, (-0.090, 0, 0.010), sides=10))
    pieces.append(slab((-0.1085, -0.0275, 0.040), (-0.0715, -0.0235, 0.072), "label_soy", target, FRONT, "tomato"))
    pieces.append(food([(0.017, 0), (0.017, 0.060)], "tomato", target, (-0.038, 0, 0.010), sides=10))
    pieces.append(food([(0.018, 0.060), (0.016, 0.076)], "leaf", target, (-0.038, 0, 0.010), sides=10))
    pieces.append(slab((0.000, -0.036, 0.010), (0.056, 0.036, 0.118), "wine", target))
    for k in range(10):
        pieces.append(slab((0.006 + 0.0095 * (k % 5), -0.022 + 0.028 * (k // 5), 0.100), (0.011 + 0.0095 * (k % 5), -0.017 + 0.028 * (k // 5), 0.168 + 0.004 * (k % 3)), "miso", target))
    pieces.append(slab((0.068, -0.036, 0.010), (0.112, 0.036, 0.085), "white", target))
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


# Meals

def tray(target):
    half_x, half_y = 0.20, 0.15
    pieces = [slab((-half_x, -half_y, 0), (half_x, half_y, 0.006), "tray", target, UP, "brown")]
    for low, high in (((-half_x, -half_y, 0.006), (half_x, -half_y + 0.007, 0.016)), ((-half_x, half_y - 0.007, 0.006), (half_x, half_y, 0.016)),
                      ((-half_x, -half_y + 0.007, 0.006), (-half_x + 0.007, half_y - 0.007, 0.016)), ((half_x - 0.007, -half_y + 0.007, 0.006), (half_x, half_y - 0.007, 0.016))):
        pieces.append(slab(low, high, "brown", target))
    return pieces


def sticks(target, y=-0.128):
    return [food([(0.0015, 0), (0.0036, 0.15), (0.0036, 0.205)], "miso", target, (-0.110, y + 0.007 * s, 0.0100), (1, 0.01 * s, 0), 6) for s in (-1, 1)]


def glass(target, x, y):
    return [food([(0.026, 0), (0.031, 0.085), (0.0285, 0.085), (0.024, 0.070)], "blue", target, (x, y, 0.006), sides=12)]


def meal_set(name, target):
    """The set of the day: rice on the left, soup on the right, fried chicken behind them."""
    base = 0.006
    pieces = tray(target) + sticks(target)
    pieces.append(food(bowl_profile(0.057, 0.055, 0.024), "white", target, (-0.110, -0.055, base), sides=14))
    pieces.append(food([(0.050, 0.038), (0.050, 0.048), (0.038, 0.064), (0.008, 0.071)], "rice", target, (-0.110, -0.055, base), sides=12))
    pieces.append(food(bowl_profile(0.056, 0.056, 0.026), "wine", target, (0.110, -0.055, base), sides=14))
    pieces.append(food([(0.049, 0.038), (0.050, 0.044)], "miso", target, (0.110, -0.055, base), sides=12))
    pieces += [moved(slab((-0.007, -0.007, 0.046), (0.007, 0.007, 0.0535), region, target), (x, y, 0), turn)
               for x, y, turn, region in ((0.095, -0.045, 20, "white"), (0.122, -0.068, 50, "white"), (0.120, -0.038, 10, "leaf"))]
    pieces.append(food([(0.058, 0), (0.088, 0.014), (0.088, 0.018), (0.056, 0.008)], "white", target, (-0.010, 0.062, base), sides=18))
    pieces.append(food([(0.040, 0.008), (0.032, 0.030), (0.010, 0.042)], "cabbage", target, (0.022, 0.085, base), sides=10))
    for x, y, lift in ((-0.050, 0.050, 0), (-0.012, 0.030, 0), (-0.046, 0.088, 0), (-0.030, 0.062, 0.018)):
        pieces.append(food(ball(0.023, 0.75, 4), "karaage", target, (x, y, base + 0.008 + lift), sides=9))
    pieces.append(food(ball(0.014, 0.95, 4), "tomato", target, (0.038, 0.043, base + 0.010), sides=8))
    pieces.append(food([(0.024, 0), (0.040, 0.030), (0.040, 0.033), (0.032, 0.026)], "blue", target, (-0.145, 0.080, base), sides=12))
    pieces.append(food([(0.033, 0.025), (0.020, 0.036), (0.006, 0.038)], "yolk", target, (-0.145, 0.080, base), sides=10))
    pieces += glass(target, 0.140, 0.085)
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def half_disc(radius, side, z0, z1, target, region, cut=0.0, steps=9):
    outline = [(side * (cut + (radius - cut) * math.sin(math.pi * k / steps)) if 0 < k < steps else side * cut, -radius * math.cos(math.pi * k / steps)) for k in range(steps + 1)]
    obj = build.prism("Half", outline, z0, z1, target, "z")
    build.soften(obj, 0)
    prints.project(obj, region)
    return obj


def meal_curry(name, target):
    """Rice on the left and curry on the right, with a spoon."""
    base, x0, y0 = 0.006, -0.035, 0.010
    pieces = tray(target)
    pieces.append(food([(0.075, 0), (0.118, 0.018), (0.118, 0.022), (0.082, 0.010)], "white", target, (x0, y0, base), sides=22))
    pieces.append(moved(half_disc(0.092, 1, 0.010, 0.021, target, "curry", -0.016), (x0, y0, base)))
    rice = food([(0.066, 0.008), (0.062, 0.024), (0.042, 0.038), (0.010, 0.042)], "rice", target, sides=14)
    rice.data.transform(Matrix.Translation((x0 - 0.036, y0, base)) @ Matrix.Diagonal((0.72, 1.12, 1, 1)))
    pieces.append(rice)
    for k, (x, y) in enumerate(((0.030, 0.030), (0.052, -0.010), (0.022, -0.030), (0.036, 0.056), (0.046, -0.044))):
        pieces.append(moved(slab((-0.010, -0.009, 0.016), (0.010, 0.009, 0.029), ("carrot", "potato", "karaage")[k % 3], target, bevel=0.0025), (x0 + x, y0 + y, base), 33 * k))
    pieces += [food([(0.010, 0.016), (0.010, 0.026)], "tomato", target, (x0 - 0.010 + 0.014 * k, y0 + 0.078 - 0.005 * k, base), sides=7) for k in range(3)]
    spoon = build.prism("Spoon", [(-0.006, -0.02), (-0.020, -0.040), (-0.018, -0.072), (0, -0.088), (0.018, -0.072), (0.020, -0.040), (0.006, -0.02), (0.005, 0.085), (-0.005, 0.085)],
                        0.0065, 0.0105, target, "z")
    spoon.data.transform(Matrix.Translation((0.118, -0.030, 0)) @ Matrix.Rotation(math.pi, 4, "Z"))
    build.soften(spoon, 0)
    prints.project(spoon, "steel")
    pieces += [spoon, *glass(target, 0.145, 0.095)]
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def meal_ramen(name, target):
    base = (-0.020, 0.018, 0.006)
    pieces = tray(target) + sticks(target)
    pieces.append(food([(0.040, 0), (0.044, 0.010), (0.088, 0.045), (0.104, 0.085), (0.099, 0.085), (0.088, 0.060)], "wine", target, base, sides=22))
    pieces.append(food([(0.092, 0.066), (0.094, 0.072)], "broth", target, base, sides=20))
    pieces.append(food([(0.070, 0.070), (0.062, 0.080), (0.020, 0.085)], "noodle", target, base, sides=16))
    for x, turn in ((-0.030, 14), (0.000, 4)):  # Sheets of nori stand at the back.
        pieces.append(moved(slab((-0.026, -0.001, 0.068), (0.026, 0.001, 0.120), "nori", target), (base[0] + x, base[1] + 0.066 - x * 0.1, base[2]), turn))
    for x, y in ((0.046, 0.030), (0.052, -0.008)):
        pieces.append(food([(0.018, 0.074), (0.021, 0.086), (0.020, 0.0885)], "egg", target, (base[0] + x, base[1] + y, base[2]), sides=12))
        pieces.append(food([(0.011, 0.088), (0.010, 0.0905)], "yolk", target, (base[0] + x, base[1] + y, base[2]), sides=10))
    for x, y in ((-0.052, 0.014), (-0.046, -0.026)):
        pieces.append(food([(0.021, 0.076), (0.021, 0.0865)], "naruto", target, (base[0] + x, base[1] + y, base[2]), sides=14, view=UP))
    for k, (x, y) in enumerate(((0.006, -0.050), (0.030, -0.044))):
        pieces.append(food([(0.026, 0.074), (0.026, 0.087 + 0.003 * k)], "karaage", target, (base[0] + x, base[1] + y, base[2]), sides=12))
    for k in range(7):
        pieces.append(moved(slab((-0.005, -0.003, 0.083), (0.005, 0.003, 0.0895), "leaf", target), (base[0] - 0.012 + 0.010 * (k % 4), base[1] - 0.008 + 0.014 * (k // 3), base[2]), 47 * k))
    pieces += glass(target, 0.145, 0.095)
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


# Machines

def dispenser(name, target):
    """Cold water and clean glasses on a cabinet."""
    top = 0.85
    cabinet = wood([span((-0.30, -0.45, 0.06), (0.30, 0, top)), span((-0.28, -0.42, 0), (0.28, -0.02, 0.06))], target, 0.006, WOOD)
    door = wood([span((-0.285, -0.462, 0.09), (-0.004, -0.448, top - 0.03)), span((0.004, -0.462, 0.09), (0.285, -0.448, top - 0.03))], target, 0.004, WOOD)
    body = boards([span((-0.27, -0.34, top), (0.05, -0.02, top + 0.05)), span((-0.27, -0.22, top + 0.05), (0.05, -0.02, top + 0.50)),
                   span((-0.27, -0.34, top + 0.32), (0.05, -0.22, top + 0.50))], target, METAL, 0.005, 2)
    grille = boards([span((-0.24, -0.325, top + 0.049), (0.02, -0.235, top + 0.054))], target, DARK, 0)
    taps = [turned([(0.012, 0), (0.012, 0.05), (0.008, 0.06)], target, DARK, (x, -0.28, top + 0.325), (0, 0, -1), 10) for x in (-0.18, -0.04)]
    plate = sign_plate((-0.245, -0.344, top + 0.345), (0.025, -0.338, top + 0.475), "water", target, FRONT, "blue")
    tray_ = boards([span((0.075, -0.40, top), (0.28, -0.05, top + 0.014))], target, METAL, 0.003)
    glasses = [food([(0.031, 0), (0.026, 0.080)], "blue", target, (0.115 + 0.065 * (k % 3) * 0.95, -0.34 + 0.075 * (k // 3), top + 0.014), sides=10) for k in range(12)]
    finish([cabinet, door, body, grille, *taps, plate, tray_, *glasses], f"SM_{name}_LOD0")
    colliders(name, [span((-0.30, -0.462, 0), (0.30, 0, top)), span((-0.27, -0.34, top), (0.05, 0, top + 0.50))], target)


def vending(name, target):
    half, deep, high = 0.50, 0.70, 1.83
    front = -deep
    shell = mirrored((half - 0.05, front, 0.05), (half, 0, high))
    shell += [span((-half + 0.05, front, 1.54), (half - 0.05, 0, high)), span((-half + 0.05, front, 0.05), (half - 0.05, 0, 0.80)),
              span((-half + 0.05, front + 0.14, 0.80), (half - 0.05, 0, 1.54))]
    pieces = [boards(shell, target, WHITE, 0.006, 2)]
    pieces.append(boards([span((-half + 0.03, front + 0.04, 0), (half - 0.03, -0.03, 0.052))], target, DARK, 0))
    pieces.append(sign_plate((-0.39, front - 0.006, 1.58), (0.39, front + 0.002, 1.79), "drinks", target, FRONT, "blue"))
    pieces.append(sign_plate((-half + 0.05, front - 0.004, 0.10), (half - 0.05, front + 0.002, 0.16), "blue", target, FRONT, "blue"))
    colors = ("green", "blue", "orange", "brown", "yellow", "tomato", "white")
    for row in range(3):
        z = 0.815 + 0.240 * row
        pieces.append(boards([span((-half + 0.049, front + 0.008, z - 0.015), (half - 0.049, front + 0.141, z))], target, WHITE, 0))
        pieces += [sign_plate((-0.44 + 0.30 * k, front + 0.003, z - 0.014), (-0.16 + 0.30 * k, front + 0.0075, z + 0.018), "prices", target) for k in range(3)]
        for k in range(8):
            region, x = colors[(k * 3 + row * 2) % 7], -0.385 + 0.110 * k
            bottle = [(0.027, 0), (0.030, 0.010), (0.030, 0.105), (0.012, 0.145)] if row else [(0.031, 0), (0.033, 0.008), (0.033, 0.110), (0.028, 0.120)]
            pieces.append(food(bottle, region, target, (x, front + 0.075, z), sides=10))
            if row:
                pieces.append(food([(0.014, 0.144), (0.013, 0.162)], "white", target, (x, front + 0.075, z), sides=8))
    pieces.append(boards([span((0.14, front - 0.008, 0.50), (0.43, front + 0.002, 0.74)), span((-0.40, front - 0.006, 0.24), (0.40, front + 0.002, 0.42))], target, DARK, 0.002))
    pieces.append(boards([span((-0.37, front - 0.016, 0.27), (0.37, front - 0.005, 0.385)), span((0.17, front - 0.014, 0.68), (0.29, front - 0.007, 0.70)),
                          span((0.34, front - 0.014, 0.62), (0.40, front - 0.007, 0.70))], target, WHITE, 0.002))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-half, front - 0.016, 0), (half, 0, high))], target)


def ticket(name, target):
    half, front, high = 0.27, -0.40, 1.55
    body = boards([span((-half, front, 0.06), (half, 0, high))], target, WHITE, 0.010, 2)
    base = boards([span((-half + 0.02, front + 0.03, 0), (half - 0.02, -0.02, 0.062))], target, DARK, 0)
    header = sign_plate((-0.145, front - 0.008, 1.40), (0.145, front + 0.002, 1.495), "ticket", target, FRONT, "red")
    panel = sign_plate((-0.196, front - 0.008, 1.16), (0.196, front + 0.002, 1.358), "panel", target, FRONT, "navy")
    dark = boards([span((-0.20, front - 0.006, 0.96), (0.20, front + 0.002, 1.12)), span((-0.15, front - 0.006, 0.62), (0.15, front + 0.002, 0.76))], target, DARK, 0.003)
    steel = boards([span((-0.17, front - 0.014, 1.04), (-0.03, front - 0.005, 1.065)), span((0.05, front - 0.014, 1.00), (0.10, front - 0.005, 1.08)),
                    span((-0.14, front - 0.030, 0.61), (0.14, front - 0.004, 0.635))], target, WHITE, 0.002)
    slip = sign_plate((-0.035, front - 0.022, 0.636), (0.035, front - 0.020, 0.690), "cream", target)
    finish([body, base, header, panel, dark, steel, slip], f"SM_{name}_LOD0")
    colliders(name, [span((-half, front - 0.03, 0), (half, 0, high))], target)


# Signs

def sign_hanging(name, target, region):
    """Two printed plates, so that the text can be read from both sides."""
    drop, high, half = 0.34, 0.220, 0.40
    pieces = [sign_plate(low, high_, "navy", target, None) for low, high_ in (
        *(((x - 0.005, -0.005, -drop - 0.01), (x + 0.005, 0.005, 0)) for x in (-0.30, 0.30)), ((-half - 0.008, -0.009, -drop - 0.008), (half + 0.008, 0.009, -drop + 0.004)))]
    for turn in (0, 180):
        plate = sign_plate((-half, -0.007, -drop - high - 0.008), (half, -0.0002, -drop - 0.008), region, target)
        plate.data.transform(Matrix.Rotation(math.radians(turn), 4, "Z"))
        pieces.append(plate)
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def menu(name, target):
    half_x, half_z, rail = 0.715, 0.355, 0.035
    frame = [span((-half_x - rail, -0.024, s * half_z if s > 0 else -half_z - rail), (half_x + rail, 0, half_z + rail if s > 0 else -half_z)) for s in (-1, 1)]
    frame += mirrored((half_x, -0.024, -half_z), (half_x + rail, 0, half_z))
    board = sign_plate((-half_x - 0.002, -0.014, -half_z - 0.002), (half_x + 0.002, -0.002, half_z + 0.002), "menu", target)
    finish([wood(frame, target, 0.004, WOOD), board], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def poster(name, target):
    finish([sign_plate((-0.171, -0.0016, -0.262), (0.171, 0, 0.262), "poster", target)], f"SM_{name}_LOD0")
    bounds_collider(name, target)


PREFIX = "nd.prop.school."
HANGING = {"set": "set", "rice": "rice", "noodles": "noodles", "return": "return"}
BUILDERS = {
    f"{PREFIX}table_cafeteria": table,
    f"{PREFIX}chair_cafeteria": chair,
    f"{PREFIX}counter_serving": counter,
    f"{PREFIX}station_return": station_return,
    f"{PREFIX}range_kitchen": range_,
    f"{PREFIX}worktable_kitchen": worktable,
    f"{PREFIX}fridge_kitchen": fridge,
    f"{PREFIX}pans_serving": pans,
    f"{PREFIX}jar_rice": rice_jar,
    f"{PREFIX}trays_stack": trays,
    f"{PREFIX}condiments": condiments,
    f"{PREFIX}meal_set": meal_set,
    f"{PREFIX}meal_curry": meal_curry,
    f"{PREFIX}meal_ramen": meal_ramen,
    f"{PREFIX}dispenser_water": dispenser,
    f"{PREFIX}machine_vending": vending,
    f"{PREFIX}machine_ticket": ticket,
    f"{PREFIX}menu_cafeteria": menu,
    f"{PREFIX}poster_meal": poster,
    **{f"{PREFIX}sign_{key}": lambda n, t, r=region: sign_hanging(n, t, r) for key, region in HANGING.items()},
}

if __name__ == "__main__":
    build_all(BUILDERS)
