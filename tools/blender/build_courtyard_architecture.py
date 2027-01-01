# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the outside of the school: facade, ground, fence, gate, entrance and the scenery around it.
Paint the textures first with courtyard_print.py and school_materials.py.

blender --background --python-exit-code 1 --python tools/blender/build_courtyard_architecture.py [-- <id> ...]

- The modules follow the same rules as the school walls: x runs along the wall, and the side people see is at y = 0.
- One floor of the building is 3.60 m high. Modules for the upper floor are the same, placed higher.
- Ground modules have their top at z = 0.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402

import courtyard_print as prints  # noqa: E402
import nd_build as build  # noqa: E402
from build_school_architecture import glazed, pane  # noqa: E402
from build_small_props import FRONT, block  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402

WIDTH, FLOOR_HIGH, THICK = 1.8, 3.6, 0.2
TILE = 0.9  # Height of the tiled part below the windows
ENTRANCE = (0.3, 3.3, 0.0, 2.6)
METAL, TRIM, CONCRETE, FENCE = "M_Metal_Aluminum", "M_Trim_BlueGray", "M_Concrete", "M_Paint_Green"
FENCE_HIGH, GATE_HIGH = 1.80, 1.50


def plain(parts, target, material):
    """Boxes with sharp edges and flat shading."""
    return surface(build.boxes("Plain", parts, target), material)


def facade_wall(target, xs, zs, holes):
    """Plaster above and tiles below, in one plane."""
    body = surface(build.wall("Wall", xs, zs, holes, THICK, target), "M_Facade", prints.PLASTER_SCALE)
    body.data.materials.append(prints.shared.get("M_Tile_Facade"))
    for face in body.data.polygons:
        if face.normal.y < -0.9 and face.center.z < TILE:
            face.material_index = 1
    return body


def ledge(target, width):
    """The band that marks the floor between two stories."""
    return plain([span((0, -0.035, FLOOR_HIGH - 0.16), (width, 0, FLOOR_HIGH - 0.02))], target, TRIM)


def facade(name, target):
    finish([facade_wall(target, [0, WIDTH], [0, TILE, FLOOR_HIGH], []), ledge(target, WIDTH)], f"SM_{name}_LOD0")
    colliders(name, [span((0, 0, 0), (WIDTH, THICK, FLOOR_HIGH))], target)


def facade_window(name, target):
    """Two sliding sashes below two fixed panes. The glass is painted, so nothing behind it has to be built."""
    left, right, low, high = 0.10, 1.70, TILE, 2.70
    body = facade_wall(target, [0, left, right, WIDTH], [0, TILE, high, FLOOR_HIGH], [(1, 1)])
    head, edge, middle = 2.10, 0.04, WIDTH / 2
    parts = [span((left, 0.05, low), (left + edge, 0.13, high)), span((right - edge, 0.05, low), (right, 0.13, high)),
             span((left + edge, 0.05, high - edge), (right - edge, 0.13, high)), span((left + edge, 0.05, low), (right - edge, 0.13, low + edge)),
             span((left + edge, 0.05, head), (right - edge, 0.13, head + 0.05))]
    panes = []
    for x0, x1, z0, z1, y in ((left + edge, middle + 0.02, low + edge, head, 0.095), (middle - 0.02, right - edge, low + edge, head, 0.065),
                              (left + edge, middle - 0.0005, head + 0.05, high - edge, 0.08), (middle + 0.0005, right - edge, head + 0.05, high - edge, 0.08)):
        rails, glass = glazed(x0, x1, z0, z1, y, 0.024, 0.035)
        parts += rails
        panes.append(glass)
    glass = build.boxes("Glass", panes, target)
    surface(glass, "M_Glass_Day", prints.GROUND_SCALE)
    for loop in glass.data.uv_layers["UV0"].data:
        loop.uv.y -= TILE * prints.GROUND_SCALE  # The painted window starts at the sill.
    sill = boards([span((left - 0.05, -0.06, low - 0.035), (right + 0.05, 0.05, low + 0.004))], target, TRIM, 0.006)
    finish([body, ledge(target, WIDTH), plain(parts, target, METAL), glass, sill], f"SM_{name}_LOD0")
    colliders(name, [span((0, 0, 0), (WIDTH, THICK, FLOOR_HIGH))], target)


