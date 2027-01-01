# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Printed surfaces of the small props: book covers, labels and the clock face.

All text sits on one texture, so another language only needs another version of it.
Run it to paint the texture again:
blender --background --python-exit-code 1 --python tools/blender/home_print.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import home_materials as shared  # noqa: E402
import nd_build as build  # noqa: E402
import nd_text  # noqa: E402
from nd_paths import ROOT  # noqa: E402

FONT = ROOT / "art/fonts/ZenMaruGothic-Medium.ttf"  # Open font, see licenses/third-party-register.md
TEXTURE = "T_PrintHome_BaseColor"
SIZE = 1024  # Pixels for one meter

COLORS = {"red": (0.80, 0.42, 0.36), "blue": (0.42, 0.55, 0.68), "yellow": (0.90, 0.78, 0.48),
          "green": (0.46, 0.62, 0.55), "paper": (0.95, 0.92, 0.85)}
# Plain colors of food and packaging
SWATCHES = {"rice": (0.97, 0.95, 0.90), "salmon": (0.91, 0.58, 0.44), "egg": (0.95, 0.80, 0.42), "miso": (0.78, 0.60, 0.38),
            "leaf": (0.47, 0.62, 0.36), "tomato": (0.84, 0.36, 0.29), "orange": (0.94, 0.63, 0.28), "tea": (0.72, 0.74, 0.44),
            "brown": (0.46, 0.31, 0.22), "white": (0.97, 0.96, 0.93), "navy": (0.36, 0.47, 0.64), "stone": (0.58, 0.58, 0.56)}
# Larger areas of the same colors, for things that are longer than a plain square
LONG = {"salmon_long": "salmon", "stone_long": "stone", "brown_long": "brown", "white_long": "white"}
INK = (0.24, 0.22, 0.25)
TITLES = ["日本語", "国語", "英語", "数学", "理科", "歴史", "地理", "音楽", "辞書", "物語", "星の本", "花の本"]

