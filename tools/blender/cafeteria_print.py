# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Printed surfaces of the cafeteria: one texture for signs and menus, and one for food, trays and labels.

Run it to paint both textures again:
blender --background --python-exit-code 1 --python tools/blender/cafeteria_print.py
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
from nd_text import draw, fill  # noqa: E402

SIGNS, FOOD = "T_PrintCafeteria_BaseColor", "T_PrintFood_BaseColor"
shared.MATERIALS.update({"M_Print_Cafeteria": dict(maps=[SIGNS], roughness=0.70), "M_Print_Food": dict(maps=[FOOD], roughness=0.55)})

WHITE, CREAM, NAVY = (0.95, 0.94, 0.90), (0.94, 0.89, 0.77), (0.25, 0.32, 0.44)
RED, BLUE, YELLOW, GREEN = (0.78, 0.36, 0.32), (0.40, 0.55, 0.70), (0.92, 0.78, 0.48), (0.46, 0.62, 0.55)

# Yen. The menu and the ticket machine both use these.
PRICES = {"日替わり定食": 450, "カレーライス": 380, "ラーメン": 400, "うどん": 320, "そば": 320, "おにぎり": 120,
          "サラダ": 150, "から揚げ": 180, "ライス": 100, "みそ汁": 60, "プリン": 120, "大盛り": 50}
ON_MENU = ("日替わり定食", "カレーライス", "ラーメン", "うどん", "おにぎり", "サラダ")

# Signs are read from far away, so they use fewer pixels per meter than things in the hand.
SIGN_SCALE, FINE_SCALE = 560, 1024
SIGN_REGIONS = {
    "menu": (0, 0, 820, 410), "water": (824, 0, 196, 100), "poster": (824, 104, 196, 300),
    "rice": (0, 414, 460, 128), "noodles": (464, 414, 460, 128), "set": (0, 546, 460, 128), "return": (464, 546, 460, 128),
    "drinks": (464, 678, 440, 128),
    "panel": (0, 812, 410, 208), "ticket": (414, 812, 300, 100), "prices": (414, 916, 300, 100),
    "white": (718, 812, 100, 100), "navy": (822, 812, 98, 100), "cream": (924, 812, 98, 100),
    "red": (718, 916, 100, 104), "green": (822, 916, 98, 104), "blue": (924, 916, 98, 104)}
FINE = {"panel", "ticket", "prices"}

COLORS = {
    "egg": (0.97, 0.94, 0.86), "yolk": (0.94, 0.66, 0.22), "carrot": (0.88, 0.49, 0.22), "potato": (0.90, 0.76, 0.46), "karaage": (0.68, 0.42, 0.20),
    "nori": (0.16, 0.20, 0.17), "leaf": (0.47, 0.64, 0.34), "pink": (0.90, 0.56, 0.58), "tomato": (0.84, 0.33, 0.27), "soy": (0.24, 0.15, 0.12),
    "white": WHITE, "cream": CREAM, "blue": BLUE, "wine": (0.48, 0.20, 0.21), "steel": (0.66, 0.68, 0.69),
    "yellow": YELLOW, "green": GREEN, "orange": (0.92, 0.60, 0.30), "brown": (0.47, 0.32, 0.23), "miso": (0.76, 0.58, 0.36)}