def facade_entrance(name, target):
    left, right, _, top = ENTRANCE
    width = 2 * WIDTH
    body = facade_wall(target, [0, left, right, width], [0, TILE, top, FLOOR_HIGH], [(1, 0), (1, 1)])
    finish([body, ledge(target, width)], f"SM_{name}_LOD0")
    colliders(name, [span((0, 0, 0), (left, THICK, FLOOR_HIGH)), span((right, 0, 0), (width, THICK, FLOOR_HIGH)),
                     span((left, 0, top), (right, THICK, FLOOR_HIGH))], target)


def parapet(name, target):
    """The low wall around the flat roof."""
    wall = surface(build.boxes("Wall", [span((0, 0, 0), (WIDTH, THICK, 0.50))], target), "M_Facade", prints.PLASTER_SCALE)
    finish([wall, plain([span((0, -0.05, 0.50), (WIDTH, THICK + 0.02, 0.58))], target, TRIM)], f"SM_{name}_LOD0")
    colliders(name, [span((0, 0, 0), (WIDTH, THICK, 0.58))], target)


def ground(name, target, material):
    slab = span((0, 0, -0.1), (WIDTH, WIDTH, 0))
    finish([surface(build.boxes("Slab", [slab], target), material, prints.GROUND_SCALE)], f"SM_{name}_LOD0")
    colliders(name, [slab], target)


def curb(name, target):
    """A flat edge stone between paving and grass. People walk over it without a step."""
    stone = span((0, -0.06, -0.05), (WIDTH, 0.06, 0.03))
    finish([plain([stone], target, CONCRETE)], f"SM_{name}_LOD0")
    colliders(name, [stone], target)


def fence(name, target):
    """Steel bars on a low concrete wall."""
    base = plain([span((0, 0, 0), (WIDTH, 0.16, 0.50))], target, CONCRETE)
    rails = [span((0, 0.060, z), (WIDTH, 0.100, z + 0.05)) for z in (0.62, FENCE_HIGH - 0.12)]
    bars = [span((x - 0.011, 0.068, 0.50), (x + 0.011, 0.092, FENCE_HIGH)) for x in (0.06 + 0.12 * k for k in range(15))]
    post = span((0.87, 0.050, 0.50), (0.93, 0.110, FENCE_HIGH + 0.04))
    finish([base, plain(rails + [b for b in bars if abs(b[1][0] - 0.90) > 0.05] + [post], target, FENCE)], f"SM_{name}_LOD0")
    colliders(name, [span((0, 0, 0), (WIDTH, 0.16, FENCE_HIGH))], target)


