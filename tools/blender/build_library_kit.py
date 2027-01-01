# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the furniture, books, signs and small things of the school library.
Paint the textures first with school_materials.py, home_materials.py and library_print.py.

blender --background --python-exit-code 1 --python tools/blender/build_library_kit.py [-- <id> ...]

- The wall shelf has its back at y = 0. The low shelf has books on both sides and its pivot in the middle.
- The books use the same position as their shelf. All books of a shelf are one mesh with one material.
- Signs stand on a shelf. Notices use the same position as the notice board.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import home_materials as shared  # noqa: E402
import library_print as prints  # noqa: E402
import nd_build as build  # noqa: E402
from build_home_furniture import mirrored, wood  # noqa: E402
from build_kitchen_props import bounds_collider  # noqa: E402
from build_school_furniture import tube  # noqa: E402
from build_small_props import FRONT, UP, block, turned  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402

METAL, WOOD, PALE, DARK, WHITE = "M_Metal_Aluminum", "M_Wood_Light", "M_Wood_Pale", "M_Ink_Dark", "M_Ceramic_White"
HALF, THICK, BASE = 0.90, 0.022, 0.08
BAYS = ((-HALF + THICK, -THICK / 2), (THICK / 2, HALF - THICK))  # Inner left and right edges of the two halves
WALL = dict(height=2.10, depth=0.30, levels=7)
LOW = dict(height=1.20, depth=0.28, levels=4)  # Depth of one side


def heights(height, levels, **_):
    """Top side of every shelf board that carries books."""
    step = (height - THICK - BASE) / levels
    return [BASE + THICK + k * step for k in range(levels)]


def printed(obj, region, view=None, other="white", bevel=0.0):
    build.soften(obj, bevel, 1)
    prints.project(obj, region, view, other)
    return obj


def shelf_wall(name, target):
    top, deep = WALL["height"], WALL["depth"]
    parts = mirrored((HALF - THICK, -deep, 0), (HALF, 0, top - THICK))
    parts += [span((-THICK / 2, -deep + 0.004, BASE), (THICK / 2, -0.010, top - THICK)),
              span((-HALF, -deep, top - THICK), (HALF, 0, top)), span((-HALF + THICK, -0.010, BASE), (HALF - THICK, -0.002, top - THICK)),
              span((-HALF + THICK, -deep + 0.03, 0), (HALF - THICK, -deep + 0.05, BASE))]
    parts += [span((low, -deep + 0.004, z - THICK), (high, -0.010, z)) for z in heights(**WALL) for low, high in BAYS]
    finish([wood(parts, target, 0.004, PALE)], f"SM_{name}_LOD0")
    colliders(name, [span((-HALF, -deep, 0), (HALF, 0, top))], target)


def shelf_low(name, target):
    top, deep = LOW["height"], LOW["depth"]
    parts = mirrored((HALF - THICK, -deep, 0), (HALF, deep, top - 0.028))
    parts += [span((-HALF - 0.012, -deep - 0.012, top - 0.028), (HALF + 0.012, deep + 0.012, top)),
              span((-HALF + THICK, -0.006, BASE), (HALF - THICK, 0.006, top - 0.028))]
    for side in (-1, 1):
        def box(x0, x1, near, far, z0, z1):
            return span((x0, min(side * near, side * far), z0), (x1, max(side * near, side * far), z1))
        parts.append(box(-THICK / 2, THICK / 2, 0.006, deep - 0.004, BASE, top - 0.028))
        parts.append(box(-HALF + THICK, HALF - THICK, deep - 0.05, deep - 0.03, 0, BASE))
        parts += [box(low, high, 0.006, deep - 0.004, z - THICK, z) for z in heights(**LOW) for low, high in BAYS]
    finish([wood(parts, target, 0.004, PALE)], f"SM_{name}_LOD0")
    colliders(name, [span((-HALF, -deep, 0), (HALF, deep, top))], target)


