# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Painted surfaces of the courtyard: ground, facade, plants, sky, and one texture for signs, posters and flowers.

Run it to paint the textures again:
blender --background --python-exit-code 1 --python tools/blender/courtyard_print.py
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
from calligraphy_print import BRUSH_FONT  # noqa: E402
from home_print import FONT, INK, SIZE, box, disc, polygon  # noqa: E402
from nd_text import draw, fill  # noqa: E402

PRINT = "T_PrintCourtyard_BaseColor"
GROUND_SCALE, PLANT_SCALE, PLASTER_SCALE = 1 / 1.8, 1 / 1.8, 1 / 0.9  # Repeats per meter, to fit the modules of 1.80 m

WHITE, NAVY, RED, GREEN = (0.95, 0.94, 0.90), (0.20, 0.27, 0.40), (0.76, 0.30, 0.28), (0.36, 0.50, 0.40)
COLORS = {"tulip_red": (0.84, 0.27, 0.26), "tulip_yellow": (0.95, 0.80, 0.36), "tulip_pink": (0.93, 0.62, 0.68), "tulip_white": (0.96, 0.94, 0.88),
          "soil": (0.38, 0.28, 0.22), "white": WHITE, "navy": NAVY, "reflector": (0.86, 0.24, 0.18), "steel": (0.66, 0.68, 0.69), "violet": (0.56, 0.46, 0.72)}
