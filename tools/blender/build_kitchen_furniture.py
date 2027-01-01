# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the kitchen units, hood, fridge, dish cupboard, dining table and lamp.
Paint the textures first with home_materials.py.

blender --background --python-exit-code 1 --python tools/blender/build_kitchen_furniture.py [-- <id> ...]

- Units that stand against a wall have their back at y = 0 and their front toward -Y.
- The hood uses the same position as the stove below it.
- The pivot of the lamp is on the ceiling.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Matrix, Vector  # noqa: E402

import nd_build as build  # noqa: E402
from build_home_furniture import framed_panel, mirrored, wood  # noqa: E402
from build_school_furniture import tube  # noqa: E402
from build_small_props import FRONT, rod, turned  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402

METAL, PAINT, WHITE, DARK = "M_Metal_Aluminum", "M_Paint_Sage", "M_Ceramic_White", "M_Ink_Dark"
TOP, DEPTH, THICK = 0.85, 0.65, 0.03  # The worktop
FACE, LOW, HIGH = -0.60, 0.09, 0.812  # Front of the cabinets, and the heights between which their doors fit
TRIVET = 0.886  # Pots stand at this height.
BURNERS = (-0.145, 0.145)


def bar(x, z, width, y, target):
    """A straight handle in front of a door at y."""
    return boards([span((x - width / 2, y - 0.030, z - 0.006), (x + width / 2, y - 0.020, z + 0.006)),
                   *(span((x + s * (width / 2 - 0.015) - 0.005, y - 0.022, z - 0.005),
                          (x + s * (width / 2 - 0.015) + 0.005, y, z + 0.005)) for s in (-1, 1))], target, METAL, 0.002)


def cabinet_door(name, part, x0, x1, z0, z1, hinge, target):
    """hinge is -1 for the left side and 1 for the right."""
    x0, x1 = x0 + 0.002, x1 - 0.002
    door = framed_panel(x0, x1, z0, z1, FACE - 0.020, [], target, stile=0.055, material=PAINT)
    finish([door, bar(x0 + 0.09 if hinge > 0 else x1 - 0.09, z1 - 0.045, 0.11, FACE - 0.020, target)],
           f"SM_{name}_{part}_LOD0", (x1 if hinge > 0 else x0, FACE, z0))


def carcass(half, walls, target):
    """Sides, floor, back and plinth. walls are the middles of extra upright boards."""
    parts = mirrored((half - 0.018, FACE, 0.0), (half, -0.002, TOP - THICK))
    parts += [span((x - 0.009, FACE, 0.09), (x + 0.009, -0.014, TOP - THICK)) for x in walls]
    parts += [span((-half + 0.018, FACE, 0.072), (half - 0.018, -0.014, 0.09)),
              span((-half + 0.018, -0.014, 0.072), (half - 0.018, -0.004, TOP - THICK)),
              span((-half + 0.018, FACE + 0.05, 0), (half - 0.018, FACE + 0.066, 0.072))]
    return boards(parts, target, "M_Wood_Light", 0.002)


def worktop(half, hole, target):
    """A slab, if needed with an opening for the sink: left, right, front and back."""
    xs, ys, holes = [-half, half], [0, DEPTH], []
    if hole:
        left, right, front, back = hole
        xs, ys, holes = [-half, left, right, half], [0, front + DEPTH, back + DEPTH, DEPTH], [(1, 1)]
    slab = build.wall("Top", xs, ys, holes, THICK, target)
    slab.data.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, -DEPTH), (0, -1, 0, TOP), (0, 0, 0, 1))))
    return surface(slab, WHITE, bevel=0.006, segments=2)


def tiles(half, top, target):
    return surface(build.boxes("Tiles", [span((-half, -0.010, TOP - 0.002), (half, 0, top))], target), "M_Tile_Cream", bevel=0.002,
                   segments=1)


