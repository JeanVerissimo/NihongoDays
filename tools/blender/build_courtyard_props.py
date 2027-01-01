# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the outdoor furniture and signs of the courtyard.
Paint the textures first with courtyard_print.py, school_materials.py, home_materials.py and home_print.py.

blender --background --python-exit-code 1 --python tools/blender/build_courtyard_props.py [-- <id> ...]

Everything stands on z = 0 with its front toward -Y. The drinking fountain has its back at y = 0.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import courtyard_print as prints  # noqa: E402
import home_materials as shared  # noqa: E402
import home_print  # noqa: E402
import nd_build as build  # noqa: E402
from build_courtyard_architecture import plain  # noqa: E402
from build_home_furniture import mirrored, wood  # noqa: E402
from build_school_furniture import tube  # noqa: E402
from build_small_props import FRONT, block, rod, turned  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402

Vector = build.Vector
METAL, DARK, CONCRETE, WOOD, BLUE = "M_Metal_Aluminum", "M_Ink_Dark", "M_Concrete", "M_Wood_Light", "M_Trim_BlueGray"
SEAT = 0.42
CLOCK_HIGH, CLOCK_FACE = 3.0, 0.28  # Middle and radius of the clock face


def printed(low, high, region, target, view=None, other="white"):
    obj = block(low, high, target)
    prints.project(obj, region, view, other)
    return obj


def bench(name, target):
    """Wooden slats on two steel frames."""
    half = 0.80
    slats = [span((-half, y, SEAT - 0.030), (half, y + 0.085, SEAT)) for y in (-0.23, -0.13, -0.03, 0.07)]
    back = boards([span((-half, 0.190, z), (half, 0.214, z + 0.085)) for z in (0.55, 0.66, 0.77)], target, WOOD, 0.006, 2)
    back.data.transform(build.Matrix.Translation((0, 0.19, 0.42)) @ build.Matrix.Rotation(math.radians(-9), 4, "X") @ build.Matrix.Translation((0, -0.19, -0.42)))
    frames = []
    for x in (-0.58, 0.58):
        frames += [tube([(x, -0.20, 0), (x, -0.20, SEAT - 0.045), (x, 0.20, SEAT - 0.045), (x, 0.20, 0)], target, 0.016, 0.05, 8, DARK),
                   tube([(x, 0.18, SEAT - 0.045), (x, 0.228, SEAT + 0.05), (x, 0.290, 0.85)], target, 0.014, 0.03, 8, DARK)]
    finish([boards(slats, target, WOOD, 0.006, 2), back, *frames], f"SM_{name}_LOD0")
    colliders(name, [span((-half, -0.24, 0), (half, 0.17, SEAT)), span((-half, 0.17, 0), (half, 0.32, 0.88))], target)


def bench_ring(name, target):
    """A six-sided bench around a tree. People sit on it from every side."""
    inner, outer, sides = 0.78, 1.20, 6
    slats, legs = [], []
    corner = [Vector((math.cos(a), math.sin(a), 0)) for a in (2 * math.pi * k / sides for k in range(sides))]
    width = (outer - inner - 0.02) / 3
    for k in range(sides):
        a, b = corner[k], corner[(k + 1) % sides]
        for n in range(3):
            near, far = inner + n * (width + 0.01), inner + n * (width + 0.01) + width
            gap = (b - a) * 0.004
            outline = [(a * near + gap), (a * far + gap), (b * far - gap), (b * near - gap)]
            slats.append(build.prism("Slat", [p[:2] for p in outline], SEAT - 0.035, SEAT, target, "z"))
        legs.append(rod(a * (inner + 0.06), a * (inner + 0.06) + Vector((0, 0, SEAT - 0.035)), 0.022, target, DARK, 8))
        legs.append(rod(a * (outer - 0.07), a * (outer - 0.07) + Vector((0, 0, SEAT - 0.035)), 0.022, target, DARK, 8))
        legs.append(rod(a * (inner + 0.03) + Vector((0, 0, SEAT - 0.055)), a * (outer - 0.04) + Vector((0, 0, SEAT - 0.055)), 0.019, target, DARK, 6))
    seats = surface(build.join(slats, "Slats"), WOOD, shared.WOOD_SCALE, True, 0.006, 2)
    finish([seats, *legs], f"SM_{name}_LOD0")
    blocks = []
    for k in range(sides):  # Plain boxes along a hexagon: two long sides and four short pieces
        middle = (corner[k] + corner[(k + 1) % sides]) / 2 * (inner + outer) / 2
        blocks.append(span((middle.x - 0.34, middle.y - 0.24, 0), (middle.x + 0.34, middle.y + 0.24, SEAT)))
    colliders(name, blocks, target)