def door_entrance(name, target):
    """Two sliding leaves between two fixed panes, below a row of top lights."""
    left, right, _, top = ENTRANCE
    edge, head, middle, y = 0.05, 2.10, (left + right) / 2, 0.09
    quarter = (right - left) / 4
    parts = [span((left, 0.04, 0), (left + edge, 0.17, top)), span((right - edge, 0.04, 0), (right, 0.17, top)),
             span((left + edge, 0.04, top - edge), (right - edge, 0.17, top)), span((left + edge, 0.04, head), (right - edge, 0.17, head + 0.07))]
    panes = []
    for x0, x1, z0, z1 in ((left + edge, left + quarter, 0.01, head), (right - quarter, right - edge, 0.01, head),
                           *((left + edge + k * (right - left - 2 * edge) / 4, left + edge + (k + 1) * (right - left - 2 * edge) / 4 - 0.001, head + 0.07, top - edge) for k in range(4))):
        rails, glass = glazed(x0, x1, z0, z1, y + 0.035, 0.03, 0.045)
        parts += rails
        panes.append(glass)
    finish([plain(parts, target, METAL), pane(panes, target, "M_Glass_Frosted"), plain([span((left, 0, -0.02), (right, 0.18, 0.006))], target, CONCRETE)],
           f"SM_{name}_LOD0")
    for part, x0, x1, grip in (("LeafLeft", left + quarter - 0.03, middle - 0.001, -0.09), ("LeafRight", middle + 0.001, right - quarter + 0.03, 0.09)):
        rails, glass = glazed(x0, x1, 0.012, head - 0.004, y - 0.005, 0.03, 0.055, 0.16)
        bar = [span((middle + grip - 0.013, y - 0.055, 0.85), (middle + grip + 0.013, y - 0.030, 1.35)),
               *(span((middle + grip - 0.010, y - 0.032, z), (middle + grip + 0.010, y - 0.004, z + 0.03)) for z in (0.90, 1.27))]
        finish([plain(rails, target, METAL), pane([glass], target, "M_Glass_Frosted"), boards(bar, target, "M_Ink_Dark", 0.003)],
               f"SM_{name}_{part}_LOD0", ((x0 + x1) / 2, y, 0.012))
    colliders(name, [span((left, 0.04, 0), (right, 0.17, top))], target)


def canopy(name, target):
    """The roof over the entrance, with the name of the entrance on its front. The pivot is on the wall, in the middle."""
    half, deep, low = 2.05, 1.70, 2.72
    pieces = [boards([span((-half, -deep, low), (half, 0, low + 0.20))], target, "M_Trim_White", 0.008),
              boards([span((-half - 0.03, -deep - 0.03, low + 0.20), (half + 0.03, 0, low + 0.25))], target, TRIM, 0.006)]
    posts = [span((s * (half - 0.16) - 0.08, -deep + 0.10, 0), (s * (half - 0.16) + 0.08, -deep + 0.26, low)) for s in (-1, 1)]
    pieces.append(boards(posts, target, "M_Trim_White", 0.012, 2))
    sign = block((-0.45, -deep - 0.018, low + 0.005), (0.45, -deep + 0.002, low + 0.195), target)
    prints.project(sign, "canopy", FRONT)
    finish(pieces + [sign], f"SM_{name}_LOD0")
    colliders(name, posts + [span((-half, -deep, low), (half, 0, low + 0.25))], target)


def gate(name, target):
    """The main gate, seen from the school side. Its steel panel slides to the left."""
    pillars = [span((x, -0.02, 0), (x + 0.42, 0.40, 1.95)) for x in (0, 3.18)]
    caps = [span((x - 0.03, -0.05, 1.95), (x + 0.45, 0.43, 2.03)) for x in (0, 3.18)]
    body = surface(build.boxes("Pillars", pillars, target), "M_Tile_Facade", prints.PLASTER_SCALE, bevel=0.006, segments=1)
    plate = block((3.285, -0.036, 1.18), (3.495, -0.018, 1.60), target)
    prints.project(plate, "gate", FRONT)
    rail = plain([span((0.42, 0.16, 0), (3.18, 0.22, 0.012))], target, METAL)
    finish([body, boards(caps, target, CONCRETE, 0.008), plate, rail], f"SM_{name}_LOD0")
    low, high, x0, x1, y = 0.07, GATE_HIGH, 0.44, 3.16, 0.15
    frame = [span((x0, y, low), (x1, y + 0.07, low + 0.08)), span((x0, y, high - 0.07), (x1, y + 0.07, high)),
             span((x0, y, low + 0.08), (x0 + 0.07, y + 0.07, high - 0.07)), span((x1 - 0.07, y, low + 0.08), (x1, y + 0.07, high - 0.07))]
    count = 20
    frame += [span((x - 0.013, y + 0.022, low + 0.08), (x + 0.013, y + 0.048, high - 0.07)) for x in (x0 + 0.07 + (x1 - x0 - 0.14) * (k + 1) / (count + 1) for k in range(count))]
    wheels = [build.lathe("Wheel", [(0.045, -0.018), (0.045, 0.018)], target, (x, y + 0.035, 0.057), (0, 1, 0), 12) for x in (0.75, 2.85)]
    finish([plain(frame, target, FENCE)] + [surface(w, "M_Ink_Dark", bevel=0) for w in wheels], f"SM_{name}_Gate_LOD0", ((x0 + x1) / 2, y + 0.035, 0.012))
    colliders(name, [*pillars, span((0.42, 0.13, 0), (3.18, 0.24, high))], target)


