# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the furniture, tools and works of the calligraphy club.
Paint the textures first with school_materials.py, home_materials.py and calligraphy_print.py.

blender --background --python-exit-code 1 --python tools/blender/build_calligraphy_kit.py [-- <id> ...]

- Things that stand or lie have their pivot on the surface below them. Racks and shelves for a wall have their back at y = 0.
- Things on a wall have their pivot on the wall. Scrolls have it at the nail, and the others at their middle.
- Whoever writes sits toward -Y.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Matrix  # noqa: E402

import calligraphy_print as prints  # noqa: E402
import nd_build as build  # noqa: E402
from build_home_furniture import mirrored, wood  # noqa: E402
from build_kitchen_props import bounds_collider, moved  # noqa: E402
from build_school_furniture import tube  # noqa: E402
from build_small_props import FRONT, UP, block, rod  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402

METAL, WOOD, PALE, FELT = "M_Metal_Aluminum", "M_Wood_Light", "M_Wood_Pale", "M_Fabric_Navy"
MAT_HIGH, DESK_TOP = 0.030, 0.33
SHEET = (0.243, 0.334)  # Calligraphy paper, called hanshi
SHELF_TOP = 1.05


def turned(profile, region, target, origin=(0, 0, 0), direction=(0, 0, 1), sides=12):
    obj = build.lathe("Turned", profile, target, origin, direction, sides)
    build.soften(obj, 0)
    prints.project(obj, region)
    return obj


def slab(low, high, region, target, view=None, other="white", bevel=0.0):
    obj = block(low, high, target)
    build.soften(obj, bevel, 1)
    prints.project(obj, region, view, other)
    return obj


# Furniture

def tatami(name, target):
    """Two mats side by side. They are so flat that people walk onto them without a step."""
    straw, cloth = [], []
    for y in (-0.90, 0.0):
        straw.append(span((-0.898, y + 0.030, 0), (0.898, y + 0.870, MAT_HIGH)))
        cloth += [span((-0.898, y + low, 0), (0.898, y + low + 0.028, MAT_HIGH + 0.001)) for low in (0.002, 0.870)]
    mats = surface(build.boxes("Mats", straw, target), "M_Tatami", prints.TATAMI_SCALE, True, 0.002, 1)
    finish([mats, boards(cloth, target, "M_Paint_Green", 0.002)], f"SM_{name}_LOD0")
    colliders(name, [span((-0.90, -0.90, 0), (0.90, 0.90, MAT_HIGH))], target)


def desk(name, target):
    half_x, half_y, top = 0.45, 0.20, DESK_TOP
    parts = [span((-half_x, -half_y, top - 0.024), (half_x, half_y, top)), *mirrored((half_x - 0.075, -half_y + 0.03, 0.022), (half_x - 0.053, half_y - 0.03, top - 0.023)),
             *mirrored((half_x - 0.085, -half_y + 0.01, 0), (half_x - 0.043, half_y - 0.01, 0.024)),
             span((-half_x + 0.074, half_y - 0.075, 0.13), (half_x - 0.074, half_y - 0.055, 0.19))]
    finish([wood(parts, target, 0.005, WOOD)], f"SM_{name}_LOD0")
    colliders(name, [span((-half_x, -half_y, 0), (half_x, half_y, top))], target)


def cushion(name, target):
    """A floor cushion. Its collider is nearly flat, because people step on it."""
    steps, half = 10, 0.275
    mesh = build.bmesh.new()

    def point(i, k):
        u, v = 2 * i / steps - 1, 2 * k / steps - 1
        pull = 1 - 0.035 * (1 - u * u) * v * v, 1 - 0.035 * (1 - v * v) * u * u  # The sides curve in between the corners.
        rise = math.sqrt(max(0, (1 - u ** 4) * (1 - v ** 4))) * (1 - 0.22 * math.exp(-14 * (u * u + v * v)))
        return half * u * pull[1], half * v * pull[0], 0.014 + 0.052 * rise

    grid = [[mesh.verts.new(point(i, k)) for k in range(steps + 1)] for i in range(steps + 1)]
    for i in range(steps):
        for k in range(steps):
            mesh.faces.new((grid[i][k], grid[i + 1][k], grid[i + 1][k + 1], grid[i][k + 1]))
    edge = [grid[i][0] for i in range(steps)] + [grid[-1][k] for k in range(steps)] + [grid[i][-1] for i in range(steps, 0, -1)] + [grid[0][k] for k in range(steps, 0, -1)]
    below = [mesh.verts.new((v.co.x * 0.97, v.co.y * 0.97, 0)) for v in edge]
    for k in range(len(edge)):
        n = (k + 1) % len(edge)
        mesh.faces.new((edge[k], below[k], below[n], edge[n]))
    mesh.faces.new(below)
    build.bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces)
    finish([surface(build.add_object("Cushion", mesh, target), "M_Accent_Wine", bevel=0)], f"SM_{name}_LOD0")
    colliders(name, [span((-0.27, -0.27, 0), (0.27, 0.27, 0.012))], target)


