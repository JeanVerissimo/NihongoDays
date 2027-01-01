# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the plants of the courtyard: cherry trees, hedge, azalea, tulips, grass and fallen petals.
Paint the textures first with courtyard_print.py.

blender --background --python-exit-code 1 --python tools/blender/build_courtyard_plants.py [-- <id> ...]

- A crown is a few smooth lumps covered with small flat pieces. The pieces make the edge look ragged without see-through textures.
- The normals of a crown point away from its middle, so it takes the light as one soft shape.
- Place plants with baked=False. They take light from probes and the sun, because their many small pieces do not suit lightmaps.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402

import courtyard_print as prints  # noqa: E402
import nd_build as build  # noqa: E402
from build_courtyard_architecture import plain  # noqa: E402
from home_parts import build_all, colliders, finish, span, surface  # noqa: E402

Vector = build.Vector
GOLDEN = math.pi * (3 - math.sqrt(5))


def shade_from(obj, normal_at):
    """Replace the normals. normal_at gives the direction for a point."""
    data = obj.data
    points = [v.co for v in data.vertices]
    data.normals_split_custom_set([normal_at(points[loop.vertex_index]).normalized() for loop in data.loops])


def limb(points, radii, target, sides=8):
    """A branch that gets thinner. It closes in a point at the end."""
    points = [Vector(p) for p in points]
    mesh, rings = build.bmesh.new(), []
    across = Vector((1, 0, 0))
    for k, (point, radius) in enumerate(zip(points, radii)):
        along = (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).normalized()
        across = (across - along * across.dot(along)).normalized()
        other = along.cross(across)
        rings.append([mesh.verts.new(point + radius * (math.cos(a) * across + math.sin(a) * other)) for a in (2 * math.pi * n / sides for n in range(sides))])
    for low, high in zip(rings, rings[1:]):
        for n in range(sides):
            mesh.faces.new((low[n], low[(n + 1) % sides], high[(n + 1) % sides], high[n]))
    mesh.faces.new(reversed(rings[0]))
    mesh.faces.new(rings[-1])
    obj = surface(build.add_object("Limb", mesh, target), "M_Bark", prints.PLASTER_SCALE, bevel=0)
    around = max(1, round(2 * math.pi * sum(radii) / len(radii) * prints.PLASTER_SCALE * 2)) / 2  # Repeats around the branch
    along = [0.0]
    for a, b in zip(points, points[1:]):
        along.append(along[-1] + (b - a).length * prints.PLASTER_SCALE)
    uv0 = obj.data.uv_layers["UV0"].data
    for face in obj.data.polygons:
        if len(face.vertices) == 4:
            columns = [v % sides for v in face.vertices]
            for loop, vertex in zip(face.loop_indices, face.vertices):
                column = vertex % sides
                uv0[loop].uv = ((column + (sides if column == 0 and max(columns) == sides - 1 else 0)) / sides * around, along[vertex // sides])
    return obj


def lump(center, size, target, material, rng, rough=0.07, detail=2):
    """A slightly uneven ball."""
    mesh = build.bmesh.new()
    build.bmesh.ops.create_icosphere(mesh, subdivisions=detail, radius=1)
    for vert in mesh.verts:
        vert.co = Vector(center) + Vector(c * s for c, s in zip(vert.co * (1 + rng.uniform(-rough, rough)), size))
    return surface(build.add_object("Lump", mesh, target), material, prints.PLANT_SCALE, bevel=0)


def flakes(places, target, material, rng, size, tilt=0.55):
    """Small four-sided pieces at (point, outward direction), all in one object."""
    mesh = build.bmesh.new()
    for point, out in places:
        out = (out + Vector(rng.uniform(-tilt, tilt, 3))).normalized()
        across = out.orthogonal().normalized()
        across = build.Matrix.Rotation(rng.uniform(0, 2 * math.pi), 3, out) @ across
        along, wide, long = out.cross(across), rng.uniform(*size) / 2, rng.uniform(*size) / 2
        lift = out * rng.uniform(0, 0.25) * wide
        mesh.faces.new([mesh.verts.new(point + p) for p in (across * wide, along * long * 0.9 + lift, across * -wide * 0.8, along * -long + lift)])
    return surface(build.add_object("Flakes", mesh, target), material, prints.PLANT_SCALE)


def near_branch(point, branches, gap=0.16):
    """True where a piece would cut through a branch."""
    for a, b in branches:
        way = b - a
        t = min(1, max(0, (point - a).dot(way) / way.length_squared))
        if (point - a - way * t).length < gap:
            return True
    return False


def cover(lumps, count, rng, inset=0.97, branches=()):
    """Points on the outside of a group of (center, size) lumps, spread evenly, with their outward direction."""
    areas = np.array([(s[0] * s[1] + s[1] * s[2] + s[0] * s[2]) for _, s in lumps])
    places, tries = [], 0
    while len(places) < count and tries < 60:
        tries += 1
        for number in rng.choice(len(lumps), count, p=areas / areas.sum()):
            direction = Vector(rng.normal(size=3)).normalized()
            center, size = lumps[number]
            point = Vector(center) + Vector(d * s * inset for d, s in zip(direction, size))
            hidden = any(k != number and sum(((p - c) / s) ** 2 for p, c, s in zip(point, *other)) < 0.80 for k, other in enumerate(lumps))
            if not hidden and len(places) < count and not near_branch(point, branches):
                places.append((point, Vector(d / s for d, s in zip(direction, size)).normalized()))
    return places


def cherry(name, target, seed, high, spread, trunk, limbs, count, flake):
    """A cherry tree in bloom. high is the height of its top and spread the radius of its crown."""
    rng = np.random.default_rng(seed)
    fork = high * 0.30
    lean = Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 0))
    path = [Vector((0, 0, -0.05)), Vector((0, 0, 0.18)), lean * 0.5 + Vector((0, 0, fork * 0.55)), lean + Vector((0, 0, fork)), lean * 1.1 + Vector((0, 0, fork + 0.10))]
    path[0].z = 0
    wood = [limb(path, [trunk * f for f in (1.75, 1.15, 0.92, 0.95, 0.5)], target, 12)]
    lumps, branches = [], []
    for k in range(limbs):
        turn = k * 2 * math.pi / limbs + rng.uniform(-0.25, 0.25)
        reach, rise = spread * rng.uniform(0.60, 0.72), high * rng.uniform(0.56, 0.68)
        out = Vector((math.cos(turn), math.sin(turn), 0))
        start = lean + Vector((0, 0, fork - 0.12 + 0.06 * (k % 3)))
        bend = start + out * reach * 0.42 + Vector((0, 0, (rise - fork) * 0.62))
        tip = out * reach + Vector((0, 0, rise))
        wood.append(limb([start, start.lerp(bend, 0.5) + out * 0.05, bend, tip], [trunk * f for f in (0.62, 0.48, 0.34, 0.14)], target, 7))
        branches += [(start, bend), (bend, tip)]
        side = Vector((-out.y, out.x, 0)) * (1 if k % 2 else -1)
        twig = bend + side * spread * 0.30 + Vector((0, 0, (high - bend.z) * 0.42))
        wood.append(limb([bend, bend.lerp(twig, 0.5) + Vector((0, 0, 0.05)), twig], [trunk * f for f in (0.30, 0.20, 0.10)], target, 5))
        branches.append((bend, twig))
        size = spread * rng.uniform(0.34, 0.42)
        lumps.append((tip, (size, size, size * 0.74)))
        size *= 0.86
        lumps.append((twig + Vector((0, 0, 0.1)), (size, size, size * 0.80)))
    lumps.append((Vector((0, 0, high - spread * 0.34)), (spread * 0.46, spread * 0.46, spread * 0.34)))
    lumps.append((Vector((0, 0, high * 0.68)), (spread * 0.42, spread * 0.42, spread * 0.26)))
    crown = [lump(c, [0.93 * v for v in s], target, "M_Blossom", rng) for c, s in lumps]
    crown.append(flakes(cover(lumps, count, rng, branches=branches), target, "M_Blossom", rng, flake))
    crown = build.join(crown, "Crown")
    heart = Vector((0, 0, high * 0.55))

    def direction(point):
        nearest = min(lumps, key=lambda e: sum(((p - c) / s) ** 2 for p, c, s in zip(point, *e)))
        local = Vector((p - c) / s for p, c, s in zip(point, *nearest)).normalized()
        return local * 0.65 + (point - heart).normalized() * 0.35 + Vector((0, 0, 0.12))
    shade_from(crown, direction)
    finish([build.join(wood, "Wood"), crown], f"SM_{name}_LOD0")
    width = trunk * 1.25
    colliders(name, [span((-width, -width, 0), (width, width, high * 0.45))], target)