def books(name, target, rows, seed):
    """Books side by side. rows lists the subject, left and right edge, height, front and whether they face +Y.

    Their backs and undersides are never visible, so they are left out.
    """
    rng, mesh = np.random.default_rng(seed), build.bmesh.new()
    layer = mesh.loops.layers.uv.new("UV0")
    meter = prints.SIZE

    def face(corners, pixels):
        made = mesh.faces.new([points[c] for c in corners])
        for loop, (u, v) in zip(made.loops, pixels):
            loop[layer].uv = (u / meter, v / meter)

    for subject, left, right, z, front, back in rows:
        strip = list(prints.SUBJECTS).index(subject) * prints.STRIP
        stock = prints.shelf_of(subject)
        start, x = int(rng.integers(len(stock))), left + 0.004
        limit = right - 0.004 - (float(rng.uniform(0.05, 0.22)) if rng.random() < 0.4 else 0)  # Some rows have room left.
        for k in range(len(stock)):
            u, thick, tall, cover, _ = stock[(start + k) % len(stock)]
            wide, high, deep = thick / meter - 0.0012, tall / meter, 0.125 + 0.015 * (tall - 166) / 34
            if x + wide > limit:
                break
            y = front + float(rng.uniform(0, 0.012))
            points = {}
            for i, px in enumerate((x, x + wide)):
                for j, py in enumerate((y, y + deep)):
                    for n, pz in enumerate((z, z + high)):
                        points[i, j, n] = mesh.verts.new((-px, -py, pz) if back else (px, py, pz))
            a, b = u + 0.6, u + thick - 0.6
            face([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(a, strip), (b, strip), (b, strip + tall), (a, strip + tall)])
            base, c = len(prints.SUBJECTS) * prints.STRIP, cover * prints.COVER_WIDE + 2
            d = deep * meter
            for corners in ([(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)], [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]):
                face(corners, [(c, base + 2), (c, base + 2 + d), (c + tall, base + 2 + d), (c + tall, base + 2)])
            paper = base + prints.COVER_TALL + 2
            face([(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], [(k * 20, paper), (k * 20, paper + thick - 2), (k * 20 + d, paper + thick - 2),
                                                                (k * 20 + d, paper)])
            x += thick / meter
    obj = build.add_object("Books", mesh, target)
    obj.data.materials.append(shared.get("M_Print_Books"))
    finish([obj], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def books_wall(name, target, subject, seed):
    books(name, target, [(subject, *bay, z, -WALL["depth"] + 0.030, False) for z in heights(**WALL) for bay in BAYS], seed)


def books_low(name, target, subject, seed):
    books(name, target, [(subject, *bay, z, -LOW["depth"] + 0.030, back) for back in (False, True) for z in heights(**LOW) for bay in BAYS], seed)


def sign(name, target, region):
    """Stands on a shelf and shows the subject on both sides."""
    pieces = [boards([span((x - 0.012, -0.045, 0), (x + 0.012, 0.045, 0.010)) for x in (-0.15, 0.15)]
                     + [span((x - 0.005, -0.004, 0.008), (x + 0.005, 0.004, 0.030)) for x in (-0.15, 0.15)], target, METAL, 0.002)]
    for turn in (0, 180):
        plate = printed(block((-0.2045, -0.006, 0.026), (0.2045, -0.0002, 0.172), target), region, FRONT, "navy")
        plate.data.transform(Matrix.Rotation(math.radians(turn), 4, "Z"))
        pieces.append(plate)
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def table(name, target):
    half_x, half_y, top = 0.90, 0.45, 0.70
    plate = surface(build.boxes("Top", [span((-half_x, -half_y, top - 0.028), (half_x, half_y, top))], target), WOOD, shared.WOOD_SCALE, True, 0.008, 3)
    legs = []
    for x in (-half_x + 0.10, half_x - 0.10):
        legs.append(tube([(x, -half_y + 0.07, 0.006), (x, -half_y + 0.07, top - 0.045), (x, half_y - 0.07, top - 0.045), (x, half_y - 0.07, 0.006)],
                         target, 0.018, 0.05, 10))
        legs += [turned([(0.022, 0), (0.022, 0.020), (0.018, 0.026)], target, DARK, (x, y, 0), sides=12) for y in (-half_y + 0.07, half_y - 0.07)]
    beam = boards([span((-half_x + 0.10, -0.025, top - 0.068), (half_x - 0.10, 0.025, top - 0.027))], target, METAL, 0.003)
    finish([plate, *legs, beam], f"SM_{name}_LOD0")
    colliders(name, [span((-half_x, -half_y, top - 0.07), (half_x, half_y, top)),
                     *(span((x - 0.02, -half_y + 0.05, 0), (x + 0.02, half_y - 0.05, top - 0.07)) for x in (-half_x + 0.10, half_x - 0.10))], target)


def counter(name, target):
    """The lending desk. Visitors stand at the closed front, and the other side has open shelves."""
    half, front, back, top = 0.90, -0.30, 0.30, 0.92
    parts = mirrored((half - 0.026, front, 0), (half, back, top - 0.030))
    parts += [span((-half + 0.026, front + 0.012, 0.07), (half - 0.026, front + 0.030, top - 0.030)),
              span((-half + 0.026, front + 0.030, 0), (half - 0.026, front + 0.048, 0.07)),
              span((-0.011, front + 0.030, 0.07), (0.011, back - 0.004, top - 0.030))]
    parts += [span((low, front + 0.030, z), (high, back - 0.004, z + 0.020)) for z in (0.07, 0.36, 0.63)
              for low, high in ((-half + 0.026, -0.011), (0.011, half - 0.026))]
    slats = [span((-half + 0.060 + k * 0.1405, front + 0.002, 0.10), (-half + 0.060 + k * 0.1405 + 0.096, front + 0.013, top - 0.060)) for k in range(12)]
    plate = surface(build.boxes("Top", [span((-half - 0.02, front - 0.05, top - 0.030), (half + 0.02, back + 0.02, top))], target), WOOD,
                    shared.WOOD_SCALE, True, 0.008, 3)
    finish([wood(parts, target, 0.004, PALE), wood(slats, target, 0.003, WOOD), plate], f"SM_{name}_LOD0")
    colliders(name, [span((-half - 0.02, front - 0.05, 0), (half + 0.02, back + 0.02, top))], target)


def laptop(name, target):
    half, deep = 0.155, 0.108
    base = boards([span((-half, -deep, 0.003), (half, deep, 0.016))], target, METAL, 0.003, 2)
    feet = boards([span((x - 0.01, y - 0.01, 0), (x + 0.01, y + 0.01, 0.004)) for x in (-0.13, 0.13) for y in (-0.085, 0.085)], target, DARK, 0)
    keys = boards([span((-0.135 + k * 0.0245, 0.060 - row * 0.021, 0.015), (-0.135 + k * 0.0245 + 0.0205, 0.078 - row * 0.021, 0.0185))
                   for row in range(4) for k in range(11)], target, DARK, 0)
    pad = boards([span((-0.045, -0.090, 0.0150), (0.045, -0.030, 0.0168))], target, WHITE, 0)
    finish([base, feet, keys, pad], f"SM_{name}_LOD0")
    lid = boards([span((-half, 0, 0), (half, 0.007, 0.205))], target, METAL, 0.002, 2)
    bezel = boards([span((-half + 0.004, -0.0012, 0.010), (half - 0.004, 0.002, 0.201))], target, DARK, 0)
    view = printed(block((-0.1370, -0.0022, 0.032), (0.1370, 0, 0.1875), target), "screen", FRONT, "navy")
    screen = [lid, bezel, view]
    lean = Matrix.Translation((0, deep - 0.006, 0.016)) @ Matrix.Rotation(math.radians(-14), 4, "X")
    for part in screen:
        part.data.transform(lean)
    finish(screen, f"SM_{name}_Screen_LOD0", (0, deep - 0.006, 0.016))
    colliders(name, [span((-half, -deep, 0), (half, deep + 0.055, 0.215))], target)


def cart(name, target):
    half, deep, high = 0.36, 0.19, 0.95
    pieces = []
    for x in (-half, half):
        pieces.append(tube([(x, -deep + 0.02, 0.085), (x, -deep + 0.02, high), (x, deep - 0.02, high), (x, deep - 0.02, 0.085)], target, 0.013, 0.06, 8))
        for y in (-deep + 0.02, deep - 0.02):
            pieces.append(turned([(0.034, -0.011), (0.038, -0.007), (0.038, 0.007), (0.034, 0.011)], target, DARK, (x, y, 0.038), (1, 0, 0), 16))
            pieces.append(boards([span((x - 0.018, y - 0.010, 0.036), (x - 0.013, y + 0.010, 0.088)), span((x + 0.013, y - 0.010, 0.036), (x + 0.018, y + 0.010, 0.088)),
                                  span((x - 0.018, y - 0.010, 0.078), (x + 0.018, y + 0.010, 0.088))], target, METAL, 0))
    trays = []
    for z in (0.20, 0.58):
        trays += [span((-half + 0.013, -deep, z), (half - 0.013, deep, z + 0.018)), span((-half + 0.013, -deep, z + 0.018), (half - 0.013, -deep + 0.014, z + 0.050)),
                  span((-half + 0.013, deep - 0.014, z + 0.018), (half - 0.013, deep, z + 0.050))]
    finish([*pieces, wood(trays, target, 0.003, WOOD)], f"SM_{name}_LOD0")
    colliders(name, [span((-half - 0.018, -deep, 0), (half + 0.018, deep, high))], target)


def display(name, target):
    """New books with their covers to the front, on two steps."""
    half, deep, top = 0.42, 0.36, 1.18
    parts = mirrored((half - 0.020, -deep, 0), (half, 0, 0.60)) + mirrored((half - 0.020, -0.20, 0.60), (half, 0, top))
    parts += [span((-half + 0.020, -0.016, 0.05), (half - 0.020, -0.004, top)), span((-half + 0.020, -deep, 0.56), (half - 0.020, -0.016, 0.58)),
              span((-half + 0.020, -0.20, 0.86), (half - 0.020, -0.016, 0.88)), span((-half + 0.020, -deep, 0.58), (half - 0.020, -deep + 0.014, 0.61)),
              span((-half + 0.020, -0.20, 0.88), (half - 0.020, -0.186, 0.91)), span((-half + 0.020, -deep + 0.02, 0), (half - 0.020, -deep + 0.04, 0.56))]
    pieces = [wood(parts, target, 0.004, WOOD)]
    for k in range(6):
        row, column = divmod(k, 3)
        book = printed(block((-0.0732, -0.018, 0), (0.0732, 0, 0.205), target), f"cover{k}", FRONT, "paper")
        x, y, z = -0.235 + column * 0.235, (-deep + 0.040, -0.160)[row], (0.580, 0.880)[row]
        book.data.transform(Matrix.Translation((x, y, z + 0.001)) @ Matrix.Rotation(math.radians(-15), 4, "X") @ Matrix.Translation((0, 0.018, 0)))
        low = min(v.co.z for v in book.data.vertices)
        book.data.transform(Matrix.Translation((0, 0, z + 0.0005 - low)))
        pieces.append(book)
    pieces.append(printed(block((-0.146, -0.022, 1.118), (0.146, -0.014, 1.170), target), "header", FRONT, "navy"))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-half, -deep, 0), (half, 0, 0.61)), span((-half, -0.20, 0.61), (half, 0, top))], target)