def shelf(name, target):
    """An open shelf with paper, ink and felt for the whole club."""
    half, deep, top, thick = 0.75, 0.36, SHELF_TOP, 0.022
    levels = (0.06, 0.40, 0.72)
    parts = [span((-half - 0.008, -deep - 0.008, top - 0.026), (half + 0.008, 0, top)), span((-half + thick, -0.012, 0.06), (half - thick, -0.002, top - 0.026)),
             *mirrored((half - thick, -deep, 0), (half, 0, top - 0.026)), span((-0.011, -deep + 0.004, levels[0] + thick), (0.011, -0.012, levels[1])),
             span((-half + thick, -deep + 0.03, 0), (half - thick, -deep + 0.05, 0.06))]
    parts += [span((-half + thick, -deep + 0.002, z), (half - thick, -0.012, z + thick)) for z in levels]
    low, mid, high = (z + thick for z in levels)
    pieces = [wood(parts, target, 0.004, PALE)]
    for x, z, count in ((-0.56, mid, 5), (-0.27, mid, 3), (0.04, mid, 4)):  # Packs of paper
        for k in range(count):
            shift = 0.004 * math.sin(k * 2.1 + x * 9)
            pieces.append(slab((x - 0.122 + shift, -deep + 0.012, z + 0.034 * k), (x + 0.122 + shift, -0.016, z + 0.034 * k + 0.031), "sheet_blank", target, bevel=0.002))
            pieces.append(slab((x - 0.06 + shift, -deep + 0.0095, z + 0.034 * k + 0.006), (x + 0.03 + shift, -deep + 0.0135, z + 0.034 * k + 0.026), "label_paper", target, FRONT, "blue"))
    for row, count in ((0, 6), (1, 5), (2, 4)):  # Rolls of long paper
        for k in range(count):
            x, z = -0.68 + 0.037 * row + 0.074 * k + 0.036, low + 0.036 + 0.063 * row
            pieces.append(turned([(0.020, 0.006), (0.034, 0), (0.034, 0.315), (0.020, 0.309)], "sheet_blank", target, (x, -deep + 0.012, z), (0, 1, 0), 10))
    for k, color in enumerate(("red", "blue", "green")):  # Boxes for brushes
        pieces.append(slab((0.05 + 0.21 * k, -deep + 0.02, low), (0.24 + 0.21 * k, -0.05, low + 0.17), color, target, bevel=0.003))
        pieces.append(slab((0.045 + 0.21 * k, -deep + 0.015, low + 0.165), (0.245 + 0.21 * k, -0.045, low + 0.20), "white", target, bevel=0.003))
    for k in range(5):
        pieces += bottle(target, (0.28 + 0.088 * k, -deep + 0.07, mid))
    felt = [span((-0.66 + 0.003 * (k % 2), -deep + 0.03, high + 0.014 * k), (-0.30, -0.05, high + 0.014 * k + 0.012)) for k in range(7)]
    pieces.append(boards(felt, target, FELT, 0.003))
    for k in range(4):  # Inkstones, one on the other
        pieces.append(slab((-0.20, -deep + 0.05, high + 0.024 * k), (-0.10, -deep + 0.21, high + 0.024 * k + 0.022), "stone", target, bevel=0.003))
    for x in (0.05, 0.38):
        pieces.append(slab((x, -deep + 0.03, high), (x + 0.28, -0.05, high + 0.15), "bamboo", target, bevel=0.003))
        pieces.append(slab((x - 0.004, -deep + 0.026, high + 0.145), (x + 0.284, -0.046, high + 0.175), "brown", target, bevel=0.003))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-half, -deep, 0), (half, 0, top))], target)