def box_cover(low, high, count, rng):
    """Points on the top and the sides of a box."""
    size = [b - a for a, b in zip(low, high)]
    faces = [(0, -1), (0, 1), (1, -1), (1, 1), (2, 1)]
    areas = np.array([size[(a + 1) % 3] * size[(a + 2) % 3] for a, _ in faces])
    for number in rng.choice(5, count, p=areas / areas.sum()):
        axis, side = faces[number]
        point = Vector(rng.uniform(a, b) for a, b in zip(low, high))
        point[axis] = high[axis] if side > 0 else low[axis]
        out = Vector((0, 0, 0))
        out[axis] = side
        yield point, out


def hedge(name, target):
    """A clipped hedge. Pieces side by side close without a gap."""
    rng = np.random.default_rng(163)
    low, high = (-0.90, -0.24, 0), (0.90, 0.24, 0.92)
    core = surface(build.boxes("Core", [span((-0.90, -0.22, 0), (0.90, 0.22, 0.90))], target), "M_Leaves_Hedge", prints.PLANT_SCALE, bevel=0.06)
    leaves = flakes(box_cover((low[0] + 0.03, low[1], 0.05), (high[0] - 0.03, high[1], high[2]), 900, rng), target, "M_Leaves_Hedge", rng, (0.06, 0.12), 0.7)
    body = build.join([core, leaves], "Hedge")
    shade_from(body, lambda p: Vector((0, (p.y / 0.24) ** 3, max(0, p.z / 0.92) ** 4 + 0.15)))
    finish([body], f"SM_{name}_LOD0")
    colliders(name, [span(low, high)], target)