def counter_sink(name, target):
    half, hole = 0.90, (-0.32, 0.32, -0.53, -0.14)
    left, right, front, back = hole
    basin = [span((left - 0.012, front - 0.012, 0.655), (left, back + 0.012, 0.822)),
             span((right, front - 0.012, 0.655), (right + 0.012, back + 0.012, 0.822)),
             span((left, front - 0.012, 0.655), (right, front, 0.822)), span((left, back, 0.655), (right, back + 0.012, 0.822)),
             span((left, front, 0.655), (right, back, 0.667))]
    edge = 0.016
    rim = [span((left - edge, front - edge, TOP - 0.004), (left, back + edge, TOP + 0.003)),
           span((right, front - edge, TOP - 0.004), (right + edge, back + edge, TOP + 0.003)),
           span((left, front - edge, TOP - 0.004), (right, front, TOP + 0.003)),
           span((left, back, TOP - 0.004), (right, back + edge, TOP + 0.003))]
    middle = (front + back) / 2
    pieces = [carcass(half, (-0.45, 0.45), target), worktop(half, hole, target), tiles(half, 0.922, target),
              boards(basin + rim, target, METAL, 0.002),
              turned([(0.040, 0.664), (0.040, 0.670), (0.030, 0.670), (0.026, 0.668)], target, DARK, (0, middle, 0)),
              turned([(0.026, TOP - 0.002), (0.026, TOP + 0.010), (0.017, TOP + 0.016), (0.017, TOP + 0.075)], target, METAL,
                     (0, -0.092, 0)),
              tube([(0, -0.092, TOP + 0.07), (0, -0.092, TOP + 0.26), (0, -0.285, TOP + 0.26), (0, -0.285, TOP + 0.185)],
                   target, 0.011, 0.07, 10)]
    finish(pieces, f"SM_{name}_LOD0")
    lever = [turned([(0.014, 0.014), (0.014, 0.034), (0.010, 0.038)], target, METAL, (0, -0.092, TOP + 0.045), (1, 0, 0)),
             boards([span((0.030, -0.140, TOP + 0.040), (0.038, -0.086, TOP + 0.050))], target, METAL, 0.002)]
    finish(lever, f"SM_{name}_Lever_LOD0", (0.014, -0.092, TOP + 0.045))

    cabinet_door(name, "DoorLeft", -0.45, 0, LOW, HIGH, -1, target)
    cabinet_door(name, "DoorRight", 0, 0.45, LOW, HIGH, 1, target)
    cabinet_door(name, "DoorSide", 0.45, 0.898, LOW, HIGH, 1, target)
    levels = (LOW, 0.390, 0.632, HIGH)
    for number, (low, high) in enumerate(reversed(list(zip(levels, levels[1:]))), 1):
        high -= 0.004 if high < HIGH else 0
        x0, x1, inner = -0.898, -0.452, (-0.876, -0.465)
        plate = boards([span((x0, FACE - 0.020, low), (x1, FACE, high))], target, PAINT, 0.004, 2)
        box = [span((inner[0], FACE, low + 0.012), (inner[0] + 0.012, -0.06, high - 0.05)),
               span((inner[1] - 0.012, FACE, low + 0.012), (inner[1], -0.06, high - 0.05)),
               span((inner[0] + 0.012, -0.072, low + 0.012), (inner[1] - 0.012, -0.06, high - 0.05)),
               span((inner[0] + 0.012, FACE, low + 0.012), (inner[1] - 0.012, -0.072, low + 0.020))]
        finish([plate, wood(box, target, 0.001), bar((x0 + x1) / 2, high - 0.045, 0.16, FACE - 0.020, target)],
               f"SM_{name}_Drawer{number}_LOD0", ((x0 + x1) / 2, FACE, low))
    colliders(name, [span((-half, -DEPTH, 0), (half, 0, TOP))], target)