def rack_drying(name, target):
    """Wet works dry on a rack with many wire shelves."""
    half, deep, high = 0.30, 0.42, 1.30
    frame = [span((x - 0.009, y - 0.009, 0.0), (x + 0.009, y + 0.009, high)) for x in (-half, half) for y in (-deep, -0.02)]
    frame += [span((-half + 0.009, y - 0.007, z), (half - 0.009, y + 0.007, z + 0.014)) for y in (-deep, -0.02) for z in (0.06, high - 0.02)]
    wires = []
    for k in range(11):
        z = 0.16 + 0.10 * k
        wires += [span((-half + 0.009, y - 0.002, z), (half - 0.009, y + 0.002, z + 0.004)) for y in (-0.40, -0.28, -0.16, -0.04)]
        wires += [span((x - 0.003, -deep + 0.009, z - 0.006), (x + 0.003, -0.029, z - 0.0005)) for x in (-half, half)]
    sheets, letters = [], prints.NATURE + prints.DREAMS
    for k in range(11):
        for n, x in enumerate((-0.140, 0.140)):
            if (k * 2 + n) % 5 != 3:  # Some places are free.
                z, shift = 0.1645 + 0.10 * k, 0.006 * math.sin(k * 1.9 + n)
                sheets.append(slab((x - SHEET[0] / 2 + shift, -0.385, z), (x + SHEET[0] / 2 + shift, -0.385 + SHEET[1], z + 0.001), letters[(k * 3 + n * 5) % 10], target))
    finish([boards(frame, target, METAL, 0.002), boards(wires, target, METAL, 0), *sheets], f"SM_{name}_LOD0")
    colliders(name, [span((-half - 0.01, -deep - 0.01, 0), (half + 0.01, 0, high))], target)


# Tools

def bottle(target, origin=(0, 0, 0)):
    """A bottle of ready-made ink."""
    pieces = [slab((-0.030, -0.021, 0), (0.030, 0.021, 0.115), "ink", target, bevel=0.006), slab((-0.022, -0.0225, 0.018), (0.022, -0.0195, 0.091), "label_ink", target, FRONT, "gold"),
              turned([(0.014, 0.113), (0.011, 0.128)], "ink", target), turned([(0.014, 0.127), (0.013, 0.152)], "red", target)]
    return [moved(p, origin) for p in pieces]


def ink_bottle(name, target):
    finish(bottle(target), f"SM_{name}_LOD0")
    bounds_collider(name, target)


def brush_parts(target, origin, direction, length, thick, wet=True):
    """A brush from the end of its handle to its tip."""
    hair = thick * 4.5
    return [turned([(thick * 0.55, 0), (thick * 0.7, 0.003), (thick * 0.7, length)], "bamboo", target, origin, direction, 8),
            turned([(thick * 0.72, length - 0.002), (thick, length + 0.004), (thick, length + 0.014)], "brown", target, origin, direction, 10),
            turned([(thick * 0.92, length + 0.013), (thick * 1.12, length + 0.013 + hair * 0.35)], "bristle", target, origin, direction, 10),
            turned([(thick * 1.13, length + 0.0125 + hair * 0.35), (thick * 0.75, length + 0.013 + hair * 0.72), (thick * 0.08, length + 0.013 + hair)],
                   "ink" if wet else "bristle", target, origin, direction, 10)]