def azalea(name, target):
    """A round shrub with the first flowers."""
    rng = np.random.default_rng(167)
    lumps = [(Vector((-0.16, 0.02, 0.27)), (0.34, 0.32, 0.29)), (Vector((0.20, -0.06, 0.24)), (0.32, 0.30, 0.26)), (Vector((0.04, 0.16, 0.31)), (0.32, 0.28, 0.28))]
    pieces = [lump(c, [0.95 * v for v in s], target, "M_Leaves_Azalea", rng) for c, s in lumps]
    places = [(p, o) for p, o in cover(lumps, 900, rng) if p.z > 0.06]
    pieces.append(flakes(places, target, "M_Leaves_Azalea", rng, (0.05, 0.095), 0.6))
    body = build.join(pieces, "Shrub")
    for vertex in body.data.vertices:
        vertex.co.z = max(vertex.co.z, 0.001 * (vertex.index % 7))
    shade_from(body, lambda p: Vector((p.x, p.y, p.z + 0.05)))
    finish([body], f"SM_{name}_LOD0")
    colliders(name, [span((-0.42, -0.34, 0), (0.46, 0.38, 0.56))], target)


def petal_cup(at, color, turn, target, size=1.0):
    """A tulip: a closed cup of two rows of three petals."""
    sides, rings = 6, ((0.010, 0.0), (0.026, 0.014), (0.030, 0.034), (0.021, 0.060))
    mesh, rows = build.bmesh.new(), []
    for radius, z in rings:
        rows.append([mesh.verts.new(at + size * Vector((radius * math.cos(a), radius * math.sin(a), z + (0.010 if z > 0.05 and k % 2 else 0))))
                     for k, a in enumerate(turn + 2 * math.pi * n / sides for n in range(sides))])
    for low, high in zip(rows, rows[1:]):
        for k in range(sides):
            mesh.faces.new((low[k], low[(k + 1) % sides], high[(k + 1) % sides], high[k]))
    mesh.faces.new(reversed(rows[0]))
    mesh.faces.new(rows[-1])
    obj = build.add_object("Flower", mesh, target)
    build.soften(obj, 0)
    prints.project(obj, color)
    return obj


