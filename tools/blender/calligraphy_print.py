# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Printed surfaces of the calligraphy club: one texture for works on paper, and one for tools, notices and practice sheets.
It also paints the tatami.

Run it to paint the textures again:
blender --background --python-exit-code 1 --python tools/blender/calligraphy_print.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import home_materials as shared  # noqa: E402
import home_print  # noqa: E402
import school_materials  # noqa: E402, F401
from home_print import FONT, INK, SIZE, box, disc  # noqa: E402
from nd_paths import ROOT  # noqa: E402
from nd_text import draw, fill, outline  # noqa: E402

BRUSH_FONT = ROOT / "art/fonts/YujiBoku-Regular.ttf"  # Open font, see licenses/third-party-register.md
WORKS, TOOLS, TATAMI = "T_PrintWorks_BaseColor", "T_PrintCalligraphy_BaseColor", "T_Tatami_BaseColor"
shared.MATERIALS.update({"M_Print_Works": dict(maps=[WORKS], roughness=0.90), "M_Print_Calligraphy": dict(maps=[TOOLS], roughness=0.60),
                         "M_Tatami": dict(maps=[TATAMI], roughness=0.90)})
TATAMI_SCALE = 1 / 0.9  # Repeats per meter

PAPER, BLACK, SEAL = (0.95, 0.94, 0.90), (0.10, 0.095, 0.10), (0.76, 0.24, 0.20)
RED, BLUE, GREEN, YELLOW = (0.78, 0.36, 0.32), (0.40, 0.55, 0.70), (0.46, 0.62, 0.55), (0.92, 0.78, 0.48)
NATURE, DREAMS = "花山川空友", "夢海春光月"  # One letter per sheet
ONCE, PROGRESS, SPIRIT, LARGE = "一期一会", "日進月歩", "一筆入魂", "春の海"