def bench(name, target):
    half, deep, seat = 0.70, 0.24, 0.42
    frame = mirrored((half - 0.10, -deep + 0.03, 0), (half - 0.065, deep - 0.03, seat - 0.13))
    frame += [span((-half, -deep, seat - 0.13), (half, deep, seat - 0.10)), span((-half + 0.10, -0.015, 0.14), (half - 0.10, 0.015, 0.18))]
    cushion = surface(build.boxes("Cushion", [span((-half + 0.005, -deep + 0.005, seat - 0.10), (half - 0.005, deep - 0.005, seat))], target), "M_Cloth_Green",
                      shared.PAINT_SCALE, bevel=0.030, segments=3)
    finish([wood(frame, target, 0.006, WOOD), cushion], f"SM_{name}_LOD0")
    colliders(name, [span((-half, -deep, 0), (half, deep, seat))], target)


def stool(name, target):
    """A step to reach the upper boards."""
    half = 0.20
    parts = mirrored((half - 0.020, -0.19, 0), (half, 0.01, 0.20)) + mirrored((half - 0.020, 0.01, 0), (half, 0.19, 0.42))
    parts += [span((-half - 0.008, -0.20, 0.20), (half + 0.008, 0.01, 0.222)), span((-half - 0.008, 0.0, 0.42), (half + 0.008, 0.20, 0.442)),
              span((-half + 0.020, 0.012, 0.03), (half - 0.020, 0.026, 0.199)), span((-half + 0.020, 0.170, 0.25), (half - 0.020, 0.184, 0.42))]
    finish([boards(parts, target, WOOD, 0.004)], f"SM_{name}_LOD0")
    colliders(name, [span((-half, -0.20, 0), (half, 0.01, 0.222)), span((-half, 0.01, 0), (half, 0.20, 0.442))], target)


