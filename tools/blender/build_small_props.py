# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the lamp, clock, curtains, rug, school bag, books and stationery.
Paint the textures first with home_materials.py and home_print.py.

blender --background --python-exit-code 1 --python tools/blender/build_small_props.py [-- <id> ...]

Things that stand or lie have their pivot on the surface below them. The clock has it on the wall, at its middle.
The curtains use the same position as the window wall.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Matrix, Vector  # noqa: E402

import home_materials as shared  # noqa: E402
import nd_build as build  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402
from home_print import project  # noqa: E402

UP, FRONT = Vector((0, 0, 1)), Vector((0, -1, 0))


def turned(profile, target, material, origin=(0, 0, 0), direction=(0, 0, 1), sides=20, scale=1.0):
    return surface(build.lathe("Turned", profile, target, origin, direction, sides), material, scale, bevel=0)


def rod(start, end, radius, target, material, sides=12):
    way = Vector(end) - Vector(start)
    return turned([(radius, 0), (radius, way.length)], target, material, start, way, sides)


def printed(obj, region, view=None, other="paper", bevel=0.0008):
    build.soften(obj, bevel, 1)
    project(obj, region, view, other)
    return obj


def block(low, high, target):
    return build.boxes("Block", [span(low, high)], target)


def lamp(name, target):
    elbow, neck = (-0.03, 0.03, 0.24), (0.10, -0.06, 0.41)
    base = turned([(0.075, 0), (0.075, 0.012), (0.066, 0.022), (0.016, 0.030)], target, "M_Paint_Green", sides=32)
    finish([base, rod((0, 0, 0.02), elbow, 0.0075, target, "M_Paint_Green"),
            rod(elbow, neck, 0.0075, target, "M_Paint_Green"),
            rod((elbow[0], elbow[1] - 0.013, elbow[2]), (elbow[0], elbow[1] + 0.013, elbow[2]), 0.012, target,
                "M_Metal_Satin")], f"SM_{name}_LOD0")
    tilt = Vector((-0.37, 0, 0.93)).normalized()
    shade = turned([(0.020, -0.008), (0.026, -0.014), (0.081, -0.10), (0.085, -0.10), (0.030, 0), (0.022, 0.03)],
                   target, "M_Paint_Green", neck, tilt, 32)
    bulb = turned([(0.012, 0.010), (0.030, 0.035), (0.030, 0.055), (0.014, 0.078)], target, "M_Bulb_Warm", neck, -tilt)
    finish([shade, bulb], f"SM_{name}_Head_LOD0", neck)
    colliders(name, [span((-0.075, -0.075, 0), (0.075, 0.075, 0.03)), span((-0.05, -0.15, 0.03), (0.20, 0.06, 0.45))],
              target)


def clock(name, target):
    ring = turned([(0.140, 0), (0.150, 0.004), (0.150, 0.030), (0.145, 0.036), (0.138, 0.036), (0.134, 0.022)],
                  target, "M_Wood_Light", direction=FRONT, sides=48, scale=shared.WOOD_SCALE)
    face = build.lathe("Face", [(0.1355, 0.022), (0.1355, 0.0245)], target, direction=FRONT, sides=48)
    project(face, "clock", FRONT)
    finish([ring, face], f"SM_{name}_LOD0")
    # The hands end before the numbers, so the time stays easy to read.
    for part, length, width, depth in (("HandHour", 0.056, 0.0070, 0.0270), ("HandMinute", 0.082, 0.0045, 0.0300)):
        shape = [(-width, -0.018), (width, -0.018), (width * 0.55, length), (-width * 0.55, length)]
        hand = [surface(build.prism("Hand", shape, -depth - 0.0015, -depth, target, "y"), "M_Ink_Dark")]
        if part == "HandMinute":
            hand.append(turned([(0.008, depth), (0.008, depth + 0.004)], target, "M_Metal_Satin", direction=FRONT))
        finish(hand, f"SM_{name}_{part}_LOD0", (0, -depth, 0))
    colliders(name, [span((-0.15, -0.036, -0.15), (0.15, 0, 0.15))], target)


