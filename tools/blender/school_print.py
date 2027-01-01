# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Printed surfaces of the school props: notices, chalk and the blackboard eraser.

Run it to paint the texture again:
blender --background --python-exit-code 1 --python tools/blender/school_print.py
"""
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

TEXTURE = "T_PrintSchool_BaseColor"
COLORS = {"paper": (0.95, 0.94, 0.90), "white": (0.93, 0.93, 0.90), "pink": (0.88, 0.58, 0.60), "yellow": (0.92, 0.82, 0.48),
          "navy": (0.25, 0.32, 0.44)}
BLUE, GREEN, RED = (0.42, 0.55, 0.68), (0.46, 0.62, 0.55), (0.78, 0.42, 0.38)

# Left, bottom, width and height in pixels. 1024 pixels are one meter.
REGIONS = {
    **{name: (k * 200, 0, 196, 96) for k, name in enumerate(COLORS)},
    "duty": (0, 104, 215, 304), "library": (219, 104, 213, 304), "kana": (436, 104, 430, 304),
    "class_a": (870, 104, 150, 400), "class_b": (870, 508, 150, 400), "extinguisher": (870, 912, 150, 100),
    "club": (0, 416, 430, 608), "goal": (436, 416, 430, 200), "timetable": (436, 720, 430, 304),
}
WEEK = {"月": "国数英理体音", "火": "英国社数美美", "水": "理英国体数社", "木": "数理音国英家", "金": "社体数英国理"}
SUBJECTS = {"国": "国語", "数": "数学", "英": "英語", "理": "理科", "社": "社会", "体": "体育", "音": "音楽", "美": "美術", "家": "家庭"}
KANA = ["あいうえお", "かきくけこ", "さしすせそ", "たちつてと", "なにぬねの", "はひふへほ", "まみむめも", "や　ゆ　よ", "らりるれろ", "わ　を　ん"]
DUTIES = [("一班", "教室"), ("二班", "ろうか"), ("三班", "かいだん"), ("四班", "体育館")]


def paint():
    font = bpy.data.fonts.load(str(FONT))
    canvas = np.ones((SIZE, SIZE, 3)) * COLORS["paper"]
    for name, color in COLORS.items():
        x, y, width, height = REGIONS[name]
        fill(canvas, box(x, y, width, height), color)

    def header(region, color, height, text, size):
        x, y, width, tall = REGIONS[region]
        fill(canvas, box(x, y + tall - height, width, height), color)
        draw(canvas, font, text, (x + width / 2, y + tall - height / 2), size, COLORS["paper"])

    header("timetable", BLUE, 48, "時間割", 30)
    x, y = REGIONS["timetable"][:2]
    for column, (day, lessons) in enumerate(WEEK.items()):
        left = x + 84 + column * 70
        draw(canvas, font, day, (left, y + 232), 24, RED)
        for row, lesson in enumerate(lessons):
            draw(canvas, font, SUBJECTS[lesson], (left, y + 198 - row * 35), 21, INK)
    for row in range(6):
        draw(canvas, font, str(row + 1), (x + 28, y + 198 - row * 35), 20, BLUE)
        fill(canvas, box(x + 14, y + 215 - row * 35, 402, 1.5), (0.72, 0.74, 0.74))

    header("goal", GREEN, 54, "今月の目標", 30)
    x, y, width, _ = REGIONS["goal"]
    draw(canvas, font, "元気にあいさつをしよう", (x + width / 2, y + 74), 36, INK)

    header("kana", RED, 44, "ひらがな", 28)
    x, y = REGIONS["kana"][:2]
    for column, letters in enumerate(KANA):  # Japanese tables start on the right.
        for row, letter in enumerate(letters):
            if letter != "　":
                draw(canvas, font, letter, (x + 407 - column * 42, y + 230 - row * 50), 31, INK)

    header("duty", BLUE, 50, "そうじ当番", 28)
    x, y = REGIONS["duty"][:2]
    for row, (group, place) in enumerate(DUTIES):
        draw(canvas, font, group, (x + 50, y + 216 - row * 54), 26, RED)
        draw(canvas, font, place, (x + 144, y + 216 - row * 54), 24, INK)
        fill(canvas, box(x + 16, y + 189 - row * 54, 183, 1.5), (0.72, 0.74, 0.74))

    header("library", GREEN, 50, "図書室だより", 26)
    x, y, width, _ = REGIONS["library"]
    for height, text, size in ((206, "本を読もう！", 29), (62, "開館時間", 22), (28, "8:30 〜 17:00", 20)):
        draw(canvas, font, text, (x + width / 2, y + height), size, INK)
    for side, color in ((-1, RED), (1, BLUE)):  # An open book
        tip, edge = x + width / 2, x + width / 2 + side * 62
        fill(canvas, np.array([[(tip, 116 + y), (edge, 128 + y), (edge, 176 + y)], [(tip, 116 + y), (edge, 176 + y), (tip, 164 + y)]]), color)

    x, y, width, height = REGIONS["club"]
    fill(canvas, box(x, y, width, height), (0.90, 0.80, 0.56))
    fill(canvas, disc(x + width / 2, y + 290, 150), COLORS["paper"])
    draw(canvas, font, "部活動", (x + width / 2, y + 520), 104, RED)
    draw(canvas, font, "部員", (x + width / 2, y + 340), 96, COLORS["navy"])
    draw(canvas, font, "募集中！", (x + width / 2, y + 236), 62, COLORS["navy"])
    draw(canvas, font, "見学はいつでもどうぞ", (x + width / 2, y + 78), 36, INK)

    for name, text in (("class_a", "二年一組"), ("class_b", "二年二組")):
        x, y, width, height = REGIONS[name]
        fill(canvas, box(x, y, width, height), COLORS["navy"])
        fill(canvas, box(x + 7, y + 7, width - 14, height - 14), COLORS["white"])
        draw(canvas, font, text, (x + width / 2, y + height / 2), 86, COLORS["navy"], vertical=True)
    x, y, width, height = REGIONS["extinguisher"]
    fill(canvas, box(x, y, width, height), (0.76, 0.20, 0.17))
    draw(canvas, font, "消火器", (x + width / 2, y + height / 2), 42, COLORS["white"])

    for name in ("timetable", "goal", "kana", "duty", "library", "club"):  # Pins
        x, y, width, height = REGIONS[name]
        for at in (x + 10, x + width - 10):
            fill(canvas, disc(at, y + height - 10, 5, 20), (0.85, 0.75, 0.40))
    return shared.tint(canvas, shared.noise(np.random.default_rng(43), SIZE, 26, 18) * 0.010)


def project(obj, region: str, view=None, other: str = "paper") -> None:
    home_print.project(obj, region, view, other, REGIONS, "M_Print_School")


if __name__ == "__main__":
    home_print.paint_texture(TEXTURE, paint)
