# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the school furniture. Paint the textures first with school_materials.py.

blender --background --python-exit-code 1 --python tools/blender/build_school_furniture.py [-- <id> ...]

Standing pieces are on z = 0 around their center, with the side of the user toward -Y.
The blackboard and the notice board hang on a wall: their back is at y = 0 and their pivot in the middle.
A classroom has 30 desks and 30 chairs, so each of them uses only two materials.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Vector  # noqa: E402

import home_materials as shared  # noqa: E402
import nd_build as build  # noqa: E402
import school_materials as school  # noqa: E402
from build_home_furniture import mirrored, wood  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402

# The desks and chairs are warmer than the floor and the walls, so that they stand out.
METAL, DESK_WOOD, WALL_WOOD = "M_Metal_Aluminum", "M_Wood_Light", "M_Wood_Pale"
DESK_TOP, SEAT = 0.70, 0.42  # Meters. Common for students of about 1.65 m


def rounded(path, radius, steps=3):
    """Replace every corner of a path by a short curve."""
    points = [Vector(p) for p in path]
    result = [points[0]]
    for before, corner, after in zip(points, points[1:], points[2:]):
        first, last = (corner + (p - corner).normalized() * radius for p in (before, after))
        for k in range(steps + 1):
            t = k / steps
            result.append(first * (1 - t) ** 2 + corner * 2 * t * (1 - t) + last * t ** 2)
    return result + [points[-1]]


def tube(path, target, radius=0.011, bend=0.04, sides=8, material=METAL):
    """A steel tube along a path that lies in one plane."""
    points = rounded(path, bend)
    steps = [(b - a).normalized() for a, b in zip(points, points[1:])]
    turn = next((a.cross(b) for a, b in zip(steps, steps[1:]) if a.cross(b).length > 1e-4), None)
    normal = (turn or steps[0].orthogonal()).normalized()
    mesh, rings = build.bmesh.new(), []
    for k, point in enumerate(points):
        along = (steps[max(k - 1, 0)] + steps[min(k, len(steps) - 1)]).normalized()
        across = along.cross(normal)
        angles = [2 * build.math.pi * (n + 0.5) / sides for n in range(sides)]
        rings.append([mesh.verts.new(point + radius * (build.math.cos(a) * normal + build.math.sin(a) * across)) for a in angles])
    for low, high in zip(rings, rings[1:]):
        for n in range(sides):
            mesh.faces.new((low[n], low[(n + 1) % sides], high[(n + 1) % sides], high[n]))
    mesh.faces.new(rings[0])
    mesh.faces.new(rings[-1])
    build.bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces)
    return surface(build.add_object("Tube", mesh, target), material, bevel=0)


def foot(x, y, target, radius=0.015):
    return surface(build.lathe("Foot", [(radius, 0), (radius, 0.022), (radius - 0.003, 0.026)], target, (x, y, 0), sides=10),
                   METAL, bevel=0)


def student_desk(name, target):
    half, deep, leg = 0.325, 0.225, (0.285, 0.185)
    pieces = [wood([span((-half, -deep, DESK_TOP - 0.022), (half, deep, DESK_TOP))], target, 0.006, DESK_WOOD)]
    under = DESK_TOP - 0.022 - 0.0125
    for x in (-leg[0], leg[0]):
        pieces.append(tube([(x, -leg[1], 0.004), (x, -leg[1], under), (x, leg[1], under), (x, leg[1], 0.004)], target, 0.0125))
        pieces.append(tube([(x, -leg[1], 0.10), (x, leg[1], 0.10)], target, 0.009))
        pieces += [foot(x, y, target) for y in (-leg[1], leg[1])]
    pieces.append(tube([(-leg[0], leg[1], 0.26), (leg[0], leg[1], 0.26)], target, 0.009))
    low, high, edge = 0.548, DESK_TOP - 0.022, 0.262
    tray = [span((-edge, -0.195, low), (edge, 0.165, low + 0.004)), span((-edge, 0.161, low + 0.004), (edge, 0.165, high))]
    tray += mirrored((edge - 0.004, -0.195, low + 0.004), (edge, 0.161, high))
    pieces.append(surface(build.boxes("Tray", tray, target), METAL))  # Flush plates without a bevel, so no seam shows.
    hook = [(leg[0] + 0.010, -0.04, 0.640), (leg[0] + 0.030, -0.04, 0.600), (leg[0] + 0.040, -0.04, 0.625)]  # For the bag
    pieces.append(tube(hook, target, 0.0035, 0.010, 6))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-half, -deep, 0), (half, deep, DESK_TOP))], target)