def curtain(name, target):
    rail_y, rail_z = -0.095, 2.165
    pieces = [rod((0.10, rail_y, rail_z), (1.70, rail_y, rail_z), 0.011, target, "M_Wood_Light")]
    for x, way in ((0.10, -1), (1.70, 1)):
        pieces.append(turned([(0.012, 0), (0.020, 0.008), (0.020, 0.022), (0.010, 0.032)], target, "M_Wood_Light",
                             (x, rail_y, rail_z), (way, 0, 0), 14))
    pieces.append(boards([span((x - 0.012, rail_y, rail_z - 0.012), (x + 0.012, 0, rail_z + 0.012))
                          for x in (0.115, 1.685)], target, "M_Wood_Light", 0.003))
    for start, phase in ((0.13, 0.0), (1.27, 1.3)):
        columns, rows = 44, []
        for z in (0.80, 1.15, 1.55, 1.90, 2.165):
            loose = 1 + 0.30 * (1 - (z - 0.80) / 1.365)
            row = []
            for k in range(columns + 1):
                t = k / columns
                wave = 0.024 * math.sin(t * math.pi * 11 + phase) + 0.006 * math.sin(t * 23 + phase)
                row.append((start + 0.40 * t + 0.006 * math.sin(z * 5 + t * 9), rail_y + wave * loose, z))
            rows.append(row)
        pieces.append(surface(build.sheet("Cloth", rows, 0.005, target), "M_Cloth_Green", shared.PAINT_SCALE, bevel=0))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((start, rail_y - 0.035, 0.80), (start + 0.40, rail_y + 0.035, 2.18)) for start in (0.13, 1.27)],
              target)


def rug(name, target):
    def layer(inset, height, material, scale):
        half_x, half_y, radius = 0.90 - inset, 0.60 - inset, 0.10 - inset * 0.6
        corners = [(half_x - radius, half_y - radius), (radius - half_x, half_y - radius),
                   (radius - half_x, radius - half_y), (half_x - radius, radius - half_y)]
        outline = [(x + radius * math.cos(a), y + radius * math.sin(a)) for q, (x, y) in enumerate(corners)
                   for a in (math.pi / 2 * (q + k / 5) for k in range(6))]
        return surface(build.prism("Layer", outline, 0, height, target, "z"), material, scale, bevel=0.003, segments=2)

    finish([layer(0, 0.010, "M_Cloth_Cream", shared.PAINT_SCALE), layer(0.07, 0.0125, "M_Cloth_Green", shared.PAINT_SCALE),
            layer(0.10, 0.0150, "M_Cloth_Cream", shared.PAINT_SCALE)], f"SM_{name}_LOD0")
    colliders(name, [span((-0.90, -0.60, 0), (0.90, 0.60, 0.015))], target)


def bag(name, target):
    navy = "M_Fabric_Navy"
    pieces = [surface(block((-0.19, -0.065, 0), (0.19, 0.065, 0.27), target), navy, bevel=0.032, segments=3),
              surface(block((-0.145, -0.082, 0.030), (0.145, -0.050, 0.165), target), navy, bevel=0.012, segments=2),
              boards([span((-0.165, -0.010, 0.262), (0.165, 0.010, 0.274))], target, "M_Ink_Dark", 0.003),
              boards([span((0.120, -0.006, 0.272), (0.150, 0.006, 0.281))], target, "M_Metal_Satin", 0.002)]
    for side in (-1, 1):
        # The bands follow the body, and the front ones also run over the pocket.
        low, high = side * 0.067, side * 0.032
        band = [(0.045, side * 0.084 if side < 0 else low), (0.158, side * 0.084 if side < 0 else low), (0.180, low),
                (0.235, low)]
        path = [(-0.085, y, z) for z, y in band]
        path += [(-0.085 * math.cos(a), low + (high - low) * math.sin(a), 0.255 + 0.145 * math.sin(a))
                 for a in (math.pi * k / 16 for k in range(17))]
        path += [(0.085, y, z) for z, y in reversed(band)]
        pieces.append(surface(build.strap("Handle", path, 0.022, 0.006, target), navy, bevel=0.0015, segments=1))
    pieces += [turned([(0.016, 0), (0.019, 0.002), (0.019, 0.005), (0.015, 0.007)], target, "M_Accent_Wine",
                      (0.118, -0.082, 0.135), FRONT, 20)]
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-0.19, -0.088, 0), (0.19, 0.070, 0.28))], target)