# Scenery. Everything shines with its own color and faces the courtyard.

def inward(mesh, target, material):
    """Make every face point at the eyes of somebody in the courtyard."""
    for face in mesh.faces:
        face.normal_update()
        if face.normal.dot(build.Vector((0, 0, 1.5)) - face.calc_center_median()) < 0:
            face.normal_flip()
    return surface(build.add_object("View", mesh, target), material)


def ring(target, material, radius, step, bottom, top, hide=0.02):
    """A strip all around. top gives the height at a distance along it, and the strip is missing where it has none."""
    mesh, length = build.bmesh.new(), 2 * math.pi * radius
    count = round(length / step)
    columns = []
    for k in range(count):
        angle, height = 2 * math.pi * k / count, top(length * k / count)
        x, y = radius * math.cos(angle), radius * math.sin(angle)
        columns.append((mesh.verts.new((x, y, bottom)), mesh.verts.new((x, y, max(height, bottom + hide))), height > bottom + hide))
    for one, two in zip(columns, columns[1:] + columns[:1]):
        if one[2] or two[2]:
            mesh.faces.new((one[0], two[0], two[1], one[1]))
    build.bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if not v.link_faces], context="VERTS")
    return inward(mesh, target, material)


def crowns(seed, radius, spacing, size, base, share=1.0):
    """Round tops side by side. With a share below 1 some of them are missing."""
    random = np.random.default_rng(seed)
    length = 2 * math.pi * radius
    centers = np.arange(0, length, spacing) + random.uniform(-0.3, 0.3, int(math.ceil(length / spacing))) * spacing
    radii = random.uniform(*size, len(centers))
    heights = np.where(random.uniform(0, 1, len(centers)) < share, random.uniform(-0.2, 0.3, len(centers)) * size[1] + base, -99)

    def top(x):
        gap = np.abs(x - centers)
        gap = np.minimum(gap, length - gap)
        inside = gap < radii
        return float((heights[inside] + np.sqrt(radii[inside] ** 2 - gap[inside] ** 2)).max()) if inside.any() else -99.0
    return top


def trunks(target, radius, angles, high):
    mesh = build.bmesh.new()
    for angle in angles:
        x, y, half = radius * math.cos(angle), radius * math.sin(angle), 0.13
        side = half * math.sin(angle), -half * math.cos(angle)
        mesh.faces.new([mesh.verts.new(c) for c in ((x - side[0], y - side[1], -0.1), (x + side[0], y + side[1], -0.1),
                                                    (x + side[0], y + side[1], high), (x - side[0], y - side[1], high))])
    return inward(mesh, target, "M_View_HouseShade")


def clouds(x):
    result = -99.0
    for number, (middle, scale) in enumerate(((20, 1.1), (95, 1.7), (158, 1.0), (232, 1.5), (310, 1.2), (392, 1.8), (470, 1.1), (545, 1.4))):
        for offset, radius in ((-10, 3.4), (-5, 5.6), (1.5, 7.2), (8, 4.6), (12, 2.8)):
            distance = abs(x - middle - offset * scale)
            if distance < radius * scale:
                result = max(result, 24 + number % 3 * 7 + 0.8 * math.sqrt((radius * scale) ** 2 - distance ** 2))
    return result