def student_chair(name, target):
    rail, back = SEAT - 0.023, (0.145, 0.215, 0.765)  # Height of the seat frame; back posts: bottom y, top y, top z
    lean = (back[1] - back[0]) / (back[2] - rail)
    pieces = []
    for x in (-0.170, 0.170):
        pieces.append(tube([(x, -0.170, 0.004), (x, -0.170, rail), (x, back[0], rail), (x, *back[1:])], target))
        pieces.append(tube([(x, 0.105, rail), (x, 0.185, 0.004)], target))
        pieces.append(tube([(x, -0.170, 0.14), (x, 0.157, 0.14)], target, 0.008))
        pieces += [foot(x, y, target, 0.0135) for y in (-0.170, 0.185)]
    pieces += [tube([(-0.170, y, z), (0.170, y, z)], target, 0.008) for y, z in ((-0.130, rail), (0.100, rail), (0.157, 0.14))]

    # Bent plywood: the seat dips a little, and the back curves around the body.
    low, high = rail + 0.009, SEAT
    dip = [(-0.195, -0.010), (-0.170, -0.001), (-0.10, 0), (0.0, -0.004), (0.08, -0.004), (0.165, 0.004)]
    outline = [(y, low + d) for y, d in dip] + [(y, high + d) for y, d in reversed(dip)]
    pieces.append(surface(build.prism("Seat", outline, -0.190, 0.190, target), DESK_WOOD, shared.WOOD_SCALE, True, 0.004))
    middle = 0.690
    edge = back[0] + (middle - rail) * lean - 0.011 - 0.012
    steps = [k / 8 * 2 - 1 for k in range(9)]
    front = [(u * 0.190, edge + 0.022 * (1 - u * u)) for u in steps]
    slat = build.prism("Back", front + [(x, y + 0.012) for x, y in reversed(front)], middle - 0.075, middle + 0.075, target, "z")
    for vertex in slat.data.vertices:
        vertex.co.y += (vertex.co.z - middle) * lean
    pieces.append(surface(slat, DESK_WOOD, shared.WOOD_SCALE, True, 0.004))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-0.19, -0.19, 0), (0.19, 0.19, SEAT)), span((-0.19, 0.15, SEAT), (0.19, 0.23, 0.77))], target)


def teacher_desk(name, target):
    """A standing desk. The closed side faces the class, and the teacher has a drawer and a shelf."""
    half, deep, top, thick = 0.50, 0.25, 0.90, 0.022
    parts = [span((-half - 0.015, -deep - 0.015, top - 0.026), (half + 0.015, deep + 0.015, top))]
    parts += mirrored((half - thick, -deep, 0), (half, deep, top - 0.026))
    parts += [span((-half + thick, deep - 0.030, 0.06), (half - thick, deep - 0.012, top - 0.026)),
              span((-half + thick, -deep + 0.02, 0.06), (half - thick, deep - 0.030, 0.08)),
              span((-half + thick, -deep + 0.02, 0.40), (half - thick, deep - 0.030, 0.42)),
              span((-half + thick, -deep + 0.02, 0.715), (half - thick, deep - 0.030, 0.730))]
    finish([wood(parts, target, 0.006, DESK_WOOD)], f"SM_{name}_LOD0")

    x, low, high = half - thick - 0.003, 0.735, top - 0.030
    front = wood([span((-x, -deep, low), (x, -deep + 0.018, high))], target, 0.004, DESK_WOOD)
    box = mirrored((x - 0.022, -deep + 0.018, low + 0.006), (x - 0.010, 0.19, high - 0.03))
    box += [span((-x + 0.022, 0.178, low + 0.006), (x - 0.022, 0.19, high - 0.03)),
            span((-x + 0.022, -deep + 0.018, low + 0.006), (x - 0.022, 0.178, low + 0.014))]
    sides = surface(build.boxes("Tray", box, target), DESK_WOOD, shared.WOOD_SCALE, True)
    z = (low + high) / 2
    handle = boards([((0.14, 0.010, 0.012), (0, -deep - 0.022, z)),
                     *(((0.010, 0.020, 0.010), (s * 0.06, -deep - 0.009, z)) for s in (-1, 1))], target, METAL, 0.003)
    finish([front, sides, handle], f"SM_{name}_Drawer_LOD0", (0, -deep, low))
    colliders(name, [span((-half - 0.015, -deep - 0.015, 0), (half + 0.015, deep + 0.015, top))], target)


