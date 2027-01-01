# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the ceiling light, curtains, notices, chalk and the writing on the blackboard.
Paint the textures first with school_materials.py and school_print.py.

blender --background --python-exit-code 1 --python tools/blender/build_school_props.py [-- <id> ...]

- The curtains use the same position as the window wall.
- The notices use the same position as the notice board, and the writing the same as the blackboard.
- The pivot of the ceiling light is on the ceiling.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

import home_materials as shared  # noqa: E402
import nd_build as build  # noqa: E402
import nd_text  # noqa: E402
from build_small_props import FRONT, block, rod  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402
from home_print import FONT, SIZE  # noqa: E402
from school_print import REGIONS, project  # noqa: E402

METAL = "M_Metal_Aluminum"


def printed(obj, region, view=None, other="paper", bevel=0.0):
    build.soften(obj, bevel, 1)
    project(obj, region, view, other)
    return obj


def ceiling_light(name, target):
    half_x, half_y = 0.62, 0.13
    base = boards([span((-half_x, -half_y, -0.030), (half_x, half_y, 0))], target, "M_Ceramic_White", 0.006, 2)
    outline = [(-0.105, -0.028), (-0.105, -0.050), (-0.085, -0.066), (0.085, -0.066), (0.105, -0.050), (0.105, -0.028)]
    panel = surface(build.prism("Panel", outline, -half_x + 0.02, half_x - 0.02, target), "M_Light_Panel", bevel=0.004)
    finish([base, panel], f"SM_{name}_LOD0")
    colliders(name, [span((-half_x, -half_y, -0.066), (half_x, half_y, 0))], target)


def curtain(name, target):
    """Drawn back to both sides, where it meets the curtain of the next window."""
    rail_y, top, low = -0.085, 2.80, 0.80
    pieces = [rod((0.0, rail_y, top), (1.8, rail_y, top), 0.010, target, METAL)]
    pieces.append(boards([span((x - 0.010, rail_y, top - 0.010), (x + 0.010, 0, top + 0.010)) for x in (0.30, 1.50)],
                         target, METAL, 0.003))
    sides = ((0.004, 0.0), (1.566, 1.3))
    for start, phase in sides:
        columns, rows = 30, []
        for z in (low, 1.30, 1.85, 2.40, top):
            loose = 1 + 0.25 * (1 - (z - low) / (top - low))
            rows.append([(start + 0.23 * k / columns, rail_y + loose * (
                0.026 * math.sin(k / columns * math.pi * 9 + phase) + 0.005 * math.sin(k / columns * 19 + phase)), z)
                for k in range(columns + 1)])
        pieces.append(surface(build.sheet("Cloth", rows, 0.004, target), "M_Cloth_Cream", shared.PAINT_SCALE, bevel=0))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span((start, rail_y - 0.035, low), (start + 0.23, rail_y + 0.035, top)) for start, _ in sides], target)


def notices(name, target, sheets):
    """Paper on the felt of a notice board. Each sheet has a region, a middle and a small turn in degrees."""
    pieces = []
    for region, x, z, turn in sheets:
        width, height = (v / SIZE for v in REGIONS[region][2:])
        paper = printed(block((-width / 2, -0.0008, -height / 2), (width / 2, 0.0008, height / 2), target), region, FRONT)
        paper.data.transform(Matrix.Translation((x, -0.0134, z)) @ Matrix.Rotation(math.radians(turn), 4, "Y"))
        pieces.append(paper)
    finish(pieces, f"SM_{name}_LOD0")
    points = [v.co for v in target.objects[f"SM_{name}_LOD0"].data.vertices]
    colliders(name, [span(*(tuple(f(p[i] for p in points) for i in range(3)) for f in (min, max)))], target)


def board_writing(name, target):
    """Chalk letters as flat shapes, so they stay sharp and another text needs no texture."""
    font = bpy.data.fonts.load(str(FONT))
    mesh = build.bmesh.new()

    def write(text, x, z, size, y=-0.0192):
        triangles = nd_text.outline(font, text, 2) * size
        middle = (triangles.min(axis=(0, 1)) + triangles.max(axis=(0, 1))) / 2
        for triangle in triangles:
            corners = [mesh.verts.new((x + p[0] - middle[0], y, z + p[1] - middle[1])) for p in triangle]
            face = mesh.faces.new(corners)
            face.normal_update()
            if face.normal.y > 0:
                face.normal_flip()

    write("おはようございます", -0.15, 0.10, 0.20)
    for column, text in enumerate(("四月七日水曜日", "日直")):  # Date and duty stand on the right edge.
        for k, letter in enumerate(text):
            write(letter, 1.62 - column * 0.13, 0.45 - k * 0.105, 0.085, -0.0190)
    build.bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-5)
    build.bmesh.ops.dissolve_degenerate(mesh, edges=mesh.edges, dist=3e-4)
    finish([surface(build.add_object("Chalk", mesh, target), "M_Chalk_White")], f"SM_{name}_LOD0")
    colliders(name, [span((-1.2, -0.0196, -0.5), (1.7, -0.0188, 0.5))], target)


def chalk_set(name, target):
    """Sticks of chalk that lie in the tray of the blackboard."""
    pieces = []
    for x, y, color, length, turn in ((-0.085, 0.004, "white", 0.070, 4), (-0.004, -0.006, "white", 0.052, -9),
                                      (0.062, 0.006, "pink", 0.060, 6), (0.130, -0.003, "yellow", 0.064, -3)):
        stick = build.lathe("Chalk", [(0.0045, 0), (0.0050, 0.001), (0.0050, length)], target, (-length / 2, 0, 0.0050 * math.cos(math.pi / 8)),
                            (1, 0, 0), 8)
        stick.data.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))
        pieces.append(printed(stick, color))
    finish(pieces, f"SM_{name}_LOD0")
    low = min(v.co.z for v in target.objects[f"SM_{name}_LOD0"].data.vertices)
    target.objects[f"SM_{name}_LOD0"].data.transform(Matrix.Translation((0, 0, -low)))
    colliders(name, [span((-0.122, -0.014, 0), (0.164, 0.014, 0.010))], target)


def eraser(name, target):
    felt = printed(block((-0.075, -0.026, 0), (0.075, 0.026, 0.022), target), "white", bevel=0.002)
    back = printed(block((-0.078, -0.028, 0.021), (0.078, 0.028, 0.036), target), "navy", bevel=0.004)
    finish([felt, back], f"SM_{name}_LOD0")
    colliders(name, [span((-0.078, -0.028, 0), (0.078, 0.028, 0.036))], target)


PREFIX = "nd.prop.school."
SHEETS_A = [("club", -0.56, 0.03, -0.8), ("timetable", 0.0, 0.17, 0.6), ("goal", 0.50, 0.12, -0.5)]
SHEETS_B = [("kana", -0.47, 0.13, 0.5), ("library", 0.06, 0.08, -0.9), ("duty", 0.50, 0.12, 0.8)]
BUILDERS = {
    f"{PREFIX}ceiling_light": ceiling_light,
    f"{PREFIX}curtain_classroom": curtain,
    f"{PREFIX}notices_a": lambda n, t: notices(n, t, SHEETS_A),
    f"{PREFIX}notices_b": lambda n, t: notices(n, t, SHEETS_B),
    f"{PREFIX}board_writing": board_writing,
    f"{PREFIX}chalk_set": chalk_set,
    f"{PREFIX}blackboard_eraser": eraser,
}


if __name__ == "__main__":
    build_all(BUILDERS)