def cloud_ring(target):
    """Clouds have a flat base, and each has its own height."""
    radius, step, length = 92, 0.9, 2 * math.pi * 92
    mesh, count, before = build.bmesh.new(), round(length / step), None
    for k in range(count + 1):
        x, angle = length * k / count, 2 * math.pi * k / count
        height = clouds(x)
        column = None
        if height > 0:
            number = min(range(8), key=lambda n: abs(x - (20, 95, 158, 232, 310, 392, 470, 545)[n]))
            base = 24 + number % 3 * 7
            if height > base + 0.05:
                column = [mesh.verts.new((radius * math.cos(angle), radius * math.sin(angle), z)) for z in (base, height)]
        if before and column:
            mesh.faces.new((before[0], column[0], column[1], before[1]))
        before = column
    build.bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if not v.link_faces], context="VERTS")
    return inward(mesh, target, "M_View_Clouds")


def sky(target):
    """A dome from just below the horizon to the top."""
    radius, rows, sides = 110, 12, 40
    mesh = build.bmesh.new()
    rings = []
    for row in range(rows):
        rise = math.radians(-2 + 92 * row / rows)
        rings.append([mesh.verts.new((radius * math.cos(rise) * math.cos(a), radius * math.cos(rise) * math.sin(a), radius * math.sin(rise)))
                      for a in (2 * math.pi * k / sides for k in range(sides))])
    top = mesh.verts.new((0, 0, radius))
    for low, high in zip(rings, rings[1:]):
        for k in range(sides):
            mesh.faces.new((low[k], low[(k + 1) % sides], high[(k + 1) % sides], high[k]))
    for k in range(sides):
        mesh.faces.new((rings[-1][k], rings[-1][(k + 1) % sides], top))
    dome = inward(mesh, target, "M_View_Sky")
    uv0 = dome.data.uv_layers["UV0"].data
    for loop in dome.data.loops:
        place = dome.data.vertices[loop.vertex_index].co
        uv0[loop.index].uv = (0.5 + 0.3 * place.x / radius, 0.002 + 0.996 * max(0, math.asin(min(1, place.z / radius)) / (math.pi / 2)))
    return dome


def houses(target):
    """Simple homes across the street. Each has a bright side, a shaded side and a tiled roof."""
    rng = np.random.default_rng(151)
    bright, shade, roofs = (build.bmesh.new() for _ in range(3))
    for k in range(15):
        angle = math.radians(-24 + 15.2 * k)
        distance, width, deep, high = 33 + rng.uniform(-1.5, 2.5), rng.uniform(5.6, 7.4), 5.0, rng.choice((3.0, 5.2, 5.6))
        turn = angle + math.pi / 2 + rng.uniform(-0.15, 0.15)
        place = build.Matrix.Translation((distance * math.cos(angle), distance * math.sin(angle), -0.11)) @ build.Matrix.Rotation(turn, 4, "Z")
        x, y, peak = width / 2, deep / 2, high + 1.7

        def add(mesh, *corners):
            mesh.faces.new([mesh.verts.new(place @ build.Vector(c)) for c in corners])
        for side in (-1, 1):
            add(bright if side > 0 else shade, (-x, side * y, 0), (x, side * y, 0), (x, side * y, high), (-x, side * y, high))
            add(shade, (side * x, -y, 0), (side * x, y, 0), (side * x, y, high), (side * x, 0, peak), (side * x, -y, high))
            add(roofs, (-x - 0.4, side * (y + 0.5), high - 0.25), (x + 0.4, side * (y + 0.5), high - 0.25), (x + 0.4, 0, peak + 0.12), (-x - 0.4, 0, peak + 0.12))
        for level in range(1 if high < 4 else 2):  # Windows
            for middle in (-0.26, 0.24):
                a, z = middle * width, 0.9 + level * 2.5
                add(shade, (a - 0.8, y + 0.04, z), (a + 0.8, y + 0.04, z), (a + 0.8, y + 0.04, z + 1.2), (a - 0.8, y + 0.04, z + 1.2))
    return [inward(bright, target, "M_View_House"), inward(shade, target, "M_View_HouseShade"), inward(roofs, target, "M_View_Roof")]