def fountain(name, target):
    """A washing and drinking place with three taps, as most schools have outside."""
    half, deep, high = 0.95, 0.56, 0.78
    shell = [span((-half, -deep, 0), (half, -0.12, 0.56)), span((-half, -deep, 0.56), (half, -deep + 0.07, high)), span((-half, -0.19, 0.56), (half, -0.12, high)),
             *mirrored((half - 0.07, -deep + 0.07, 0.56), (half, -0.19, high)), span((-half, -0.12, 0), (half, 0, 1.18))]
    body = surface(build.boxes("Body", shell, target), "M_Tile_Facade", prints.PLASTER_SCALE)
    tops = [span((-half - 0.015, -0.135, 1.18), (half + 0.015, 0.0, 1.215)), span((-half - 0.012, -deep - 0.012, high), (half + 0.012, -deep + 0.078, high + 0.022)),
            *mirrored((half - 0.078, -deep + 0.078, high), (half + 0.012, -0.12, high + 0.022))]
    pieces = [body, plain(tops, target, CONCRETE), turned([(0.032, 0), (0.028, 0.006)], target, DARK, (0, -0.34, 0.56), sides=12)]
    for x in (-0.58, 0, 0.58):
        pieces += [turned([(0.024, 0), (0.024, 0.010), (0.013, 0.014), (0.013, 0.05)], target, METAL, (x, -0.118, 0.98), FRONT, 12),
                   tube([(x, -0.150, 0.98), (x, -0.235, 0.98), (x, -0.235, 0.905)], target, 0.012, 0.035, 8),
                   rod((x, -0.205, 0.985), (x, -0.205, 1.030), 0.007, target, METAL, 8),
                   boards([((0.062, 0.014, 0.012), (x, -0.205, 1.034)), ((0.014, 0.062, 0.012), (x, -0.205, 1.0341))], target, BLUE, 0.003)]
    pieces.append(printed((-0.195, -0.132, 1.065), (0.195, -0.118, 1.165), "water", target, FRONT))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-half, -deep, 0), (half, -0.12, high + 0.02)), span((-half, -0.25, high + 0.02), (half, 0, 1.215))], target)