def plant(name, target):
    pot = turned([(0.105, 0), (0.115, 0.010), (0.150, 0.270), (0.158, 0.275), (0.158, 0.300), (0.142, 0.300), (0.138, 0.255)], target, WHITE, sides=24)
    soil = turned([(0.139, 0.245), (0.139, 0.262)], target, DARK, sides=20)
    rng, pieces = np.random.default_rng(3), [pot, soil]
    for k in range(17):
        turn, rise = k * 2.4, 0.5 + 0.8 * k / 16
        reach, length = 0.30 - 0.10 * k / 16, 0.34 + 0.05 * float(rng.uniform(-1, 1))
        root = Vector((0.03 * math.cos(turn), 0.03 * math.sin(turn), 0.26))
        out, across = Vector((math.cos(turn), math.sin(turn), 0)), Vector((-math.sin(turn), math.cos(turn), 0))
        tip = root + out * reach * 0.45 + Vector((0, 0, rise * 0.55))
        pieces.append(tube([root, root.lerp(tip, 0.55) + Vector((0, 0, 0.05)), tip], target, 0.005, 0.05, 4, "M_Leaf_Green"))
        rows = []
        for j in range(6):
            t = j / 5
            middle = tip + out * length * t * 0.85 + Vector((0, 0, 0.12 * math.sin(t * 2.6) - 0.10 * t * t))
            half = 0.062 * math.sin(math.pi * (0.06 + 0.90 * t)) ** 0.8
            rows.append([middle + across * half * s + Vector((0, 0, 0.018 * abs(s) * (1 - t))) for s in (-1, 0, 1)])
        pieces.append(surface(build.sheet("Leaf", rows, 0.002, target), "M_Leaf_Green", bevel=0))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-0.158, -0.158, 0), (0.158, 0.158, 0.300)), span((-0.25, -0.25, 0.300), (0.25, 0.25, 1.10))], target)


