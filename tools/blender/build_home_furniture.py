# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the bed, desk, chair, bookshelf and wardrobe. Paint the textures first with home_materials.py.

blender --background --python-exit-code 1 --python tools/blender/build_home_furniture.py [-- <id> ...]

Every piece stands on z = 0 around its center, with its front toward -Y.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import home_materials as shared  # noqa: E402
import nd_build as build  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402


def wood(parts, target, bevel=0.005, material="M_Wood_Light"):
    """Rounded boards. Thin panels get a smaller bevel, or it would eat them up."""
    thin = [p for p in parts if min(p[0]) < 3 * bevel]
    groups = [(p, b) for p, b in (([q for q in parts if q not in thin], bevel), (thin, 0.002)) if p]
    return build.join([boards(p, target, material, b, 2) for p, b in groups], "Boards")


def mirrored(low, high):
    """The same box on the left and the right."""
    return [span(low, high), span((-high[0], *low[1:]), (-low[0], *high[1:]))]


def framed_panel(x0, x1, z0, z1, y, rails, target, stile=0.07, thick=0.02, recess=0.007, material="M_Wood_Light"):
    """A door with boards around recessed panels. rails are the heights of extra cross boards."""
    levels = [(z0, z0 + stile), *((z, z + stile) for z in rails), (z1 - stile, z1)]
    parts = [span((x0, y, z0), (x0 + stile, y + thick, z1)), span((x1 - stile, y, z0), (x1, y + thick, z1))]
    parts += [span((x0 + stile, y, a), (x1 - stile, y + thick, b)) for a, b in levels]
    parts += [span((x0 + stile - 0.004, y + recess, a - 0.004), (x1 - stile + 0.004, y + thick - 0.003, b + 0.004))
              for (_, a), (b, _) in zip(levels, levels[1:])]
    return wood(parts, target, 0.003, material)


def over_edge(distance, half, radius):
    """Follow cloth from the middle of a mattress over its rounded side. Returns (x, drop)."""
    side, distance = math.copysign(1, distance), abs(distance)
    bend = (distance - (half - radius)) / radius
    if bend <= 0:
        return side * distance, 0
    if bend <= math.pi / 2:
        return side * (half - radius + radius * math.sin(bend)), radius * (1 - math.cos(bend))
    return side * half, radius * (1 + bend - math.pi / 2)


def blanket(y0, y1, top, drop, rise, across, along, thickness, target):
    """Cloth that lies on the bed and hangs over both sides."""
    half, radius = 0.495, 0.06
    reach = half - radius + radius * math.pi / 2 + drop
    rows = []
    for j in range(along + 1):
        v = j / along
        y = y0 + (y1 - y0) * v
        row = []
        for i in range(across + 1):
            s = reach * (2 * i / across - 1)
            x, fall = over_edge(s, half, radius)
            flat = max(0, 1 - (abs(s) / half) ** 4)
            puff = rise * flat * (1 - (2 * v - 1) ** 6)
            wave = 0.005 * (math.sin(7 * x + 9 * y) + math.sin(13 * y - 5 * x + 1) * 0.7) * flat
            hang = 0.010 * math.sin(17 * y + (1 if s > 0 else 3)) * min(1, fall / 0.1)
            row.append((x + math.copysign(hang, s) * (1 if fall else 0), y, top + puff + wave - fall))
        rows.append(row)
    return build.sheet("Blanket", rows, thickness, target)


def pillow(center, size, target, steps=(20, 14)):
    """A closed cushion with thin edges."""
    width, depth, height = size
    sides = []
    for sign in (1, -1):
        rows = []
        for j in range(steps[1] + 1):
            v = 2 * j / steps[1] - 1
            row = []
            for i in range(steps[0] + 1):
                u = 2 * i / steps[0] - 1
                thick = max(0, (1 - u ** 4) * (1 - v ** 4)) ** 0.5
                pinch = 1 - 0.06 * (1 - u * u) * v * v, 1 - 0.06 * (1 - v * v) * u * u
                row.append((center[0] + u * width / 2 * pinch[1], center[1] + v * depth / 2 * pinch[0],
                            center[2] + sign * thick * height / 2))
            rows.append(row)
        sides.append(rows)
    mesh = build.bmesh.new()
    for rows, flip in zip(sides, (False, True)):
        grid = [[mesh.verts.new(p) for p in row] for row in rows]
        for low, high in zip(grid, grid[1:]):
            for k in range(len(low) - 1):
                corners = (low[k], low[k + 1], high[k + 1], high[k])
                mesh.faces.new(corners[::-1] if flip else corners)
    build.bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-5)
    return build.add_object("Pillow", mesh, target)