def clock(name, target):
    """A tall clock with a face on both sides. Its hands move like those of the wall clock.

    The hands on the back turn the other way around the same axis, so their angles have the opposite sign.
    """
    radius = CLOCK_FACE
    pieces = [turned([(0.16, 0), (0.16, 0.03), (0.075, 0.05), (0.060, 0.30), (0.045, 0.32), (0.045, CLOCK_HIGH - radius)], target, BLUE, sides=16)]
    edge = [(radius, 0.058), (radius + 0.004, 0.075), (radius + 0.040, 0.075), (radius + 0.055, 0.060)]
    pieces.append(turned([(r, -d) for r, d in edge] + edge[::-1], target, BLUE, (0, 0, CLOCK_HIGH), FRONT, 48))
    x, y, width, height = home_print.REGIONS["clock"]
    for side in (1, -1):  # The same painted face as on the wall clock, twice as large
        face = build.lathe("Face", [(radius + 0.002, 0.056), (radius + 0.002, 0.060)], target, (0, 0, CLOCK_HIGH), FRONT * side, 48)
        face.data.materials.append(shared.get("M_Print_Home"))
        uv0 = face.data.uv_layers.new(name="UV0").data
        for loop in face.data.loops:
            place = face.data.vertices[loop.vertex_index].co
            across, up = side * place.x / radius, (place.z - CLOCK_HIGH) / radius
            uv0[loop.index].uv = ((x + width * (0.5 + 0.48 * across)) / home_print.SIZE, (y + height * (0.5 + 0.48 * up)) / home_print.SIZE)
        pieces.append(face)
    finish(pieces, f"SM_{name}_LOD0")
    for side, label in ((1, ""), (-1, "Back")):
        for part, length, half, depth in (("HandHour", 0.125, 0.0150, 0.064), ("HandMinute", 0.185, 0.0095, 0.071)):
            shape = [(-half, CLOCK_HIGH - 0.040), (half, CLOCK_HIGH - 0.040), (half * 0.55, CLOCK_HIGH + length), (-half * 0.55, CLOCK_HIGH + length)]
            near, far = sorted((-side * depth, -side * (depth + 0.004)))
            hand = surface(build.prism("Hand", shape, near, far, target, "y"), DARK, bevel=0)
            finish([hand], f"SM_{name}_{part}{label}_LOD0", (0, -side * depth, CLOCK_HIGH))
    colliders(name, [span((-0.10, -0.10, 0), (0.10, 0.10, CLOCK_HIGH - radius)), span((-0.34, -0.08, CLOCK_HIGH - 0.34), (0.34, 0.08, CLOCK_HIGH + 0.34))], target)


def board(name, target):
    """An outdoor notice board with a small roof: map, clubs and the plan of the garden team."""
    half, low, high = 0.95, 0.85, 1.85
    frame = [span((-half, -0.035, low), (half, 0.035, low + 0.06)), span((-half, -0.035, high - 0.06), (half, 0.035, high)), *mirrored((half, -0.045, 0), (half + 0.09, 0.045, high + 0.08))]
    felt = plain([span((-half, -0.010, low + 0.06), (half, 0.020, high - 0.06))], target, "M_Paint_Green")
    roof = boards([span((-half - 0.22, -0.20, high + 0.08), (half + 0.22, 0.18, high + 0.12))], target, BLUE, 0.008)
    papers = []
    for region, x in (("map", -0.56), ("clubs", 0.06), ("garden", 0.60)):
        width, height = (v / prints.SCALE for v in prints.REGIONS[region][2:])
        papers.append(printed((x - width / 2, -0.0125, 1.35 - height / 2), (x + width / 2, -0.0095, 1.35 + height / 2), region, target, FRONT))
    finish([wood(frame, target, 0.005), felt, roof, *papers], f"SM_{name}_LOD0")
    colliders(name, [span((-half - 0.09, -0.06, 0), (half + 0.09, 0.06, high + 0.12))], target)


def sign_welcome(name, target):
    """The large sign that stands at a school gate in April."""
    wide, high = (v / prints.SCALE / 2 for v in prints.REGIONS["welcome"][2:])
    face = printed((-wide, -0.030, 0.10), (wide, 0.0, 0.10 + 2 * high), "welcome", target, FRONT)
    legs = mirrored((wide - 0.02, -0.005, 0), (wide + 0.035, 0.035, 0.14 + 2 * high))
    legs += mirrored((wide - 0.02, 0.035, 0), (wide + 0.035, 0.40, 0.05)) + [span((-wide - 0.035, -0.035, 0.10 + 2 * high), (wide + 0.035, 0.040, 0.15 + 2 * high))]
    finish([face, wood(legs, target, 0.004)], f"SM_{name}_LOD0")
    colliders(name, [span((-wide - 0.035, -0.035, 0), (wide + 0.035, 0.40, 0.05)), span((-wide - 0.035, -0.035, 0.05), (wide + 0.035, 0.040, 0.15 + 2 * high))], target)