def blade(mesh, root, tip, width, rng):
    """A thin three-sided leaf, so that it can be seen from every side."""
    turn = rng.uniform(0, 2 * math.pi)
    base = [mesh.verts.new(root + width * Vector((math.cos(a), math.sin(a), 0))) for a in (turn + 2 * math.pi * k / 3 for k in range(3))]
    top = mesh.verts.new(tip)
    for k in range(3):
        mesh.faces.new((base[k], base[(k + 1) % 3], top))


def tulips(name, target):
    """A brick bed of 1.80 x 0.90 m with rows of tulips."""
    half_x, half_y, wall, high = 0.90, 0.45, 0.11, 0.26
    rim = [span((-half_x, -half_y, 0), (half_x, -half_y + wall, high)), span((-half_x, half_y - wall, 0), (half_x, half_y, high)),
           span((-half_x, -half_y + wall, 0), (-half_x + wall, half_y - wall, high)), span((half_x - wall, -half_y + wall, 0), (half_x, half_y - wall, high))]
    bricks = surface(build.boxes("Rim", rim, target), "M_Paving", prints.GROUND_SCALE)
    soil = surface(build.boxes("Soil", [span((-half_x + wall - 0.01, -half_y + wall - 0.01, 0.02), (half_x - wall + 0.01, half_y - wall + 0.01, high - 0.04))], target), "M_Soil", 1)
    rng, flowers, green = np.random.default_rng(173), [], build.bmesh.new()
    colors = ("tulip_red", "tulip_yellow", "tulip_pink", "tulip_white")
    for column in range(12):
        for row in range(5):
            x = -0.70 + column * 1.40 / 11 + rng.uniform(-0.025, 0.025)
            y = -0.27 + row * 0.135 + rng.uniform(-0.02, 0.02)
            root, height = Vector((x, y, high - 0.045)), rng.uniform(0.24, 0.33)
            top = root + Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), height))
            blade(green, root, top + Vector((0, 0, 0.02)), 0.006, rng)
            for k in range(3):
                angle = rng.uniform(0, 2 * math.pi)
                blade(green, root, root + Vector((0.085 * math.cos(angle), 0.085 * math.sin(angle), rng.uniform(0.14, 0.24))), 0.020, rng)
            flowers.append(petal_cup(top, colors[(column // 3 + (row == 2)) % 4], rng.uniform(0, 1), target, rng.uniform(1.05, 1.3)))
    leaves = surface(build.add_object("Leaves", green, target), "M_Leaves_Hedge", prints.PLANT_SCALE)
    shade_from(leaves, lambda p: Vector((0, 0, 1)) + Vector((p.x, p.y, 0)) * 0.2)
    finish([bricks, soil, leaves, build.join(flowers, "Flowers")], f"SM_{name}_LOD0")
    colliders(name, [span((-half_x, -half_y, 0), (half_x, half_y, high + 0.28))], target)


def grass(name, target):
    """Loose blades that break up the flat ground. People walk through them, so the collider lies on the ground."""
    rng, mesh = np.random.default_rng(179), build.bmesh.new()
    for _ in range(75):
        middle = Vector((*rng.uniform(-0.80, 0.80, 2), 0))
        for _ in range(rng.integers(7, 12)):
            root = middle + Vector((*rng.normal(0, 0.055, 2), 0))
            blade(mesh, root, root + Vector((*rng.normal(0, 0.022, 2), rng.uniform(0.035, 0.085))), 0.006, rng)
    blades = surface(build.add_object("Blades", mesh, target), "M_Grass", prints.GROUND_SCALE)
    shade_from(blades, lambda p: Vector((0, 0, 1)))
    finish([blades], f"SM_{name}_LOD0")
    colliders(name, [span((-0.9, -0.9, 0), (0.9, 0.9, 0.002))], target)


def petals(name, target):
    """Fallen petals, denser in the middle."""
    rng, mesh = np.random.default_rng(181), build.bmesh.new()
    for k in range(560):
        away, turn = 1.55 * rng.uniform(0, 1) ** 0.62, k * GOLDEN
        x, y, angle, size, z = away * math.cos(turn), away * math.sin(turn), rng.uniform(0, 2 * math.pi), rng.uniform(0.012, 0.022), 0.004 + 0.00001 * k
        mesh.faces.new([mesh.verts.new((x + size * l * math.cos(angle + a), y + size * l * math.sin(angle + a), z + rng.uniform(0, 0.004)))
                        for l, a in ((1, 0), (0.7, 1.3), (0.9, math.pi - 0.25), (0.9, math.pi + 0.25), (0.7, -1.3))])
    flat = surface(build.add_object("Petals", mesh, target), "M_Blossom", prints.PLANT_SCALE)
    shade_from(flat, lambda p: Vector((0, 0, 1)))
    finish([flat], f"SM_{name}_LOD0")
    colliders(name, [span((-1.5, -1.5, 0), (1.5, 1.5, 0.002))], target)


def planter(name, target):
    """A concrete box with pansies for both sides of the entrance."""
    half, high, wall = 0.30, 0.38, 0.045
    rim = plain([span((-half, -half, 0), (half, -half + wall, high)), span((-half, half - wall, 0), (half, half, high)),
                  span((-half, -half + wall, 0), (-half + wall, half - wall, high)), span((half - wall, -half + wall, 0), (half, half - wall, high))], target, "M_Concrete")
    soil = surface(build.boxes("Soil", [span((-half + wall - 0.005, -half + wall - 0.005, 0.02), (half - wall + 0.005, half - wall + 0.005, high - 0.03))], target), "M_Soil", 1)
    rng, flowers, green = np.random.default_rng(191), [], build.bmesh.new()
    for k in range(34):
        x, y = rng.uniform(-0.21, 0.21, 2)
        root = Vector((x, y, high - 0.035))
        for _ in range(3):
            blade(green, root, root + Vector((*rng.uniform(-0.06, 0.06, 2), rng.uniform(0.05, 0.11))), 0.020, rng)
        out = Vector((x * 1.6, y * 1.6 - 0.25, 1)).normalized()
        at, color = root + Vector((0, 0, rng.uniform(0.09, 0.14))), ("violet", "tulip_yellow", "tulip_white")[k % 3]
        for radius, lift, tone in ((0.030, 0, color), (0.009, 0.004, "tulip_yellow" if k % 3 != 1 else "violet")):
            face = build.lathe("Pansy", [(radius, lift - 0.004), (radius * 0.9, lift + 0.002)], target, at, out, 7)
            prints.project(face, tone)
            flowers.append(face)
    leaves = surface(build.add_object("Leaves", green, target), "M_Leaves_Hedge", prints.PLANT_SCALE)
    shade_from(leaves, lambda p: Vector((p.x, p.y, 0.5)))
    finish([rim, soil, leaves, build.join(flowers, "Flowers")], f"SM_{name}_LOD0")
    colliders(name, [span((-half, -half, 0), (half, half, high + 0.1))], target)


PREFIX = "nd.prop.school."
BUILDERS = {
    f"{PREFIX}tree_cherry_large": lambda n, t: cherry(n, t, 211, 6.4, 3.3, 0.24, 7, 3000, (0.20, 0.42)),
    f"{PREFIX}tree_cherry_a": lambda n, t: cherry(n, t, 223, 5.0, 2.3, 0.15, 5, 2900, (0.15, 0.31)),
    f"{PREFIX}tree_cherry_b": lambda n, t: cherry(n, t, 229, 4.5, 2.1, 0.14, 5, 2900, (0.15, 0.31)),
    f"{PREFIX}hedge_clipped": hedge, f"{PREFIX}shrub_azalea": azalea, f"{PREFIX}bed_tulips": tulips, f"{PREFIX}grass_tufts": grass,
    f"{PREFIX}petals_fallen": petals, f"{PREFIX}planter_pansies": planter,
}


if __name__ == "__main__":
    build_all(BUILDERS)