def hanging_frame(half_x, half_z, edge, depth):
    """Four boards around a surface on a wall."""
    return [span((-half_x, -depth, half_z - edge), (half_x, 0, half_z)), span((-half_x, -depth, -half_z), (half_x, 0, -half_z + edge)),
            *mirrored((half_x - edge, -depth, -half_z + edge), (half_x, 0, half_z - edge))]


def blackboard(name, target):
    x, z, edge = 1.80, 0.60, 0.035
    board = surface(build.boxes("Board", [span((-x + edge, -0.018, -z + edge), (x - edge, -0.002, z - edge))], target),
                    "M_Blackboard_Green", school.BLACKBOARD_SCALE)
    tray = [span((-x, -0.100, -z + 0.004), (x, -0.032, -z + 0.014)), span((-x, -0.108, -z + 0.004), (x, -0.100, -z + 0.030))]
    finish([board, boards(hanging_frame(x, z, edge, 0.032) + tray, target, METAL, 0.003)], f"SM_{name}_LOD0")
    colliders(name, [span((-x, -0.032, -z), (x, 0, z))], target)


def notice_board(name, target):
    x, z, edge = 0.90, 0.45, 0.030
    felt = surface(build.boxes("Felt", [span((-x + edge, -0.012, -z + edge), (x - edge, -0.002, z - edge))], target),
                   "M_Cloth_Green", shared.PAINT_SCALE)
    finish([felt, wood(hanging_frame(x, z, edge, 0.022), target, 0.004, WALL_WOOD)], f"SM_{name}_LOD0")
    colliders(name, [span((-x, -0.022, -z), (x, 0, z))], target)


def lockers(name, target):
    """Ten open boxes, so three pieces are enough for 30 students."""
    half, deep, top, thick = 0.90, 0.20, 0.90, 0.020
    step = (2 * half - thick) / 5
    parts = [span((-half - 0.008, -deep - 0.008, top - 0.026), (half + 0.008, deep, top)),
             span((-half, deep - 0.012, 0.06), (half, deep - 0.002, top - 0.026)),
             span((-half + thick, -deep + 0.025, 0), (half - thick, -deep + 0.045, 0.06))]
    edges = [-half + k * step for k in range(6)]
    parts += [span((x, -deep, 0 if k in (0, 5) else 0.06 + thick), (x + thick, deep - 0.012, top - 0.026)) for k, x in enumerate(edges)]
    parts.append(span((-half + thick, -deep, 0.06), (half - thick, deep - 0.012, 0.06 + thick)))
    parts += [span((x + thick, -deep + 0.004, 0.465), (x + step, deep - 0.012, 0.465 + thick)) for x in edges[:-1]]
    finish([wood(parts, target, 0.005, WALL_WOOD)], f"SM_{name}_LOD0")
    colliders(name, [span((-half, -deep, 0), (half, deep, top))], target)


PREFIX = "nd.prop.school."
BUILDERS = {
    f"{PREFIX}desk_student": student_desk,
    f"{PREFIX}chair_student": student_chair,
    f"{PREFIX}desk_teacher": teacher_desk,
    f"{PREFIX}blackboard": blackboard,
    f"{PREFIX}notice_board": notice_board,
    f"{PREFIX}lockers_open": lockers,
}


if __name__ == "__main__":
    build_all(BUILDERS)