# Left, bottom, width and height in pixels
REGIONS = {
    **{name: (k * 200, 0, 196, 272) for k, name in enumerate(COLORS)},
    "clock": (0, 284, 284, 284), "textbook": (296, 284, 196, 272), "notebook": (500, 284, 196, 272),
    **{f"spine{k}": (k * 32, 584, 28, 112) for k in range(len(TITLES))},
    "calendar": (4, 712, 208, 300), "milk": (224, 712, 72, 150), "shopping": (308, 712, 100, 136),
    **{name: (712 + k % 3 * 104, 284 + k // 3 * 104, 100, 100) for k, name in enumerate(SWATCHES)},
    "salmon_long": (424, 712, 160, 60), "stone_long": (424, 776, 160, 40), "brown_long": (424, 820, 236, 24), "white_long": (664, 712, 80, 156),
}
CALENDAR_START, CALENDAR_DAYS, TODAY = 4, 30, 7  # April starts on a Thursday, so the 7th is a Wednesday, as on the blackboard.


def polygon(points):
    """Triangles of a convex shape."""
    return np.array([[points[0], a, b] for a, b in zip(points[1:], points[2:])], dtype=float)


def box(x, y, width, height):
    return polygon([(x, y), (x + width, y), (x + width, y + height), (x, y + height)])


def disc(x, y, radius, steps=64):
    return polygon([(x + radius * math.cos(a), y + radius * math.sin(a))
                    for a in np.linspace(0, 2 * math.pi, steps, endpoint=False)])


def paint():
    font = bpy.data.fonts.load(str(FONT))
    canvas = np.ones((SIZE, SIZE, 3)) * COLORS["paper"]
    for name, color in (COLORS | SWATCHES | {k: SWATCHES[v] for k, v in LONG.items()}).items():
        x, y, width, height = REGIONS[name]
        canvas[y:y + height, x:x + width] = color

    def center(region):
        x, y, width, height = REGIONS[region]
        return x + width / 2, y + height / 2

    x, y = center("clock")
    for minute in range(60):
        long = minute % 5 == 0
        direction = np.array([math.sin(minute * math.pi / 30), math.cos(minute * math.pi / 30)])
        across = np.array([direction[1], -direction[0]]) * (1.6 if long else 0.8)
        outer, inner = np.array([x, y]) + direction * 129, np.array([x, y]) + direction * (120 if long else 124)
        nd_text.fill(canvas, polygon([outer + across, outer - across, inner - across, inner + across]), INK)
    for hour in range(1, 13):
        angle = hour * math.pi / 6
        nd_text.draw(canvas, font, str(hour), (x + math.sin(angle) * 101, y + math.cos(angle) * 101), 30, INK)

    x, y = center("textbook")
    canvas[REGIONS["textbook"][1]:REGIONS["textbook"][1] + 272, 296:296 + 196] = COLORS["red"]
    nd_text.fill(canvas, disc(x, y - 42, 50), COLORS["yellow"])
    nd_text.fill(canvas, disc(x, y - 42, 41), COLORS["paper"])
    nd_text.draw(canvas, font, "あ", (x, y - 42), 62, COLORS["red"])
    nd_text.draw(canvas, font, "日本語", (x, y + 82), 52, COLORS["paper"])
    nd_text.draw(canvas, font, "にほんご", (x, y + 38), 20, COLORS["paper"])
    nd_text.fill(canvas, box(x - 70, y - 118, 140, 3), COLORS["paper"])

    x, y = center("notebook")
    canvas[REGIONS["notebook"][1]:REGIONS["notebook"][1] + 272, 500:500 + 196] = COLORS["blue"]
    nd_text.fill(canvas, box(x - 62, y + 18, 124, 76), COLORS["paper"])
    nd_text.draw(canvas, font, "ノート", (x, y + 68), 34, INK)
    nd_text.fill(canvas, box(x - 50, y + 30, 100, 1.5), INK)
    nd_text.draw(canvas, font, "名前", (x - 38, y + 40), 13, INK)

    x, y = center("calendar")
    canvas[712:712 + 300, 4:4 + 208] = SWATCHES["white"]
    nd_text.fill(canvas, box(x - 104, y + 62, 208, 88), COLORS["green"])
    nd_text.draw(canvas, font, "四月", (x, y + 102), 46, COLORS["paper"])
    for k, day in enumerate("日月火水木金土"):
        ink = COLORS["red"] if k == 0 else COLORS["blue"] if k == 6 else INK
        nd_text.draw(canvas, font, day, (x - 84 + k * 28, y + 42), 15, ink)
    for day in range(1, CALENDAR_DAYS + 1):
        row, column = divmod(CALENDAR_START + day - 1, 7)
        at = (x - 84 + column * 28, y + 12 - row * 32)
        if day == TODAY:
            nd_text.fill(canvas, disc(*at, 13), COLORS["yellow"])
        ink = COLORS["red"] if column == 0 else COLORS["blue"] if column == 6 else INK
        nd_text.draw(canvas, font, str(day), at, 15, ink)

    x, y = center("milk")
    canvas[712:712 + 150, 224:224 + 72] = SWATCHES["white"]
    nd_text.fill(canvas, box(x - 36, y - 75, 72, 46), SWATCHES["navy"])
    nd_text.draw(canvas, font, "牛乳", (x, y + 26), 29, SWATCHES["navy"])
    nd_text.draw(canvas, font, "ぎゅうにゅう", (x, y - 4), 10, INK)

    x, y = center("shopping")
    canvas[712:712 + 136, 308:308 + 100] = (0.96, 0.88, 0.62)
    nd_text.draw(canvas, font, "買い物", (x, y + 38), 18, INK)
    for k, item in enumerate(("たまご", "牛乳", "パン", "りんご")):
        nd_text.draw(canvas, font, item, (x, y + 14 - k * 20), 14, INK)
        nd_text.fill(canvas, box(x - 38, y + 4 - k * 20, 76, 1), COLORS["blue"])

    for k, title in enumerate(TITLES):
        x, y = center(f"spine{k}")
        nd_text.draw(canvas, font, title, (x, y), 21, INK, vertical=True)
    wash = shared.noise(np.random.default_rng(31), SIZE, 26, 18) * 0.012
    return shared.tint(canvas, wash)


def project(obj, region: str, view=None, other: str = "paper", regions=REGIONS, material="M_Print_Home") -> None:
    """Material and UV0 from the print texture, centered on a region and at true size.

    With view, only faces toward that direction show the region. The rest show the other color.
    """
    data = obj.data
    data.materials.append(shared.get(material))
    uv0 = data.uv_layers.new(name="UV0")
    points = np.array([v.co for v in data.vertices])
    middle, extent = (points.max(axis=0) + points.min(axis=0)) / 2, np.ptp(points, axis=0)
    for face in data.polygons:
        x, y, width, height = regions[region if view is None or face.normal.dot(view) > 0.5 else other]
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        u, v = [i for i in range(3) if i != axis]
        if extent[u] * SIZE > width:
            u, v = v, u
        for loop in face.loop_indices:
            position = points[data.loops[loop].vertex_index] - middle
            uv0.data[loop].uv = ((x + width / 2) / SIZE + position[u], (y + height / 2) / SIZE + position[v])


def paint_texture(name, paint_image) -> None:
    build.new_file()
    color = np.clip(paint_image(), 0, 1)
    image = bpy.data.images.new(name, SIZE, SIZE)
    image.pixels.foreach_set(np.dstack([color, np.ones((SIZE, SIZE))]).astype(np.float32).ravel())
    build.save_image(image)
    print("PAINTED", name)


if __name__ == "__main__":
    paint_texture(TEXTURE, paint)