def sign_small(name, target, region, height):
    """A plate on a short post."""
    wide, high = (v / prints.SCALE / 2 for v in prints.REGIONS[region][2:])
    plate = printed((-wide, -0.022, height - 2 * high), (wide, -0.006, height), region, target, FRONT)
    posts = mirrored((wide - 0.06, -0.006, 0), (wide - 0.03, 0.020, height + 0.02))
    finish([plate, wood(posts, target, 0.003)], f"SM_{name}_LOD0")
    colliders(name, [span((-wide, -0.022, 0), (wide, 0.020, height + 0.02))], target)


def hoop(center, radius, thick, target, material, steps=28, sides=6):
    """A ring that stands upright and rolls along Y."""
    mesh, rings = build.bmesh.new(), []
    for k in range(steps):
        a = 2 * math.pi * k / steps
        out = Vector((0, math.cos(a), math.sin(a)))
        rings.append([mesh.verts.new(Vector(center) + out * (radius + thick * math.cos(b)) + Vector((thick * 0.9 * math.sin(b), 0, 0))) for b in (2 * math.pi * n / sides for n in range(sides))])
    for one, two in zip(rings, rings[1:] + rings[:1]):
        for n in range(sides):
            mesh.faces.new((one[n], two[n], two[(n + 1) % sides], one[(n + 1) % sides]))
    build.bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces)
    return surface(build.add_object("Hoop", mesh, target), material, bevel=0)


def fender(center, radius, start, stop, target, material, half=0.026, steps=12):
    """A curved strip above a wheel. Angles start at the front (-Y) and go up."""
    rows = []
    for k in range(steps + 1):
        a = math.radians(start + (stop - start) * k / steps)
        rows.append([Vector(center) + Vector((x, -math.cos(a) * r, math.sin(a) * r)) for x, r in ((-half, radius - 0.008), (0, radius + 0.004), (half, radius - 0.008))])
    return surface(build.sheet("Fender", rows, 0.003, target), material, bevel=0)


