# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the scenery outside the school windows: schoolyard, trees, hills and clouds.

blender --background --python-exit-code 1 --python tools/blender/build_school_view.py

It is a half circle of flat shapes, seen from the second floor. The pivot is on the floor of the room,
in the middle of the window wall, and the view is behind it, at +Y. Everything stays below the path of the sun.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402

import nd_build as build  # noqa: E402
import school_materials  # noqa: E402, F401
from home_parts import build_all, colliders, finish, span, surface  # noqa: E402

GROUND = -4.0


def band(target, material, radius, step, bottom, top):
    """A strip that follows the half circle. top gives the height at a distance along it."""
    mesh = build.bmesh.new()
    count = round(math.pi * radius / step)
    columns = []
    for k in range(count + 1):
        angle, height = math.pi * k / count, max(top(math.pi * radius * k / count), bottom)
        x, y = radius * math.cos(angle), radius * math.sin(angle)
        columns.append([mesh.verts.new((x, y, bottom)), mesh.verts.new((x, y, height)), height > bottom + 1e-3])
    for left, right in zip(columns, columns[1:]):
        corners = [left[0], right[0]] + ([right[1]] if right[2] else []) + ([left[1]] if left[2] else [])
        if len(corners) > 2:
            mesh.faces.new(corners)
    return shape(mesh, target, material)


def shape(mesh, target, material):
    for face in mesh.faces:  # Everything faces the room.
        face.normal_update()
        middle = face.calc_center_median()
        if face.normal.dot(build.Vector((0, 0, 2)) - middle) < 0:
            face.normal_flip()
    build.bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if not v.link_faces], context="VERTS")
    return surface(build.add_object("View", mesh, target), material)


def crowns(seed, length, spacing, size, base):
    """Round tree tops or clouds side by side."""
    random = np.random.default_rng(seed)
    centers = np.arange(0, length + spacing, spacing)
    centers += random.uniform(-0.3, 0.3, len(centers)) * spacing
    radii = random.uniform(*size, len(centers))
    heights = random.uniform(-0.25, 0.25, len(centers)) * size[1] + base

    def top(x):
        inside = np.abs(x - centers) < radii
        tops = heights[inside] + np.sqrt(radii[inside] ** 2 - (x - centers[inside]) ** 2)
        return float(tops.max()) if inside.any() else GROUND
    return top


def clouds(x):
    """Each cloud is a few round tops over a flat base."""
    result = -99.0
    for middle, scale in ((38, 1.0), (82, 1.5), (128, 0.9), (170, 1.4), (214, 1.1)):
        for offset, radius in ((-7, 2.6), (-3, 4.2), (2, 5.2), (6.5, 3.2)):
            distance = abs(x - middle - offset * scale)
            if distance < radius * scale:
                result = max(result, 11 + 0.75 * math.sqrt((radius * scale) ** 2 - distance ** 2))
    return result


def view(name, target):
    yard = build.bmesh.new()
    rim = [yard.verts.new((62 * math.cos(math.pi * k / 24), 0.3 + 62 * math.sin(math.pi * k / 24), GROUND)) for k in range(25)]
    yard.faces.new(rim)
    pieces = [
        shape(yard, target, "M_View_Ground"),
        band(target, "M_View_Clouds", 78, 0.6, 11, clouds),
        band(target, "M_View_Hills", 60, 1.5, GROUND,
             lambda x: 4.2 + 2.2 * math.sin(x * 0.045 + 0.6) + 1.1 * math.sin(x * 0.11 + 2)),
        band(target, "M_View_TreesFar", 40, 0.5, GROUND, crowns(5, 126, 3.2, (2.0, 3.2), -1.0)),
        band(target, "M_View_TreesNear", 24, 0.3, GROUND, crowns(8, 76, 3.0, (1.6, 2.6), -1.9)),
    ]
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((-62, 0.3, GROUND - 0.1), (62, 62, GROUND))], target)


BUILDERS = {"nd.arch.school.view_outside": view}


if __name__ == "__main__":
    build_all(BUILDERS)