def bed(name, target):
    half, back, front = 0.51, 1.04, -1.04
    frame = mirrored((half - 0.028, front + 0.03, 0.14), (half, back - 0.03, 0.32))
    frame += [span((-half, back - 0.035, 0.10), (half, back, 0.80)),
              span((-half - 0.012, back - 0.05, 0.80), (half + 0.012, back + 0.012, 0.825)),
              span((-half, front, 0.10), (half, front + 0.03, 0.40)),
              span((-half + 0.028, front + 0.03, 0.20), (half - 0.028, back - 0.035, 0.22))]
    for y in (front + 0.004, back - 0.054):
        frame += mirrored((half - 0.054, y, 0), (half - 0.004, y + 0.05, 0.14))
    cloth = dict(scale=shared.PAINT_SCALE)
    mattress = surface(build.boxes("Mattress", [span((-0.478, -0.995, 0.22), (0.478, 0.995, 0.44))], target),
                       "M_Cloth_White", bevel=0.045, segments=3)
    cover = surface(blanket(-0.985, 0.40, 0.447, 0.11, 0.040, 32, 30, 0.022, target), "M_Cloth_Green", **cloth, bevel=0)
    fold = surface(blanket(0.17, 0.47, 0.472, 0.10, 0.030, 32, 8, 0.016, target), "M_Cloth_White", bevel=0)
    head = surface(pillow((0, 0.735, 0.505), (0.62, 0.40, 0.15), target), "M_Cloth_White", bevel=0)
    finish([wood(frame, target, 0.008), mattress, cover, fold, head], f"SM_{name}_LOD0")
    colliders(name, [span((-half, front, 0), (half, back, 0.50)),
                     span((-half, back - 0.05, 0.50), (half, back, 0.825))], target)


def desk(name, target):
    top, inner = 0.72, (0.215, 0.557)
    plates = [span((-0.60, -0.30, top - 0.028), (0.60, 0.30, top))]
    plates += [span((x, -0.262, 0), (x + 0.028, 0.28, top - 0.028)) for x in (-0.585, inner[0] - 0.028, inner[1])]
    plates += [span((-0.557, 0.235, 0.38), (inner[0] - 0.028, 0.253, top - 0.028)),
               span((inner[0], 0.262, 0.07), (inner[1], 0.272, top - 0.028)),
               span((inner[0], -0.250, 0.05), (inner[1], 0.262, 0.068))]
    finish([wood(plates, target, 0.006)], f"SM_{name}_LOD0")

    heights = [(0.072, 0.318), (0.322, 0.503), (0.507, 0.688)]
    for number, (low, high) in enumerate(reversed(heights), 1):
        x0, x1 = inner[0] - 0.024, inner[1] + 0.024
        middle, tray = (x0 + x1) / 2, high - 0.05
        front = wood([span((x0, -0.284, low), (x1, -0.264, high))], target, 0.005)
        box = [span((inner[0] + 0.006, -0.264, low + 0.010), (inner[0] + 0.018, 0.22, tray)),
               span((inner[1] - 0.018, -0.264, low + 0.010), (inner[1] - 0.006, 0.22, tray)),
               span((inner[0] + 0.018, 0.208, low + 0.010), (inner[1] - 0.018, 0.22, tray)),
               span((inner[0] + 0.018, -0.264, low + 0.010), (inner[1] - 0.018, 0.208, low + 0.018))]
        sides = surface(build.boxes("Tray", box, target), "M_Wood_Light", shared.WOOD_SCALE, True)
        handle = boards([((0.11, 0.010, 0.012), (middle, -0.305, high - 0.062)),
                         *(((0.010, 0.020, 0.010), (middle + s * 0.045, -0.292, high - 0.062)) for s in (-1, 1))],
                        target, "M_Metal_Satin", 0.003)
        finish([front, sides, handle], f"SM_{name}_Drawer{number}_LOD0", (middle, -0.264, low))
    colliders(name, [span((-0.60, -0.30, top - 0.028), (0.60, 0.30, top)),
                     span((-0.585, -0.262, 0), (-0.557, 0.28, top - 0.028)),
                     span((inner[0] - 0.028, -0.284, 0), (inner[1] + 0.028, 0.28, top - 0.028))], target)