def bicycle(name, target, paint):
    """A city bicycle with a basket, which most students ride. It rolls toward -Y and stands on its kickstand."""
    wheel, axle = 0.300, 0.318
    front, rear = Vector((0, -0.540, axle)), Vector((0, 0.520, axle))
    crank, seat, head = Vector((0, 0.075, 0.285)), Vector((0, 0.215, 0.720)), Vector((0, -0.335, 0.735))
    pieces = []
    for hub in (front, rear):
        pieces += [hoop(hub, wheel, 0.018, target, DARK), hoop(hub, wheel - 0.022, 0.009, target, METAL, 28, 4),
                   rod(hub + Vector((-0.045, 0, 0)), hub + Vector((0.045, 0, 0)), 0.016, target, METAL, 8)]
        for k in range(12):
            a = 2 * math.pi * (k + 0.5) / 12
            pieces.append(rod(hub + Vector((0.012 * (-1) ** k, 0, 0)), hub + Vector((0, math.cos(a), math.sin(a))) * (wheel - 0.028), 0.0018, target, METAL, 3))
    pipes = [((crank, seat), 0.016), ((crank + Vector((0, 0.0, 0.035)), head - Vector((0, 0.01, 0.14))), 0.021), ((seat + Vector((0, 0.03, -0.12)), rear), 0.009),
             ((head - Vector((0, 0.03, -0.055)), head + Vector((0, 0.045, -0.155))), 0.020)]
    pieces += [rod(*ends, radius, target, paint, 10) for ends, radius in pipes]
    for side in (-1, 1):
        across = Vector((side * 0.045, 0, 0))
        pieces += [rod(crank + across * 0.5, rear + across, 0.009, target, paint, 8), rod(seat + across * 0.3 - Vector((0, 0, 0.10)), rear + across, 0.007, target, paint, 8),
                   tube([head + Vector((0, 0.0, -0.13)) + across * 0.3, head + Vector((0, -0.005, -0.15)) + across, front + across], target, 0.010, 0.02, 8, paint)]
        pieces.append(tube([head + Vector((0, 0.015, 0.20)), head + Vector((side * 0.10, 0.015, 0.235)), head + Vector((side * 0.25, 0.06, 0.235)), head + Vector((side * 0.27, 0.19, 0.215))], target, 0.010, 0.04, 8))
        pieces.append(rod(head + Vector((side * 0.268, 0.095, 0.2285)), head + Vector((side * 0.271, 0.205, 0.2130)), 0.016, target, DARK, 8))
        arm = Vector((side * 0.075, 0, 0))
        foot = crank + arm + Vector((0, side * 0.10, side * 0.11))
        pieces += [boards([((0.085, 0.050, 0.018), tuple(foot + Vector((side * 0.05, 0, 0))))], target, DARK, 0.004), rod(crank + arm, foot, 0.009, target, METAL, 6)]
    pieces += [rod(crank - Vector((0.085, 0, 0)), crank + Vector((0.085, 0, 0)), 0.012, target, METAL, 8), rod(head + Vector((0, 0.0, 0.04)), head + Vector((0, 0.015, 0.205)), 0.013, target, METAL, 8),
               rod(seat - Vector((0, 0.008, 0.03)), seat + Vector((0, 0.030, 0.085)), 0.013, target, METAL, 8)]
    saddle = surface(build.prism("Saddle", [(-0.022, -0.150), (0.022, -0.150), (0.040, -0.02), (0.095, 0.07), (0.090, 0.125), (-0.090, 0.125), (-0.095, 0.07), (-0.040, -0.02)], 0, 0.055, target, "z"),
                     "M_Seat_Brown", bevel=0.016)
    saddle.data.transform(build.Matrix.Translation(seat + Vector((0, 0.045, 0.080))))
    guard = surface(build.prism("Guard", [(crank.y - 0.11, 0.285), (crank.y - 0.06, 0.385), (crank.y + 0.05, 0.390), (rear.y + 0.02, 0.365), (rear.y + 0.02, 0.275), (crank.y, 0.200)], 0.048, 0.060, target, "x"),
                    paint, bevel=0.003, segments=1)
    pieces += [saddle, guard, fender(front, wheel + 0.040, 40, 165, target, paint), fender(rear, wheel + 0.040, 25, 190, target, paint)]
    rack = head + Vector((0, -0.215, 0.02))  # Basket of wires above the front wheel
    wires = []
    low, high = 0.0, 0.215
    for z, grow in ((low, 0.0), (high * 0.5, 0.012), (high, 0.026)):
        x, y = 0.145 + grow, 0.105 + grow
        wires += [((2 * x + 0.008, 0.006, 0.006), (0, s * y, z)) for s in (-1, 1)] + [((0.006, 2 * y - 0.008, 0.006), (s * x, 0, z)) for s in (-1, 1)]
    wires += [((0.004, 0.21, 0.004), (-0.11 + 0.055 * k, 0, low)) for k in range(5)]
    pieces.append(plain([(size, tuple(Vector(at) + rack)) for size, at in wires], target, METAL))
    for k in range(7):
        x = -0.135 + 0.045 * k
        pieces += [rod(rack + Vector((x, s * 0.105, low)), rack + Vector((x * 1.16, s * 0.131, high)), 0.0022, target, METAL, 3) for s in (-1, 1)]
    for k in range(4):
        y = -0.075 + 0.05 * k
        pieces += [rod(rack + Vector((s * 0.145, y, low)), rack + Vector((s * 0.171, y * 1.2, high)), 0.0022, target, METAL, 3) for s in (-1, 1)]
    carrier = [((0.008, 0.34, 0.008), (s * 0.055, rear.y + 0.01, 0.690)) for s in (-1, 1)] + [((0.118, 0.008, 0.008), (0, rear.y + y, 0.690)) for y in (-0.16, -0.05, 0.06, 0.18)]
    pieces.append(plain(carrier, target, METAL))
    pieces += [rod(rear + Vector((s * 0.050, 0, 0)), Vector((s * 0.055, rear.y + 0.10, 0.688)), 0.004, target, METAL, 6) for s in (-1, 1)]
    pieces += [tube([rear + Vector((s * 0.050, 0, 0)), Vector((s * 0.105, rear.y + 0.075, 0.008)), Vector((-s * 0.001, rear.y + 0.0751, 0.008))], target, 0.007, 0.03, 6) for s in (-1, 1)]
    lamp = printed((-0.022, rear.y + 0.335, 0.455), (0.022, rear.y + 0.357, 0.500), "reflector", target)
    pieces.append(lamp)
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-0.06, -0.86, 0), (0.06, 0.86, 0.72)), span((-0.28, -0.70, 0.72), (0.28, 0.0, 1.0))], target)