REGIONS = {
    "welcome": (0, 0, 210, 820), "map": (216, 0, 300, 400), "clubs": (522, 0, 240, 340), "garden": (768, 0, 240, 340),
    "canopy": (216, 410, 480, 110), "bicycles": (216, 526, 320, 100), "flowers": (216, 632, 280, 100), "water": (216, 738, 200, 70),
    "gate": (700, 410, 110, 220), "stem": (820, 410, 200, 220),
    **{name: (k % 7 * 104 + 216, 816 + k // 7 * 104, 100, 100) for k, name in enumerate(COLORS)}}
SCALE = 512  # Pixels per meter. Everything here is read from some distance.
ROOMS = ("教室", "図書室", "食堂", "部室")  # The rooms of this school that are on the map


def stamp(canvas, x, y, radius, turn, color, petals):
    """A flower with that many petals, or a leaf with 0. It continues on the other side of a seamless texture."""
    px, reach = canvas.shape[0], math.ceil(radius)
    dy, dx = np.mgrid[-reach:reach + 1, -reach:reach + 1]
    angle, distance = np.arctan2(dy, dx) - turn, np.hypot(dx, dy) / radius
    edge = 0.52 + 0.48 * np.abs(np.cos(angle * petals / 2)) ** 0.7 if petals else 0.36 / np.hypot(0.36 * np.cos(angle), np.sin(angle))
    cover = np.clip((edge - distance) * radius, 0, 1)[..., None]
    rows, columns = (dy + int(y)) % px, (dx + int(x)) % px
    canvas[rows, columns] = canvas[rows, columns] * (1 - cover) + np.array(color) * cover


def paint_blossom(px=1024):
    rng = np.random.default_rng(101)
    canvas = np.ones((px, px, 3)) * (0.86, 0.55, 0.65)
    for _ in range(2600):
        x, y, turn = *rng.uniform(0, px, 2), rng.uniform(0, 2 * math.pi)
        tone = np.array((0.965, 0.780, 0.840)) * rng.uniform(0.95, 1.01) + np.array((0, -0.05, -0.035)) * rng.uniform(0, 1)
        radius = rng.uniform(13, 20)
        stamp(canvas, x, y, radius, turn, tone, 5)
        stamp(canvas, x, y, radius * 0.24, turn, (0.80, 0.40, 0.52), 5)
    return canvas


def paint_leaves(ground, tones, seed, px=1024, count=5200):
    rng = np.random.default_rng(seed)
    canvas = np.ones((px, px, 3)) * ground
    for k in range(count):
        tone = np.array(tones[rng.integers(len(tones))]) * rng.uniform(0.92, 1.06) * (0.86 + 0.14 * k / count)
        stamp(canvas, *rng.uniform(0, px, 2), rng.uniform(11, 19), rng.uniform(0, 2 * math.pi), tone, 0)
    return canvas


def paint_grass(px=1024):
    rng = np.random.default_rng(103)
    patches = shared.noise(rng, px, 60, 60) * 0.014 + shared.noise(rng, px, 20, 20) * 0.018 + shared.noise(rng, px, 1.4, 5) * 0.040
    return shared.tint((0.485, 0.605, 0.365), patches, (1.1, 1, 0.8))


def paint_paving(px=1024, rows=16, columns=8):
    """Concrete bricks of 22 x 11 cm in sand and warm gray."""
    rng = np.random.default_rng(107)
    high, wide = px // rows, px // columns
    tones = np.array(((0.80, 0.75, 0.68), (0.76, 0.72, 0.66), (0.83, 0.77, 0.69), (0.78, 0.71, 0.63)))
    canvas = np.zeros((px, px, 3))
    for row in range(rows):
        for column in range(columns):
            across = (column * wide + row % 2 * wide // 2 + np.arange(wide)) % px
            tone = tones[rng.choice(4, p=(0.4, 0.3, 0.2, 0.1))] * rng.uniform(0.97, 1.03)
            canvas[row * high:(row + 1) * high, across] = tone
            canvas[row * high:(row + 1) * high, across[:4]] = tone * 0.80
        canvas[row * high:row * high + 4] *= 0.80
    return shared.tint(canvas, shared.noise(rng, px, 40, 40) * 0.016 + shared.noise(rng, px, 2, 2) * 0.012)


def paint_bark(px=512):
    rng = np.random.default_rng(109)
    bands = shared.noise(rng, px, 26, 2.5)  # Cherry bark has short lines that run around the trunk.
    shade = shared.noise(rng, px, 30, 50) * 0.05 + bands * 0.035 - 0.16 * (bands > 1.5)
    return shared.tint((0.47, 0.375, 0.345), shade)


def paint_glass(px=1024):
    """A window of 1.80 x 1.80 m in daylight: sky in the glass and pale curtains at both sides."""
    rng = np.random.default_rng(113)
    y, x = np.mgrid[0:px, 0:px] / px
    low, high = np.array((0.42, 0.53, 0.61)), np.array((0.66, 0.80, 0.89))
    canvas = low + (high - low) * (y ** 0.8)[..., None]
    slope = (x * 1.4 + y) % 0.9
    shine = np.clip(1 - np.abs(slope - 0.40) / 0.07, 0, 1) * 0.35 + np.clip(1 - np.abs(slope - 0.55) / 0.02, 0, 1) * 0.25
    canvas += (1 - canvas) * np.clip(shine, 0, 0.35)[..., None]
    side = np.minimum(x, 1 - x)
    edge = 0.17 + 0.03 * np.cos(y * 5)
    folds = 0.93 + 0.07 * np.cos(x * 2 * np.pi * 34)
    cloth = np.array((0.90, 0.89, 0.84)) * folds[..., None]
    cover = np.clip((edge - side) * 160, 0, 1)[..., None] * 0.82
    return shared.tint(canvas * (1 - cover) + cloth * cover, shared.noise(rng, px, 60, 60) * 0.008)


def paint_sky(px=1024):
    """From the horizon at the bottom to the top of the sky. The fine noise prevents visible steps."""
    up = (np.arange(px) / (px - 1))[:, None, None]
    stops = ((0.0, (0.86, 0.93, 0.95)), (0.18, (0.72, 0.87, 0.96)), (0.5, (0.50, 0.74, 0.93)), (1.0, (0.33, 0.60, 0.87)))
    places, colors = [s[0] for s in stops], np.array([s[1] for s in stops])
    color = np.concatenate([np.interp(up, places, colors[:, k]) for k in range(3)], axis=2)
    return np.repeat(color, 64, axis=1) + np.random.default_rng(127).uniform(-0.5, 0.5, (px, 64, 3)) / 255


def middle(name):
    x, y, width, height = REGIONS[name]
    return x + width / 2, y + height / 2


def panel(canvas, name, color, border=None):
    x, y, width, height = REGIONS[name]
    fill(canvas, box(x, y, width, height), border or color)
    if border:
        fill(canvas, box(x + 6, y + 6, width - 12, height - 12), color)


def paint_signs():
    font, brush = (bpy.data.fonts.load(str(path)) for path in (FONT, BRUSH_FONT))
    canvas = np.ones((SIZE, SIZE, 3)) * WHITE
    for name, color in COLORS.items():
        panel(canvas, name, color)
    panel(canvas, "stem", (0.46, 0.61, 0.34))

    panel(canvas, "welcome", WHITE, RED)
    x, y = middle("welcome")
    draw(canvas, brush, "入学おめでとう", (x, y), 104, INK, vertical=True)

    def title(name, text, color, size=38):
        left, bottom, width, height = REGIONS[name]
        fill(canvas, box(left, bottom + height - 62, width, 62), color)
        draw(canvas, font, text, (left + width / 2, bottom + height - 31), size, WHITE)

    title("map", "校内図", NAVY)
    left, bottom = REGIONS["map"][:2]
    fill(canvas, box(left + 16, bottom + 16, 268, 308), (0.80, 0.86, 0.72))
    # The reader looks across the courtyard, so the building behind them is at the bottom of the map.
    fill(canvas, box(left + 24, bottom + 24, 252, 76), (0.85, 0.82, 0.74))
    fill(canvas, box(left + 24, bottom + 100, 86, 216), (0.85, 0.82, 0.74))
    for text, (x, y) in zip(ROOMS, ((74, 62), (232, 62), (67, 160), (67, 250))):
        draw(canvas, font, text, (left + x, bottom + y), 27, INK)
    fill(canvas, box(left + 142, bottom + 100, 30, 216), (0.94, 0.91, 0.84))
    fill(canvas, disc(left + 222, bottom + 216, 25), (0.93, 0.68, 0.76))
    draw(canvas, font, "中庭", (left + 222, bottom + 168), 27, INK)
    draw(canvas, font, "正門", (left + 204, bottom + 300), 22, INK)
    fill(canvas, disc(left + 157, bottom + 118, 9), RED)
    draw(canvas, font, "現在地", (left + 214, bottom + 120), 22, RED)

    title("clubs", "部員募集", RED)
    x, y = middle("clubs")
    draw(canvas, brush, "書道部", (x, y + 44), 66, INK)
    for text, size, drop in (("月・水・金", 32, 20), ("午後四時から", 26, 64), ("見学できます", 30, 114)):
        draw(canvas, font, text, (x, y - drop), size, INK)

    title("garden", "花だん当番", GREEN)
    x, y = middle("garden")
    for k, (day, name) in enumerate((("月", "一組"), ("火", "二組"), ("水", "三組"), ("木", "四組"), ("金", "五組"))):
        line = y + 76 - k * 48
        fill(canvas, disc(x - 62, line, 19), GREEN)
        draw(canvas, font, day, (x - 62, line), 24, WHITE)
        draw(canvas, font, name, (x + 26, line), 30, INK)

    for name, text, size, color in (("canopy", "昇降口", 78, NAVY), ("bicycles", "自転車置き場", 46, NAVY), ("flowers", "花を大切に", 48, GREEN), ("water", "飲み水", 44, NAVY)):
        panel(canvas, name, WHITE, color)
        draw(canvas, font, text, middle(name), size, color)
    panel(canvas, "gate", (0.30, 0.33, 0.36), (0.66, 0.60, 0.46))
    draw(canvas, brush, "正門", middle("gate"), 82, WHITE, vertical=True)
    return shared.tint(canvas, shared.noise(np.random.default_rng(131), SIZE, 26, 18) * 0.008)


TEXTURES = {
    "T_Blossom_BaseColor": paint_blossom,
    "T_LeavesHedge_BaseColor": lambda: paint_leaves((0.27, 0.39, 0.22), ((0.44, 0.60, 0.30), (0.38, 0.54, 0.28), (0.52, 0.66, 0.34)), 137),
    "T_Azalea_BaseColor": lambda: paint_leaves((0.30, 0.42, 0.24), ((0.44, 0.58, 0.30), (0.89, 0.46, 0.60), (0.93, 0.58, 0.69)), 139),
    "T_Grass_BaseColor": paint_grass, "T_Paving_BaseColor": paint_paving, "T_Bark_BaseColor": paint_bark,
    "T_Facade_BaseColor": lambda: shared.paint_wall((0.925, 0.900, 0.845)),
    "T_TileFacade_BaseColor": lambda: shared.paint_tile((0.60, 0.66, 0.71), (0.74, 0.76, 0.77), 149, tiles=9),
    "T_GlassDay_BaseColor": paint_glass, "T_SkyDay_Emission": paint_sky}

shared.MATERIALS.update({
    "M_Print_Courtyard": dict(maps=[PRINT], roughness=0.75),
    # Petals let light through. A little light of their own stands in for it.
    "M_Blossom": dict(maps=["T_Blossom_BaseColor"], roughness=0.95, emission=(0.085, 0.030, 0.045)),
    "M_Leaves_Hedge": dict(maps=["T_LeavesHedge_BaseColor"], roughness=0.85),
    "M_Leaves_Azalea": dict(maps=["T_Azalea_BaseColor"], roughness=0.85),
    "M_Grass": dict(maps=["T_Grass_BaseColor"], roughness=0.95),
    "M_Paving": dict(maps=["T_Paving_BaseColor"], roughness=0.90),
    "M_Bark": dict(maps=["T_Bark_BaseColor"], roughness=0.90),
    "M_Facade": dict(maps=["T_Facade_BaseColor"], roughness=0.92),
    "M_Tile_Facade": dict(maps=["T_TileFacade_BaseColor"], roughness=0.60),
    "M_Glass_Day": dict(maps=["T_GlassDay_BaseColor"], roughness=0.30),
    "M_Concrete": dict(color=(0.50, 0.48, 0.44), roughness=0.90),
    "M_Seat_Brown": dict(color=(0.16, 0.085, 0.050), roughness=0.60),
    "M_Soil": dict(color=(0.10, 0.060, 0.040), roughness=0.95),
    "M_View_Sky": dict(color=(0, 0, 0), roughness=1, maps=["T_SkyDay_Emission"]),
    "M_View_Blossom": dict(color=(0, 0, 0), roughness=1, emission=(0.60, 0.27, 0.36)),
    "M_View_House": dict(color=(0, 0, 0), roughness=1, emission=(0.46, 0.42, 0.36)),
    "M_View_HouseShade": dict(color=(0, 0, 0), roughness=1, emission=(0.25, 0.27, 0.31)),
    "M_View_Roof": dict(color=(0, 0, 0), roughness=1, emission=(0.095, 0.135, 0.20)),
    "M_View_Road": dict(color=(0, 0, 0), roughness=1, emission=(0.24, 0.25, 0.27)),
})


def project(obj, region: str, view=None, other: str = "white") -> None:
    """Material and UV0 from the print texture. Faces along view show the region, and the sides show the other color.

    The print keeps its true size, and gets smaller only where a piece is larger than its region.
    """
    data = obj.data
    data.materials.append(shared.get("M_Print_Courtyard"))
    uv0 = data.uv_layers.new(name="UV0")
    points = np.array([v.co for v in data.vertices])
    center, extent = (points.max(axis=0) + points.min(axis=0)) / 2, np.ptp(points, axis=0)
    for face in data.polygons:
        x, y, width, height = REGIONS[region if view is None or abs(face.normal.dot(view)) > 0.5 else other]
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        u, v = [i for i in range(3) if i != axis]
        scale = min([SCALE] + [0.96 * room / extent[i] for i, room in ((u, width), (v, height)) if extent[i] > 0])
        mirror = -1 if axis == 1 and face.normal.y > 0 else 1  # So that text on the back is not mirrored.
        for loop in face.loop_indices:
            place = (points[data.loops[loop].vertex_index] - center) * scale
            uv0.data[loop].uv = ((x + width / 2 + place[u] * mirror) / SIZE, (y + height / 2 + place[v]) / SIZE)


if __name__ == "__main__":
    shared.paint_textures(TEXTURES)
    home_print.paint_texture(PRINT, paint_signs)