LABELS = {"label_soy": ("しょうゆ", RED)}  # Small labels always show their whole region.
FOOD_REGIONS = {
    "tray": (0, 0, 430, 330), "noodle": (434, 0, 190, 190), "curry": (628, 0, 190, 190), "rice": (822, 0, 190, 190),
    "broth": (434, 194, 190, 190), "cabbage": (628, 194, 190, 190), "naruto": (822, 194, 60, 60),
    **{name: (k % 10 * 102, 400 + k // 10 * 102, 98, 98) for k, name in enumerate(COLORS)},
    **{name: (k * 104, 606, 100, 100) for k, name in enumerate(LABELS)},
    "pan_curry": (0, 710, 300, 310), "pan_salad": (304, 710, 300, 310)}


def headline(canvas, font, region, text, color, size, ink=WHITE):
    x, y, width, height = SIGN_REGIONS[region]
    fill(canvas, box(x, y, width, height), color)
    fill(canvas, box(x + 8, y + 8, width - 16, 3), ink)
    fill(canvas, box(x + 8, y + height - 11, width - 16, 3), ink)
    draw(canvas, font, text, (x + width / 2, y + height / 2), size, ink)


def paint_signs():
    font = bpy.data.fonts.load(str(FONT))
    canvas = np.ones((SIZE, SIZE, 3)) * WHITE
    for name, color in (("navy", NAVY), ("cream", CREAM), ("red", RED), ("green", GREEN), ("blue", BLUE)):
        fill(canvas, box(*SIGN_REGIONS[name]), color)
    for region, text, color, size in (("rice", "ごはん", GREEN, 76), ("noodles", "めん", BLUE, 76), ("set", "定食", RED, 76), ("return", "返却口", NAVY, 76),
                                      ("drinks", "のみもの", BLUE, 68), ("ticket", "食券", RED, 58), ("water", "お水", BLUE, 50)):
        headline(canvas, font, region, text, color, size)

    x, y, width, height = SIGN_REGIONS["menu"]
    fill(canvas, box(x, y, width, height), CREAM)
    fill(canvas, box(x, y + height - 86, width, 86), GREEN)
    draw(canvas, font, "今日のメニュー", (x + 250, y + height - 43), 50, WHITE)
    draw(canvas, font, "四月七日（水）", (x + 660, y + height - 43), 28, WHITE)
    for k, name in enumerate(ON_MENU):
        left, at = x + k // 3 * 410, y + 270 - k % 3 * 78
        draw(canvas, font, name, (left + 148, at), 36, INK)
        draw(canvas, font, f"{PRICES[name]}円", (left + 340, at), 36, RED)
        fill(canvas, box(left + 24, at - 36, 366, 2), (0.76, 0.70, 0.58))
    draw(canvas, font, "食券を買ってください", (x + width / 2, y + 36), 28, NAVY)

    x, y, width, height = SIGN_REGIONS["poster"]
    fill(canvas, box(x, y, width, height), YELLOW)
    fill(canvas, box(x + 10, y + 10, width - 20, height - 20), WHITE)
    draw(canvas, font, "いただきます", (x + 138, y + height / 2), 34, RED, vertical=True)
    draw(canvas, font, "ごちそうさま", (x + 60, y + height / 2), 34, NAVY, vertical=True)

    x, y, width, height = SIGN_REGIONS["panel"]
    fill(canvas, box(x, y, width, height), (0.80, 0.82, 0.82))
    for k, (name, price) in enumerate(PRICES.items()):
        left, low = x + 6 + k % 4 * 100, y + 6 + (2 - k // 4) * 66.5
        fill(canvas, box(left, low, 96, 62), WHITE)
        fill(canvas, box(left, low, 96, 22), (RED, GREEN, BLUE)[k // 4])
        draw(canvas, font, name, (left + 48, low + 42), min(18, 88 / len(name)), INK)
        draw(canvas, font, f"{price}円", (left + 48, low + 11), 15, WHITE)

    x, y, width, height = SIGN_REGIONS["prices"]
    for k in range(6):
        draw(canvas, font, str((110, 130, 150)[k % 3]), (x + 25 + k * 50, y + 50), 20, INK)
    return shared.tint(canvas, shared.noise(np.random.default_rng(81), SIZE, 26, 18) * 0.010)


def paint_food():
    font, rng = bpy.data.fonts.load(str(FONT)), np.random.default_rng(83)
    canvas = np.ones((SIZE, SIZE, 3)) * WHITE

    def area(name, color):
        fill(canvas, box(*FOOD_REGIONS[name]), color)
        return FOOD_REGIONS[name]

    def specks(name, colors, count, low, high):
        x, y, width, height = FOOD_REGIONS[name]
        for _ in range(count):
            radius = rng.uniform(low, high)
            fill(canvas, disc(x + rng.uniform(high, width - high), y + rng.uniform(high, height - high), radius, 10), colors[rng.integers(len(colors))])

    def strands(name, colors, count, length, thick):
        x, y, width, height = FOOD_REGIONS[name]
        for _ in range(count):
            turn = rng.uniform(0, math.pi)
            dx, dy = math.cos(turn) * length / 2, math.sin(turn) * length / 2
            cx, cy = x + rng.uniform(length / 2 + 2, width - length / 2 - 2), y + rng.uniform(length / 2 + 2, height - length / 2 - 2)
            nx, ny = -math.sin(turn) * thick / 2, math.cos(turn) * thick / 2
            a, b, c, d = (cx - dx - nx, cy - dy - ny), (cx + dx - nx, cy + dy - ny), (cx + dx + nx, cy + dy + ny), (cx - dx + nx, cy - dy + ny)
            fill(canvas, np.array([[a, b, c], [a, c, d]]), colors[rng.integers(len(colors))])

    for name, color in COLORS.items():
        area(name, color)
    x, y, width, height = area("tray", (0.42, 0.28, 0.21))
    fill(canvas, box(x + 26, y + 26, width - 52, height - 52), (0.47, 0.32, 0.24))
    x, y, width, height = area("noodle", (0.90, 0.76, 0.46))
    for k in range(24):
        for part in range(18):
            px, wave = x + part * width / 18, 5 * math.sin(part * 0.7 + k * 0.5)
            fill(canvas, box(min(px, x + width - 11), np.clip(y + 4 + k * 7.6 + wave, y, y + height - 3), 11, 2.4), (0.79, 0.62, 0.32))
    for name in ("curry", "pan_curry"):
        area(name, (0.62, 0.38, 0.16))
        specks(name, [(0.66, 0.42, 0.19), (0.57, 0.34, 0.14)], 90, 3, 8)
    area("rice", (0.96, 0.94, 0.89))
    strands("rice", [(0.99, 0.98, 0.95), (0.89, 0.87, 0.81)], 500, 8, 3)
    area("broth", (0.72, 0.50, 0.28))
    specks("broth", [(0.80, 0.59, 0.33)], 30, 3, 7)
    for name in ("cabbage", "pan_salad"):
        area(name, (0.66, 0.78, 0.45))
        strands(name, [(0.80, 0.88, 0.62), (0.55, 0.70, 0.36), (0.90, 0.93, 0.76)], 420, 26, 4)
    strands("pan_salad", [(0.88, 0.49, 0.22)], 40, 22, 4)
    x, y, width, height = area("naruto", WHITE)
    for k in range(60):  # A pink spiral
        turn = k * 0.22
        fill(canvas, disc(x + 30 + (4 + k * 0.28) * math.cos(turn), y + 30 + (4 + k * 0.28) * math.sin(turn), 2.6, 10), (0.88, 0.47, 0.52))
    for name, (text, color) in LABELS.items():
        x, y, width, height = area(name, color)
        draw(canvas, font, text, (x + width / 2, y + height / 2), 84 / len(text), WHITE)
    return shared.tint(canvas, shared.noise(np.random.default_rng(87), SIZE, 26, 18) * 0.012)


def project(obj, region: str, view=None, other: str = "white", food: bool = True) -> None:
    """Material and UV0 from a print texture. Faces toward view show the region, and the sides show the other color.
    The back shows the region too, because it is always hidden and a stretched plain color would look blurred to the checks.

    The print keeps its true size, and gets smaller only where a piece is larger than its region. So no neighbor shows at the ends.
    """
    regions = FOOD_REGIONS if food else SIGN_REGIONS
    data = obj.data
    data.materials.append(shared.get("M_Print_Food" if food else "M_Print_Cafeteria"))
    uv0 = data.uv_layers.new(name="UV0")
    points = np.array([v.co for v in data.vertices])
    middle, extent = (points.max(axis=0) + points.min(axis=0)) / 2, np.ptp(points, axis=0)
    for face in data.polygons:
        name = region if view is None or abs(face.normal.dot(view)) > 0.5 else other
        x, y, width, height = regions[name]
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        u, v = [i for i in range(3) if i != axis]
        scale = math.inf if name in LABELS else FINE_SCALE if food or name in FINE else SIGN_SCALE
        scale = min([scale] + [0.98 * room / extent[i] for i, room in ((u, width), (v, height)) if extent[i] > 0])
        for loop in face.loop_indices:
            place = (points[data.loops[loop].vertex_index] - middle) * scale
            uv0.data[loop].uv = ((x + width / 2 + place[u]) / SIZE, (y + height / 2 + place[v]) / SIZE)


if __name__ == "__main__":
    home_print.paint_texture(SIGNS, paint_signs)
    home_print.paint_texture(FOOD, paint_food)