def rack_bicycle(name, target):
    """Steel loops for four bicycles, 0.60 m apart."""
    loops = []
    for k in range(4):
        x = -0.90 + 0.60 * k
        loops += [tube([(x + s * 0.045, 0.16, 0.03), (x + s * 0.045, 0.16, 0.36), (x + s * 0.045, -0.20, 0.36), (x + s * 0.045, -0.20, 0.03)], target, 0.011, 0.10, 8) for s in (-1, 1)]
    rails = boards([span((-1.15, y - 0.025, 0), (1.15, y + 0.025, 0.035)) for y in (-0.20, 0.16)], target, METAL, 0.004)
    finish([*loops, rails], f"SM_{name}_LOD0")
    colliders(name, [span((-1.15, -0.23, 0), (1.15, 0.19, 0.37))], target)


def can(name, target):
    """A watering can for the garden team."""
    body = turned([(0.105, 0), (0.110, 0.006), (0.100, 0.200), (0.094, 0.206), (0.086, 0.206), (0.084, 0.170)], target, "M_Paint_Green", sides=20)
    spout = tube([(0.095, 0, 0.045), (0.170, 0, 0.100), (0.270, 0, 0.255)], target, 0.013, 0.05, 8, "M_Paint_Green")
    way = Vector((0.100, 0, 0.155)).normalized()
    rose = turned([(0.014, -0.02), (0.034, 0.022), (0.034, 0.030)], target, METAL, (0.270, 0, 0.255), way, 14)
    grip = tube([(0.060, 0, 0.196), (0.050, 0, 0.310), (-0.120, 0, 0.300), (-0.155, 0, 0.120), (-0.100, 0, 0.070)], target, 0.009, 0.06, 8, "M_Paint_Green")
    finish([body, spout, rose, grip], f"SM_{name}_LOD0")
    colliders(name, [span((-0.16, -0.11, 0), (0.30, 0.11, 0.31))], target)


PREFIX = "nd.prop.school."
BUILDERS = {
    f"{PREFIX}bench_garden": bench, f"{PREFIX}bench_ring": bench_ring, f"{PREFIX}fountain_drinking": fountain, f"{PREFIX}clock_yard": clock,
    f"{PREFIX}board_outdoor": board, f"{PREFIX}sign_welcome": sign_welcome, f"{PREFIX}sign_flowers": lambda n, t: sign_small(n, t, "flowers", 0.62),
    f"{PREFIX}sign_bicycles": lambda n, t: sign_small(n, t, "bicycles", 1.30), f"{PREFIX}bicycle_blue": lambda n, t: bicycle(n, t, BLUE),
    f"{PREFIX}bicycle_wine": lambda n, t: bicycle(n, t, "M_Accent_Wine"), f"{PREFIX}rack_bicycle": rack_bicycle, f"{PREFIX}can_watering": can,
}


if __name__ == "__main__":
    build_all(BUILDERS)