def counter_stove(name, target):
    half, split = 0.45, 0.615
    body = [carcass(half, (), target), worktop(half, None, target), tiles(half, 1.60, target)]
    shelf = wood([span((-half + 0.018, FACE, split - 0.014), (half - 0.018, -0.014, split))], target, 0.002)
    sides = boards(mirrored((0.302, FACE - 0.020, split + 0.003), (0.448, FACE, HIGH)), target, PAINT, 0.004, 2)
    hob = boards([span((-0.295, -0.585, TOP - 0.002), (0.295, -0.095, TOP + 0.007))], target, DARK, 0.004, 2)
    front = boards([span((-0.298, FACE - 0.022, split + 0.003), (0.298, FACE, HIGH))], target, METAL, 0.004, 2)
    grill = boards([span((-0.15, FACE - 0.026, split + 0.022), (0.15, FACE - 0.020, 0.760))], target, DARK, 0.002)
    pieces = [*body, shelf, sides, hob, front, grill, bar(0, 0.782, 0.26, FACE - 0.022, target)]
    for x in BURNERS:
        y = -0.345
        pieces.append(turned([(0.048, TOP + 0.005), (0.048, TOP + 0.014), (0.036, TOP + 0.022), (0.010, TOP + 0.022)], target, METAL,
                             (x, y, 0), sides=20))
        pieces.append(turned([(0.096, TOP + 0.006), (0.096, TOP + 0.011), (0.086, TOP + 0.011), (0.086, TOP + 0.006)], target,
                             METAL, (x, y, 0), sides=28))
        arms = [span((x + 0.050, y - 0.004, TOP + 0.010), (x + 0.105, y + 0.004, TRIVET)),
                span((x - 0.105, y - 0.004, TOP + 0.010), (x - 0.050, y + 0.004, TRIVET)),
                span((x - 0.004, y + 0.050, TOP + 0.010), (x + 0.004, y + 0.105, TRIVET)),
                span((x - 0.004, y - 0.105, TOP + 0.010), (x + 0.004, y - 0.050, TRIVET))]
        pieces.append(boards(arms, target, DARK, 0.0015))
    finish(pieces, f"SM_{name}_LOD0")
    for part, x in (("KnobLeft", -0.225), ("KnobRight", 0.225)):
        at = (x, FACE - 0.022, 0.712)
        knob = turned([(0.027, -0.001), (0.027, 0.006), (0.021, 0.009), (0.019, 0.026), (0.016, 0.029)], target, DARK, at, FRONT, 20)
        mark = boards([span((x - 0.0018, at[1] - 0.0305, at[2] + 0.002), (x + 0.0018, at[1] - 0.0280, at[2] + 0.015))], target, WHITE, 0)
        finish([knob, mark], f"SM_{name}_{part}_LOD0", at)
    cabinet_door(name, "DoorLeft", -0.448, 0, LOW, split - 0.003, -1, target)
    cabinet_door(name, "DoorRight", 0, 0.448, LOW, split - 0.003, 1, target)
    colliders(name, [span((-half, -DEPTH, 0), (half, 0, TOP + 0.007)), span((-half, -0.010, TOP + 0.007), (half, 0, 1.60))], target)


def hood(name, target):
    half, low = 0.448, 1.60
    outline = [(0, low), (-0.60, low), (-0.60, low + 0.055), (-0.34, low + 0.27), (-0.34, 2.40), (0, 2.40)]
    pieces = [surface(build.prism("Hood", outline, -half, half, target), WHITE, bevel=0.008),
              boards([span((-0.37, -0.52, low - 0.006), (0.37, -0.10, low + 0.002))], target, DARK, 0.002),
              boards([span((-0.37, -0.315, low - 0.010), (0.37, -0.305, low - 0.004)),
                      span((-half + 0.004, -0.607, low + 0.006), (half - 0.004, -0.598, low + 0.016))], target, METAL, 0.002),
              boards([span((x - 0.011, -0.605, low + 0.027), (x + 0.011, -0.598, low + 0.041)) for x in (0.31, 0.35, 0.39)], target,
                     METAL, 0.002)]
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-half, -0.60, low), (half, 0, 2.40))], target)


def fridge(name, target):
    half, front, back, top, split = 0.30, -0.585, -0.03, 1.70, 1.215
    wall = 0.035
    shell = mirrored((half - wall, front, 0.045), (half, back, top))
    shell += [span((-half + wall, back - wall, 0.045), (half - wall, back, top)),
              *(span((-half + wall, front, z), (half - wall, back - wall, z + wall)) for z in (0.045, split - wall / 2, top - wall))]
    shelves = [span((-half + wall, front + 0.06, z), (half - wall, back - wall, z + 0.010)) for z in (0.36, 0.64, 0.92, 1.44)]
    feet = boards([span((-half + 0.02, front + 0.03, 0), (half - 0.02, back - 0.02, 0.046))], target, DARK, 0.002)
    finish([boards(shell, target, WHITE, 0.006, 2), boards(shelves, target, METAL, 0.002), feet], f"SM_{name}_LOD0")
    for part, low, high, grip in (("DoorTop", split + 0.004, top, (split + 0.05, split + 0.25)),
                                  ("DoorBottom", 0.048, split - 0.004, (split - 0.37, split - 0.06))):
        y = front - 0.048
        door = surface(build.boxes("Door", [span((-half, y, low), (half, front - 0.003, high))], target), WHITE, bevel=0.016, segments=3)
        handle = boards([span((-half + 0.035, y - 0.034, grip[0]), (-half + 0.055, y - 0.022, grip[1])),
                         *(span((-half + 0.038, y - 0.026, z), (-half + 0.052, y + 0.004, z + 0.02))
                           for z in (grip[0] + 0.012, grip[1] - 0.032))], target, METAL, 0.004, 2)
        finish([door, handle], f"SM_{name}_{part}_LOD0", (half, front, low))
    colliders(name, [span((-half, front - 0.048, 0), (half, back, top))], target)