def book(target, thick, depth, height, color, title, place=Matrix()):
    """A standing book with its spine toward the front, moved into place afterwards."""
    board = 0.0022
    outline = [(0, 0), (thick, 0), (thick, depth), (thick - board, depth), (thick - board, board), (board, board),
               (board, depth), (0, depth)]
    cover = printed(build.prism("Cover", outline, 0, height, target, "z"), color)
    pages = printed(block((board, board, 0.003), (thick - board, depth - 0.004, height - 0.003), target), "paper", bevel=0)
    half, middle = min(0.024, thick - 0.005) / 2, height * 0.60
    label = printed(block((thick / 2 - half, -0.0005, middle - 0.050), (thick / 2 + half, 0.0003, middle + 0.050), target),
                    f"spine{title}", FRONT, bevel=0)
    result = build.join([cover, pages, label], "Book")
    result.data.transform(place)
    return result


# Thickness, depth, height, color and title number
ROW_A = [(0.030, 0.165, 0.235, "red", 0), (0.024, 0.150, 0.210, "blue", 1), (0.036, 0.170, 0.245, "green", 2),
         (0.022, 0.140, 0.200, "yellow", 3), (0.028, 0.155, 0.225, "blue", 4), (0.026, 0.150, 0.215, "red", 5),
         (0.034, 0.170, 0.240, "yellow", 6), (0.024, 0.145, 0.205, "green", 7)]
ROW_B = [(0.038, 0.172, 0.250, "blue", 8), (0.022, 0.140, 0.195, "green", 11), (0.026, 0.150, 0.215, "yellow", 9),
         (0.032, 0.165, 0.235, "red", 2), (0.024, 0.145, 0.205, "green", 10), (0.030, 0.160, 0.230, "blue", 7)]


def books_row(name, target, books):
    x, pieces, width = 0, [], sum(b[0] + 0.0012 for b in books) + 0.060
    for number, (thick, depth, height, color, title) in enumerate(books):
        move = Matrix.Translation((x - width / 2, -0.085 + 0.004 * (number % 3), 0))
        if number == len(books) - 1:  # The last book leans on its neighbor.
            angle = math.radians(12)
            move = move @ Matrix.Translation((height * math.sin(angle), 0, thick * math.sin(angle))) \
                @ Matrix.Rotation(-angle, 4, "Y")
        pieces.append(book(target, thick, depth, height, color, title, move))
        x += thick + 0.0012
    finish(pieces, f"SM_{name}_LOD0")
    points = [v.co for v in target.objects[f"SM_{name}_LOD0"].data.vertices]
    low, high = (tuple(f(p[i] for p in points) for i in range(3)) for f in (min, max))
    colliders(name, [span(low, high)], target)


def books_stack(name, target):
    z, pieces = 0, []
    for number, (thick, depth, height, color, turn) in enumerate(
            [(0.034, 0.170, 0.245, "blue", 3), (0.026, 0.155, 0.225, "yellow", -5), (0.022, 0.145, 0.205, "red", 9)]):
        # Lying down, the spine still faces the front, so its title runs sideways.
        move = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") \
            @ Matrix.Translation((-height / 2, -depth / 2, thick)) @ Matrix.Rotation(math.radians(90), 4, "Y")
        pieces.append(book(target, thick, depth, height, color, 9 + number, move))
        z += thick
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-0.125, -0.09, 0), (0.125, 0.09, z))], target)


def textbook(name, target):
    half_x, half_y, thick, board = 0.092, 0.129, 0.016, 0.002
    back = printed(block((-half_x, -half_y, 0), (half_x, half_y, board), target), "red", bevel=0.0006)
    spine = printed(block((-half_x, -half_y, board), (-half_x + board, half_y, thick - board), target), "red", bevel=0.0004)
    pages = printed(block((-half_x + board, -half_y + 0.003, board), (half_x - 0.003, half_y - 0.003, thick - board - 0.0005),
                          target), "paper", bevel=0)
    finish([back, spine, pages], f"SM_{name}_LOD0")
    cover = printed(block((-half_x, -half_y, thick - board), (half_x, half_y, thick), target), "textbook", UP, bevel=0.0006)
    finish([cover], f"SM_{name}_Cover_LOD0", (-half_x, 0, thick - board))
    colliders(name, [span((-half_x, -half_y, 0), (half_x, half_y, thick))], target)