def chair(name, target):
    seat = 0.405
    side = [(0.148, 0), (0.182, 0), (0.180, seat), (0.236, 0.83), (0.208, 0.83), (0.144, seat)]
    pieces = [surface(build.prism("Leg", side, *x, target), "M_Wood_Light", shared.WOOD_SCALE, True, 0.006)
              for x in ((-0.196, -0.162), (0.162, 0.196))]
    for x in (-0.179, 0.179):
        leg = build.boxes("Leg", [((0.034, 0.034, seat - 0.026), (x, -0.165, (seat - 0.026) / 2))], target)
        for vertex in leg.data.vertices:
            if vertex.co.z < 0.1:  # Slimmer feet look lighter.
                vertex.co.x = x + (vertex.co.x - x) * 0.72
                vertex.co.y = -0.165 + (vertex.co.y + 0.165) * 0.72
        pieces.append(surface(leg, "M_Wood_Light", shared.WOOD_SCALE, True, 0.006))
    rails = [span((-0.20, -0.20, seat - 0.026), (0.20, 0.146, seat)),
             span((-0.162, -0.174, seat - 0.075), (0.162, -0.156, seat - 0.026)),
             span((-0.162, 0.154, seat - 0.075), (0.162, 0.172, seat - 0.026))]
    for x in (-0.188, 0.170):
        rails += [span((x, -0.148, seat - 0.075), (x + 0.018, 0.146, seat - 0.026)),
                  span((x, -0.150, 0.16), (x + 0.018, 0.154, 0.182))]
    pieces.append(wood(rails, target, 0.006))
    for low, high, y in ((0.56, 0.615, 0.186), (0.70, 0.80, 0.208)):  # Curved to fit a back.
        steps = [k / 8 * 2 - 1 for k in range(9)]
        front = [(u * 0.166, y + 0.024 * (1 - u * u)) for u in steps]
        outline = front + [(x, depth + 0.018) for x, depth in reversed(front)]
        pieces.append(surface(build.prism("Slat", outline, low, high, target, "z"), "M_Wood_Light",
                              shared.WOOD_SCALE, True, 0.006))
    pieces.append(surface(build.boxes("Cushion", [span((-0.182, -0.186, seat), (0.182, 0.138, seat + 0.030))], target),
                          "M_Cloth_Green", shared.PAINT_SCALE, bevel=0.013, segments=3))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-0.20, -0.20, 0), (0.20, 0.18, seat + 0.03)),
                     span((-0.20, 0.15, seat + 0.03), (0.20, 0.24, 0.83))], target)


def bookshelf(name, target):
    half, depth, top, thick = 0.40, 0.145, 1.76, 0.022
    parts = mirrored((half - thick, -depth, 0), (half, depth, top - thick))
    parts += [span((-half, -depth, top - thick), (half, depth, top)),
              span((-half + thick, -depth + 0.02, 0), (half - thick, -depth + 0.04, 0.06)),
              span((-half + thick, depth - 0.014, 0.06), (half - thick, depth - 0.004, top - thick))]
    gap = (top - thick - 0.06) / 5
    parts += [span((-half + thick, -depth + 0.006, 0.06 + k * gap), (half - thick, depth - 0.014, 0.06 + thick + k * gap))
              for k in range(5)]
    finish([wood(parts, target)], f"SM_{name}_LOD0")
    colliders(name, [span((-half, -depth, 0), (half, depth, top))], target)


def wardrobe(name, target):
    half, front, back, top, thick = 0.50, -0.268, 0.29, 1.90, 0.024
    parts = mirrored((half - thick, front, 0), (half, back, top - thick))
    parts += [span((-half - 0.012, front - 0.034, top - thick), (half + 0.012, back, top)),
              span((-half + thick, front + 0.015, 0), (half - thick, front + 0.035, 0.07)),
              span((-half + thick, front, 0.07), (half - thick, back - 0.012, 0.07 + thick)),
              span((-half + thick, back - 0.012, 0.07), (half - thick, back - 0.002, top - thick)),
              span((-half + thick, front + 0.03, 1.60), (half - thick, back - 0.012, 1.60 + 0.02))]
    rail = surface(build.lathe("Rail", [(0.0125, 0), (0.0125, 2 * (half - thick))], target, (-half + thick, 0.01, 1.52),
                               (1, 0, 0), 14), "M_Metal_Satin", bevel=0)
    finish([wood(parts, target), rail], f"SM_{name}_LOD0")
    for part, sign in (("DoorLeft", -1), ("DoorRight", 1)):
        x0, x1 = sorted((sign * (half - 0.002), sign * 0.002))
        door = framed_panel(x0, x1, 0.075, top - thick - 0.004, front - 0.022, [0.62], target)
        knob = surface(build.lathe("Knob", [(0.011, 0), (0.008, 0.008), (0.008, 0.014), (0.016, 0.020), (0.017, 0.026),
                                            (0.012, 0.031)], target, (sign * 0.037, front - 0.022, 1.02), (0, -1, 0), 18),
                       "M_Metal_Satin", bevel=0)
        finish([door, knob], f"SM_{name}_{part}_LOD0", (sign * (half - 0.002), front - 0.002, 0.075))
    colliders(name, [span((-half, front - 0.022, 0), (half, back, top))], target)


BUILDERS = {
    "nd.prop.home.bed_single": bed,
    "nd.prop.home.desk_study": desk,
    "nd.prop.home.chair_study": chair,
    "nd.prop.home.bookshelf_tall": bookshelf,
    "nd.prop.home.wardrobe_double": wardrobe,
}

if __name__ == "__main__":
    build_all(BUILDERS)