def bowl_profile(radius, height, foot):
    """Outside from the foot to the rim, then the inside down to the bottom."""
    return [(foot, 0), (foot, height * 0.10), (radius * 0.72, height * 0.30), (radius * 0.94, height * 0.65), (radius, height),
            (radius - 0.004, height), (radius * 0.88, height * 0.66), (radius * 0.60, height * 0.32), (foot * 0.5, height * 0.20)]


def dishes(shelf_low, shelf_high, target):
    """Stacks behind the glass."""
    pieces = []
    for x, y, z, radius, count, step in ((-0.27, -0.17, shelf_low, 0.105, 6, 0.011), (0.13, -0.17, shelf_low, 0.085, 5, 0.011)):
        rings = []
        for k in range(count):  # One turned shape for the stack, with a groove between the plates.
            rings += [(radius * 0.72, k * step), (radius, k * step + 0.006), (radius, k * step + 0.009)]
        pieces.append(turned(rings + [(radius * 0.7, count * step)], target, WHITE, (x, y, z), sides=16))
    for x, z, radius, height, count in ((0.31, shelf_low, 0.055, 0.055, 3), (-0.30, shelf_high, 0.060, 0.058, 3),
                                        (-0.14, shelf_high, 0.060, 0.058, 2)):
        for k in range(count):
            pieces.append(turned(bowl_profile(radius, height, 0.024), target, WHITE, (x, -0.16, z + k * 0.022), sides=12))
    for k, x in enumerate((0.07, 0.17, 0.27, 0.35)):
        pieces.append(turned([(0.026, 0), (0.031, 0.008), (0.033, 0.078), (0.030, 0.078), (0.027, 0.010)], target, WHITE,
                             (x, -0.15 - 0.03 * (k % 2), shelf_high), sides=14))
    return pieces


def cupboard(name, target):
    half, deep, shallow, top, thick = 0.45, 0.42, 0.34, 1.85, 0.022
    desk, upper = 0.85, 1.24
    shelf = upper + 0.30
    parts = mirrored((half - thick, -deep, 0), (half, 0, desk - 0.026))
    parts += mirrored((half - thick, -shallow, desk), (half, 0, top - thick))
    parts += [span((-half, -deep - 0.008, desk - 0.026), (half, 0, desk)), span((-half, -shallow - 0.024, top - thick), (half, 0, top)),
              span((-half + thick, -shallow, upper - thick), (half - thick, -0.012, upper)),
              span((-half + thick, -shallow + 0.03, shelf - 0.016), (half - thick, -0.012, shelf)),
              span((-half + thick, -0.012, 0.07), (half - thick, -0.002, desk - 0.026)),
              span((-half + thick, -0.012, desk), (half - thick, -0.002, top - thick)),
              span((-half + thick, -deep, 0.07), (half - thick, -0.012, 0.07 + thick)),
              span((-half + thick, -deep + 0.03, 0.44), (half - thick, -0.012, 0.456)),
              span((-half + thick, -deep + 0.02, 0), (half - thick, -deep + 0.04, 0.07))]
    finish([wood(parts, target), *dishes(upper, shelf, target)], f"SM_{name}_LOD0")
    for side, sign in (("Left", -1), ("Right", 1)):
        x0, x1 = sorted((sign * (half - 0.002), sign * 0.002))
        knob_x = sign * 0.030
        for part, low, high, y in (("Door", 0.075, desk - 0.030, -deep), ("Glass", upper + 0.002, top - thick - 0.003, -shallow)):
            if part == "Door":
                pieces = [framed_panel(x0, x1, low, high, y - 0.020, [], target, stile=0.06)]
            else:
                stile = 0.045
                frame = [span((x0, y - 0.020, low), (x0 + stile, y, high)), span((x1 - stile, y - 0.020, low), (x1, y, high)),
                         span((x0 + stile, y - 0.020, low), (x1 - stile, y, low + stile)),
                         span((x0 + stile, y - 0.020, high - stile), (x1 - stile, y, high))]
                pane = build.boxes("Pane", [span((x0 + stile, y - 0.012, low + stile), (x1 - stile, y - 0.008, high - stile))], target)
                pieces = [wood(frame, target, 0.003), surface(pane, "M_Glass_Clear")]
            z = high - 0.10 if part == "Door" else low + 0.10
            pieces.append(turned([(0.008, 0), (0.006, 0.006), (0.006, 0.010), (0.012, 0.015), (0.012, 0.020), (0.008, 0.024)], target,
                                 "M_Metal_Satin", (knob_x, y - 0.020, z), FRONT, 14))
            finish(pieces, f"SM_{name}_{part}{side}_LOD0", (sign * (half - 0.002), y, low))
    colliders(name, [span((-half, -deep - 0.02, 0), (half, 0, desk)), span((-half, -shallow - 0.024, upper - thick), (half, 0, top)),
                     *mirrored((half - thick, -shallow, desk), (half, 0, upper - thick))], target)