def open_book(name, target):
    half, deep = 0.145, 0.0920
    cover = printed(block((-half - 0.003, -deep - 0.003, 0), (half + 0.003, deep + 0.003, 0.002), target), "pages", Vector((0, 0, 0)), "navy")
    steps = [k / 6 for k in range(7)]
    bend = [(0.004 + half * t, 0.004 + 0.012 * math.sin(math.pi * min(1, t * 1.25 + 0.05)) ** 0.7 * (1 - 0.6 * t)) for t in steps]
    bend = [(x - 0.004, z) for x, z in bend]
    outline = [(-x, z) for x, z in reversed(bend)] + bend[1:] + [(half, 0.0021), (-half, 0.0021)]
    pages = build.prism("Pages", outline, -deep, deep, target, "y")
    prints.project(pages, "pages", UP, "paper")
    finish([cover, pages], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def notices(name, target):
    pieces = []
    for region, x, z, turn in (("recommend", -0.58, 0.0, -0.6), ("rules", 0.02, 0.06, 0.5), ("quiet", 0.56, 0.05, -0.7)):
        width, height = (v / prints.SIZE for v in prints.REGIONS[region][2:])
        paper = printed(block((-width / 2, -0.0008, -height / 2), (width / 2, 0.0008, height / 2), target), region, FRONT)
        paper.data.transform(Matrix.Translation((x, -0.0134, z)) @ Matrix.Rotation(math.radians(turn), 4, "Y"))
        pieces.append(paper)
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


PREFIX = "nd.prop.school."
BUILDERS = {
    f"{PREFIX}shelf_wall": shelf_wall,
    f"{PREFIX}shelf_low": shelf_low,
    f"{PREFIX}table_reading": table,
    f"{PREFIX}counter_library": counter,
    f"{PREFIX}cart_books": cart,
    f"{PREFIX}display_books": display,
    f"{PREFIX}bench_reading": bench,
    f"{PREFIX}stool_step": stool,
    f"{PREFIX}plant_pot": plant,
    f"{PREFIX}laptop": laptop,
    f"{PREFIX}book_open": open_book,
    f"{PREFIX}notices_library": notices,
    f"{PREFIX}books_literature_a": lambda n, t: books_wall(n, t, "literature", 1),
    f"{PREFIX}books_literature_b": lambda n, t: books_wall(n, t, "literature", 2),
    f"{PREFIX}books_language": lambda n, t: books_wall(n, t, "language", 3),
    f"{PREFIX}books_history": lambda n, t: books_low(n, t, "history", 4),
    f"{PREFIX}books_science": lambda n, t: books_low(n, t, "science", 5),
    **{f"{PREFIX}sign_{subject}": lambda n, t, s=subject: sign(n, t, s) for subject in prints.SIGNS},
}

if __name__ == "__main__":
    build_all(BUILDERS)