# Works are seen from further away than things in the hand, so they use fewer pixels per meter.
FAR_SCALE, NEAR_SCALE = 520, 1024
WORK_REGIONS = {
    "banner": (0, 0, 988, 494), **{letter: (k % 5 * 130, 498 + k // 5 * 178, 126, 174) for k, letter in enumerate(NATURE + DREAMS)},
    "once": (656, 498, 172, 520), "progress": (834, 498, 172, 520), "large": (0, 856, 648, 164)}
COLORS = {"ink": (0.11, 0.10, 0.115), "stone": (0.27, 0.27, 0.29), "white": PAPER, "bamboo": (0.80, 0.66, 0.42), "bristle": (0.88, 0.80, 0.66),
          "red": RED, "blue": BLUE, "green": GREEN, "gold": (0.82, 0.66, 0.34), "brown": (0.44, 0.29, 0.20), "wine": (0.48, 0.20, 0.21), "steel": (0.60, 0.62, 0.63)}
TOOL_REGIONS = {
    "strokes": (0, 0, 218, 309), "posture": (222, 0, 218, 309), "club": (444, 0, 218, 309), "sign": (666, 0, 104, 374),
    "sheet_ei": (774, 0, 249, 342), "sheet_hana": (774, 346, 249, 342), "sheet_blank": (774, 692, 249, 330),
    **{name: (k % 7 * 102, 400 + k // 7 * 102, 98, 98) for k, name in enumerate(COLORS)},
    "label_ink": (0, 610, 60, 100), "label_paper": (64, 610, 200, 60)}
FAR = {"strokes", "posture", "club", "sign"}
STROKES = ("点", "横", "たて", "はね", "右上はらい", "左はらい", "短いはらい", "右はらい")  # The eight strokes of 永, in writing order


def middle(region):
    x, y, width, height = region
    return x + width / 2, y + height / 2


def seal(canvas, font, x, y, size):
    """A red name seal, as at the end of every finished work."""
    fill(canvas, box(x - size / 2, y - size / 2, size, size), SEAL)
    draw(canvas, font, "書", (x, y), size * 0.72, PAPER)


def paint_works():
    brush = bpy.data.fonts.load(str(BRUSH_FONT))
    canvas = np.ones((SIZE, SIZE, 3)) * PAPER

    x, y, width, height = WORK_REGIONS["banner"]
    for k, letter in enumerate(SPIRIT):
        draw(canvas, brush, letter, (x + 135 + k * 228, y + height / 2 + (8, -6, 4, -4)[k]), 290, BLACK)
    seal(canvas, brush, x + width - 30, y + 46, 40)
    for letter in NATURE + DREAMS:
        x, y = middle(WORK_REGIONS[letter])
        draw(canvas, brush, letter, (x + 3, y + 12), 142, BLACK)
        seal(canvas, brush, x - 49, y - 73, 15)
    for name, text in (("once", ONCE), ("progress", PROGRESS)):
        x, y = middle(WORK_REGIONS[name])
        draw(canvas, brush, text, (x, y + 22), 118, BLACK, vertical=True)
        seal(canvas, brush, x - 60, y - 234, 26)
    x, y, width, height = WORK_REGIONS["large"]
    for k, letter in enumerate(LARGE):  # The writer stands at the left end of the sheet, so the letters lie on their side.
        shape = outline(brush, letter) * 180
        shape = np.stack([shape[..., 1], -shape[..., 0]], axis=-1)
        low, high = shape.min(axis=(0, 1)), shape.max(axis=(0, 1))
        fill(canvas, shape + np.array([x + width - 110 - k * 190, y + height / 2]) - (low + high) / 2, BLACK)
    return shared.tint(canvas, shared.noise(np.random.default_rng(91), SIZE, 22, 14) * 0.010)


def paint_tools():
    font, brush = (bpy.data.fonts.load(str(f)) for f in (FONT, BRUSH_FONT))
    canvas = np.ones((SIZE, SIZE, 3)) * PAPER
    for name, color in COLORS.items():
        fill(canvas, box(*TOOL_REGIONS[name]), color)

    def heading(region, text, color):
        x, y, width, height = TOOL_REGIONS[region]
        fill(canvas, box(x, y + height - 50, width, 50), color)
        draw(canvas, font, text, (x + width / 2, y + height - 25), 30, PAPER)
        return x + width / 2, y

    x, y = heading("strokes", "永字八法", GREEN)
    draw(canvas, brush, "永", (x, y + 180), 150, BLACK)
    for number, (dx, dy) in enumerate(((-34, 62), (-46, 36), (19, -36), (-26, -46), (-62, 14), (-66, -34), (54, 34), (66, -30)), 1):
        fill(canvas, disc(x + dx, y + 180 + dy, 9, 20), RED)
        draw(canvas, font, str(number), (x + dx, y + 180 + dy), 13, PAPER)
    for k, name in enumerate(STROKES):
        fill(canvas, disc(x - 92 + k // 4 * 92, y + 84 - k % 4 * 23, 8, 20), RED)
        draw(canvas, font, str(k + 1), (x - 92 + k // 4 * 92, y + 84 - k % 4 * 23), 12, PAPER)
        draw(canvas, font, name, (x - 52 + k // 4 * 102, y + 84 - k % 4 * 23), 16, INK)

    x, y = heading("posture", "正しい書き方", BLUE)
    for k, line in enumerate(("せすじをのばす", "ふでを立てる", "左手で紙をおさえる", "ゆっくり書く")):
        fill(canvas, disc(x - 92, y + 222 - k * 52, 7, 20), (RED, YELLOW, GREEN, BLUE)[k])
        draw(canvas, font, line, (x + 10, y + 222 - k * 52), min(22, 172 / len(line)), INK)
    x, y = heading("club", "書道部", RED)
    for text, at, size, color in (("月・水・金", 222, 32, INK), ("午後四時から六時", 176, 21, INK), ("だれでもどうぞ", 128, 23, BLUE), ("部員募集中", 62, 34, RED)):
        draw(canvas, font, text, (x, y + at), size, color)
    fill(canvas, box(x - 92, y + 98, 184, 3), YELLOW)

    fill(canvas, box(*TOOL_REGIONS["sign"]), (0.76, 0.60, 0.40))
    x, y, width, height = TOOL_REGIONS["sign"]
    rng = np.random.default_rng(97)
    for _ in range(40):  # Wood grain
        fill(canvas, box(x + rng.uniform(1, width - 4), y, rng.uniform(1, 3), height), np.array((0.76, 0.60, 0.40)) * rng.uniform(0.93, 1.04))
    draw(canvas, brush, "書道部", (x + width / 2, y + height / 2), 98, BLACK, vertical=True)

    for region, letter in (("sheet_ei", "永"), ("sheet_hana", "花")):
        x, y = middle(TOOL_REGIONS[region])
        draw(canvas, brush, letter, (x, y + 2), 270, BLACK)
    x, y, width, height = TOOL_REGIONS["label_ink"]
    fill(canvas, box(x, y, width, height), YELLOW)
    draw(canvas, brush, "墨汁", (x + width / 2, y + height / 2), 42, BLACK, vertical=True)
    x, y, width, height = TOOL_REGIONS["label_paper"]
    fill(canvas, box(x, y, width, height), BLUE)
    draw(canvas, font, "半紙", (x + width / 2, y + height / 2), 40, PAPER)
    return shared.tint(canvas, shared.noise(np.random.default_rng(93), SIZE, 26, 18) * 0.010)


def paint_tatami(px=512, rows=64):
    """Woven rush. The ridges run along the mat, about 14 mm apart."""
    rng = np.random.default_rng(95)
    ridge = np.cos(2 * np.pi * rows * (np.arange(px) + 0.5) / px)[:, None] * 0.030
    strands = shared.noise(rng, px, 0.8, 5) * 0.022
    return shared.tint((0.75, 0.73, 0.54), ridge + strands + shared.noise(rng, px, 50, 30) * 0.018, (1, 0.95, 1.2))


def project(obj, region: str, view=None, other: str = "white") -> None:
    """Material and UV0 from a print texture. Faces along view show the region, and the sides show the other color.

    The print keeps its true size, and gets smaller only where a piece is larger than its region. So no neighbor shows at the ends.
    """
    far = region in WORK_REGIONS
    regions = WORK_REGIONS if far else TOOL_REGIONS
    data = obj.data
    data.materials.append(shared.get("M_Print_Works" if far else "M_Print_Calligraphy"))
    uv0 = data.uv_layers.new(name="UV0")
    points = np.array([v.co for v in data.vertices])
    center, extent = (points.max(axis=0) + points.min(axis=0)) / 2, np.ptp(points, axis=0)
    for face in data.polygons:
        name = region if far or view is None or abs(face.normal.dot(view)) > 0.5 else other
        x, y, width, height = regions[name]
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        u, v = [i for i in range(3) if i != axis]
        scale = math.inf if name.startswith("label_") else FAR_SCALE if far or name in FAR else NEAR_SCALE
        scale = min([scale] + [0.98 * room / extent[i] for i, room in ((u, width), (v, height)) if extent[i] > 0])
        for loop in face.loop_indices:
            place = (points[data.loops[loop].vertex_index] - center) * scale
            uv0.data[loop].uv = ((x + width / 2 + place[u]) / SIZE, (y + height / 2 + place[v]) / SIZE)


if __name__ == "__main__":
    home_print.paint_texture(WORKS, paint_works)
    home_print.paint_texture(TOOLS, paint_tools)
    shared.paint_textures({TATAMI: paint_tatami})