def table(name, target):
    half_x, half_y, top = 0.60, 0.40, 0.70
    pieces = [surface(build.boxes("Top", [span((-half_x, -half_y, top - 0.030), (half_x, half_y, top))], target), "M_Wood_Light", 1 / 2,
                      True, 0.010, 3)]
    for x in (-1, 1):
        for y in (-1, 1):
            leg = build.boxes("Leg", [span((-0.029, -0.029, 0), (0.029, 0.029, top - 0.030))], target)
            for vertex in leg.data.vertices:
                if vertex.co.z < 0.1:
                    vertex.co.x, vertex.co.y = vertex.co.x * 0.68, vertex.co.y * 0.68
            leg.data.transform(Matrix.Translation((x * (half_x - 0.065), y * (half_y - 0.065), 0)))
            pieces.append(surface(leg, "M_Wood_Light", 1 / 2, True, 0.008))
    rails = [span((-half_x + 0.094, s * (half_y - 0.065) - 0.010, top - 0.095), (half_x - 0.094, s * (half_y - 0.065) + 0.010, top - 0.030))
             for s in (-1, 1)]
    rails += [span((s * (half_x - 0.065) - 0.010, -half_y + 0.094, top - 0.095), (s * (half_x - 0.065) + 0.010, half_y - 0.094, top - 0.030))
              for s in (-1, 1)]
    finish([*pieces, wood(rails, target, 0.004)], f"SM_{name}_LOD0")
    colliders(name, [span((-half_x, -half_y, top - 0.095), (half_x, half_y, top)),
                     *(span((x - 0.029, y - 0.029, 0), (x + 0.029, y + 0.029, top - 0.095))
                       for x in (-0.535, 0.535) for y in (-0.335, 0.335))], target)


def pendant(name, target):
    low = -0.72
    pieces = [turned([(0.050, -0.022), (0.050, -0.004), (0.046, 0)], target, WHITE, sides=24),
              rod((0, 0, low + 0.16), (0, 0, -0.02), 0.0035, target, DARK, 8),
              turned([(0.190, low), (0.186, low), (0.040, low + 0.145), (0.022, low + 0.150), (0.022, low + 0.185), (0.028, low + 0.185),
                      (0.046, low + 0.155), (0.194, low + 0.004)][::-1], target, "M_Paint_Green", sides=36),
              turned([(0.020, low + 0.045), (0.042, low + 0.065), (0.042, low + 0.090), (0.020, low + 0.146)], target, "M_Bulb_Warm")]
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-0.19, -0.19, low), (0.19, 0.19, low + 0.185))], target)


PREFIX = "nd.prop.home."
BUILDERS = {
    f"{PREFIX}counter_sink": counter_sink,
    f"{PREFIX}counter_stove": counter_stove,
    f"{PREFIX}hood_range": hood,
    f"{PREFIX}fridge": fridge,
    f"{PREFIX}cupboard_dish": cupboard,
    f"{PREFIX}table_dining": table,
    f"{PREFIX}lamp_pendant": pendant,
}

if __name__ == "__main__":
    build_all(BUILDERS)