def notebook(name, target):
    half_x, half_y = 0.0895, 0.126
    pages = printed(block((-half_x + 0.001, -half_y + 0.001, 0.0008), (half_x - 0.001, half_y - 0.001, 0.0052), target),
                    "paper", bevel=0)
    back = printed(block((-half_x, -half_y, 0), (half_x, half_y, 0.0008), target), "blue", bevel=0)
    cover = printed(block((-half_x, -half_y, 0.0052), (half_x, half_y, 0.0060), target), "notebook", UP, "blue", bevel=0)
    tape = printed(block((-half_x - 0.0006, -half_y, -0.0), (-half_x + 0.014, half_y, 0.0064), target), "red", bevel=0.0004)
    finish([pages, back, cover, tape], f"SM_{name}_LOD0")
    colliders(name, [span((-half_x, -half_y, 0), (half_x, half_y, 0.0064))], target)


def pencil_pieces(target, color, origin, direction):
    """A six-sided pencil. It starts at the blunt end."""
    way = Vector(direction).normalized()

    def part(profile, material):
        return turned(profile, target, material, origin, way, 6)

    body = build.lathe("Body", [(0.0037, 0.004), (0.0037, 0.150)], target, origin, way, 6)
    project(body, color)
    # Each part starts a little inside the one before it, so no two end faces meet.
    return [body, part([(0.0034, 0), (0.0036, 0.0045)], "M_Ink_Dark"),
            part([(0.0036, 0.1495), (0.0014, 0.168)], "M_Wood_Light"),
            part([(0.0013, 0.1675), (0.0005, 0.174)], "M_Ink_Dark")]


def pencil(name, target):
    finish(pencil_pieces(target, "green", (-0.100, 0, 0.0037 * math.cos(math.pi / 6)), (1, 0, 0)), f"SM_{name}_LOD0")
    colliders(name, [span((-0.100, -0.0037, 0), (0.074, 0.0037, 0.0064))], target)


def eraser(name, target):
    rubber = surface(block((-0.022, -0.0085, 0), (0.022, 0.0085, 0.011), target), "M_Ceramic_White", bevel=0.002, segments=2)
    sleeve = printed(block((-0.0225, -0.0089, -0.0), (0.006, 0.0089, 0.0115), target), "blue", bevel=0.0005)
    finish([rubber, sleeve], f"SM_{name}_LOD0")
    colliders(name, [span((-0.0225, -0.0089, 0), (0.022, 0.0089, 0.0115))], target)


def pencil_cup(name, target):
    cup = turned([(0.033, 0.006), (0.0345, 0.095), (0.036, 0.097), (0.0375, 0.095), (0.036, 0.004), (0.033, 0)][::-1],
                 target, "M_Ceramic_White", sides=28)
    pieces = [cup]
    for color, foot, lean in (("yellow", (0.012, 0.008), (-0.16, -0.10, 1)), ("red", (-0.014, 0.004), (0.15, 0.06, 1)),
                              ("blue", (0.002, -0.014), (0.05, 0.17, 1))):
        pieces += pencil_pieces(target, color, (*foot, 0.008), lean)
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-0.0375, -0.0375, 0), (0.0375, 0.0375, 0.18))], target)


BUILDERS = {
    "nd.prop.home.lamp_desk": lamp,
    "nd.prop.home.clock_wall": clock,
    "nd.prop.home.curtain_window": curtain,
    "nd.prop.home.rug_bedroom": rug,
    "nd.prop.shared.bag_school": bag,
    "nd.prop.shared.book_japanese": textbook,
    "nd.prop.shared.books_row_a": lambda n, t: books_row(n, t, ROW_A),
    "nd.prop.shared.books_row_b": lambda n, t: books_row(n, t, ROW_B),
    "nd.prop.shared.books_stack": books_stack,
    "nd.prop.shared.notebook": notebook,
    "nd.prop.shared.pencil": pencil,
    "nd.prop.shared.eraser": eraser,
    "nd.prop.shared.pencil_cup": pencil_cup,
}

if __name__ == "__main__":
    build_all(BUILDERS)