def brush(name, target):
    """A brush on its rest. The tip points away from the writer and does not touch the desk."""
    rest = [slab((-0.030, 0.050, 0), (0.030, 0.064, 0.010), "blue", target, bevel=0.002)]
    rest += [slab((x - 0.008, 0.050, 0.009), (x + 0.008, 0.064, 0.020), "blue", target, bevel=0.002) for x in (-0.022, 0.022)]
    pieces = brush_parts(target, (0, -0.125, 0.0045), (0, 1, 0.056), 0.19, 0.0062)
    finish([*rest, *pieces], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def brush_large(name, target):
    """A thick brush across a bowl of ink, for large works."""
    bowl = [turned([(0.045, 0), (0.050, 0.006), (0.082, 0.048), (0.086, 0.060), (0.080, 0.060), (0.070, 0.040)], "blue", target, sides=18),
            turned([(0.070, 0.040), (0.072, 0.044)], "ink", target, sides=16)]
    finish([*bowl, *brush_parts(target, (0.235, 0.0, 0.082), (-1, 0, -0.045), 0.25, 0.016)], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def inkstone(name, target):
    """An inkstone with a little ink, a stick of ink and a small water jar."""
    half_x, half_y, rim = 0.038, 0.066, 0.006
    pieces = [slab((-half_x, -half_y, 0), (half_x, half_y, 0.012), "stone", target, bevel=0.002)]
    pieces += [slab(low, high, "stone", target) for low, high in (((-half_x, -half_y, 0.011), (-half_x + rim, half_y, 0.020)), ((half_x - rim, -half_y, 0.011), (half_x, half_y, 0.020)),
                                                                  ((-half_x + rim, -half_y, 0.011), (half_x - rim, -half_y + rim, 0.020)), ((-half_x + rim, half_y - rim, 0.011), (half_x - rim, half_y, 0.020)))]
    pieces.append(slab((-half_x + rim, 0.015, 0.0115), (half_x - rim, half_y - rim, 0.0165), "ink", target))
    pieces.append(moved(slab((-0.009, -0.032, 0), (0.009, 0.016, 0.009), "ink", target, bevel=0.0015), (0.062, -0.020, 0), 6))
    pieces.append(moved(slab((-0.0092, 0.016, -0.0), (0.0092, 0.032, 0.0092), "gold", target, bevel=0.0015), (0.062, -0.020, 0), 6))
    pieces.append(turned([(0.014, 0), (0.020, 0.010), (0.018, 0.020), (0.008, 0.026), (0.008, 0.030)], "blue", target, (0.064, 0.044, 0), sides=14))
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def sheet_on_felt(name, target, region):
    """Felt, a sheet of paper and a paperweight."""
    felt = boards([span((-0.145, -0.185, 0), (0.145, 0.185, 0.003))], target, FELT, 0.0008)
    paper = slab((-SHEET[0] / 2, -SHEET[1] / 2, 0.003), (SHEET[0] / 2, SHEET[1] / 2, 0.0038), region, target, UP)
    weight = slab((-0.090, 0.140, 0.0038), (0.090, 0.156, 0.0138), "steel", target, bevel=0.002)
    finish([felt, paper, weight], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def paper_large(name, target):
    half_x, half_y = 0.620, 0.155
    felt = boards([span((-half_x - 0.05, -half_y - 0.05, 0), (half_x + 0.05, half_y + 0.05, 0.003))], target, FELT, 0.0008)
    paper = slab((-half_x, -half_y, 0.003), (half_x, half_y, 0.0038), "large", target)
    weights = [slab((x - 0.011, -0.095, 0.0038), (x + 0.011, 0.095, 0.0188), "steel", target, bevel=0.002) for x in (-half_x + 0.03, half_x - 0.03)]
    finish([felt, paper, *weights], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def rack_brushes(name, target):
    half, high = 0.19, 0.34
    parts = [span((-half, -0.065, 0), (half, 0.065, 0.016)), *mirrored((half - 0.028, -0.011, 0.015), (half - 0.010, 0.011, high - 0.016)),
             span((-half - 0.012, -0.013, high - 0.018), (half + 0.012, 0.013, high))]
    pieces = [wood(parts, target, 0.003, WOOD)]
    for k, (length, thick) in enumerate(((0.15, 0.0045), (0.16, 0.006), (0.17, 0.008), (0.17, 0.010), (0.15, 0.007), (0.16, 0.005))):
        x = -0.125 + 0.050 * k
        pieces.append(slab((x - 0.002, -0.022, high - 0.012), (x + 0.002, -0.012, high - 0.008), "brown", target))
        pieces.append(slab((x - 0.001, -0.021, high - 0.034), (x + 0.001, -0.019, high - 0.010), "wine", target))
        pieces += brush_parts(target, (x, -0.020, high - 0.033), (0, 0, -1), length, thick, k % 2 == 1)
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


# Works and signs

def scroll(name, target, region):
    """A hanging scroll. The nail is at the origin."""
    drop, high, half = 0.10, 1.38, 0.215
    cloth = boards([span((-half, -0.0125, -drop - high), (half, -0.0105, -drop))], target, "M_Cloth_Green", 0)
    paper = slab((-0.163, -0.0140, -drop - 1.20), (0.163, -0.0127, -drop - 0.215), region, target)
    rods = [rod((-half - 0.005, -0.012, -drop), (half + 0.005, -0.012, -drop), 0.008, target, WOOD, 10),
            rod((-half - 0.025, -0.016, -drop - high), (half + 0.025, -0.016, -drop - high), 0.015, target, WOOD, 12)]
    cord = [rod((s * 0.10, -0.012, -drop + 0.006), (0, -0.006, 0), 0.0022, target, WOOD, 5) for s in (-1, 1)]
    nail = rod((0, 0, 0), (0, -0.014, 0.002), 0.004, target, WOOD, 6)
    finish([cloth, paper, *rods, *cord, nail], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def banner(name, target):
    half_x, half_z = 0.945, 0.470
    paper = slab((-half_x, -0.0090, -half_z), (half_x, -0.0076, half_z), "banner", target)
    bars = wood([span((-half_x - 0.03, -0.022, s * half_z - 0.014), (half_x + 0.03, 0, s * half_z + 0.014)) for s in (-1, 1)], target, 0.004, WOOD)
    finish([paper, bars], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def works(name, target, letters):
    """A row of finished works on green cloth, so that the paper stands out from a white wall."""
    pieces = [wood([span((-0.78, -0.012, s * 0.205 - 0.010), (0.78, 0, s * 0.205 + 0.010)) for s in (-1, 1)], target, 0.002, WOOD),
              boards([span((-0.765, -0.0022, -0.200), (0.765, -0.0006, 0.200))], target, "M_Cloth_Green", 0)]
    for k, letter in enumerate(letters):
        sheet = slab((-SHEET[0] / 2, -0.0035, -SHEET[1] / 2), (SHEET[0] / 2, -0.0025, SHEET[1] / 2), letter, target)
        pieces.append(moved(sheet, (-0.60 + 0.30 * k, 0, 0)))
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def sign(name, target):
    finish([slab((-0.098, -0.026, -0.352), (0.098, 0, 0.352), "sign", target, FRONT, "bamboo")], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def notices(name, target):
    pieces = []
    for region, x, z, turn in (("strokes", -0.56, 0.0, -0.5), ("posture", 0.0, 0.03, 0.4), ("club", 0.55, -0.01, -0.6)):
        width, height = (0.98 * v / prints.FAR_SCALE for v in prints.TOOL_REGIONS[region][2:])
        paper = slab((-width / 2, -0.0008, -height / 2), (width / 2, 0.0008, height / 2), region, target, FRONT)
        paper.data.transform(Matrix.Translation((x, -0.0134, z)) @ Matrix.Rotation(math.radians(turn), 4, "Y"))
        pieces.append(paper)
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


PREFIX = "nd.prop.school."
BUILDERS = {
    f"{PREFIX}tatami_mat": tatami,
    f"{PREFIX}desk_low": desk,
    f"{PREFIX}cushion_floor": cushion,
    f"{PREFIX}shelf_calligraphy": shelf,
    f"{PREFIX}rack_drying": rack_drying,
    f"{PREFIX}rack_brushes": rack_brushes,
    f"{PREFIX}brush_calligraphy": brush,
    f"{PREFIX}brush_large": brush_large,
    f"{PREFIX}inkstone": inkstone,
    f"{PREFIX}ink_bottle": ink_bottle,
    f"{PREFIX}paper_ei": lambda n, t: sheet_on_felt(n, t, "sheet_ei"),
    f"{PREFIX}paper_hana": lambda n, t: sheet_on_felt(n, t, "sheet_hana"),
    f"{PREFIX}paper_blank": lambda n, t: sheet_on_felt(n, t, "sheet_blank"),
    f"{PREFIX}paper_large": paper_large,
    f"{PREFIX}scroll_once": lambda n, t: scroll(n, t, "once"),
    f"{PREFIX}scroll_progress": lambda n, t: scroll(n, t, "progress"),
    f"{PREFIX}banner_club": banner,
    f"{PREFIX}works_nature": lambda n, t: works(n, t, prints.NATURE),
    f"{PREFIX}works_dreams": lambda n, t: works(n, t, prints.DREAMS),
    f"{PREFIX}sign_club": sign,
    f"{PREFIX}notices_club": notices,
}

if __name__ == "__main__":
    build_all(BUILDERS)