def small_cherries(radius):
    """Separate trees with three round tops each. Returns their outline, and where the trunks stand."""
    rng, length = np.random.default_rng(12), 2 * math.pi * radius
    middles = np.arange(3.0, length - 4, 8.2)
    middles += rng.uniform(-1.6, 1.6, len(middles))
    bumps = [(m + side, rng.uniform(1.0, 1.35) * size, 2.5 + lift) for m in middles for side, size, lift in ((-1.3, 1.0, 0), (0.1, 1.25, 0.7), (1.4, 0.95, 0.1))]

    def top(x):
        tops = [z + math.sqrt(r * r - (x - c) ** 2) for c, r, z in bumps if abs(x - c) < r]
        return max(tops, default=-99.0)
    return top, [m / radius for m in middles]


def view(name, target):
    """The neighborhood in all directions. The pivot is on the ground in the middle of the courtyard."""
    def disc(radius, z, material):
        mesh = build.bmesh.new()
        mesh.faces.new([mesh.verts.new((radius * math.cos(a), radius * math.sin(a), z)) for a in (2 * math.pi * k / 48 for k in range(48))])
        return inward(mesh, target, material)
    road = build.bmesh.new()  # A street outside the gate and the long fence
    for low, high in (((-60, 15.2), (60, 20.2)), ((12.4, -60), (17.4, 15.2))):
        road.faces.new([road.verts.new((*p, -0.08)) for p in (low, (high[0], low[1]), high, (low[0], high[1]))])
    cherries, stems = small_cherries(27.5)
    pieces = [sky(target), cloud_ring(target), disc(75, -0.11, "M_View_Ground"), inward(road, target, "M_View_Road"),
              ring(target, "M_View_Hills", 74, 2.2, -0.2, lambda x: 9 + 3.4 * math.sin(x * 2 * math.pi * 4 / 465 + 0.6) + 1.5 * math.sin(x * 2 * math.pi * 11 / 465 + 2)),
              ring(target, "M_View_TreesFar", 50, 0.8, -0.2, crowns(5, 50, 4.2, (2.4, 3.8), 2.4)),
              ring(target, "M_View_TreesNear", 40, 0.5, -0.2, crowns(8, 40, 4.0, (1.6, 2.8), 1.8, 0.75)),
              ring(target, "M_View_Blossom", 27.5, 0.35, 1.5, cherries), trunks(target, 27.6, stems, 1.7),
              *houses(target)]
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-0.5, -0.5, -0.5), (0.5, 0.5, -0.4))], target)


PREFIX = "nd.arch.school."
BUILDERS = {
    f"{PREFIX}wall_facade_180": facade, f"{PREFIX}wall_facade_window_180": facade_window, f"{PREFIX}wall_facade_entrance_360": facade_entrance,
    f"{PREFIX}wall_parapet_180": parapet, f"{PREFIX}wall_fence_180": fence,
    f"{PREFIX}floor_paving_180": lambda n, t: ground(n, t, "M_Paving"), f"{PREFIX}floor_grass_180": lambda n, t: ground(n, t, "M_Grass"),
    f"{PREFIX}floor_curb_180": curb, f"{PREFIX}door_entrance": door_entrance, f"{PREFIX}canopy_entrance": canopy,
    f"{PREFIX}gate_main": gate, f"{PREFIX}view_town": view}


if __name__ == "__main__":
    build_all(BUILDERS)
