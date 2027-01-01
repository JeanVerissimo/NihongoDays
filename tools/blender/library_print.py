# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Printed surfaces of the library: the spines of about 130 books, signs, notices, covers and pages.

Run it to paint both textures again:
blender --background --python-exit-code 1 --python tools/blender/library_print.py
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

BOOKS, SHEET = "T_PrintBooks_BaseColor", "T_PrintLibrary_BaseColor"
shared.MATERIALS.update({"M_Print_Books": dict(maps=[BOOKS], roughness=0.75), "M_Print_Library": dict(maps=[SHEET], roughness=0.80)})

# Books. Each subject has one strip of spines. Japanese libraries sort by these numbers.
STRIP, COVER_TALL, PAPER_TALL = 206, 146, 40  # Pixels. 1024 pixels are one meter.
COVERS = [(0.74, 0.42, 0.37), (0.42, 0.54, 0.66), (0.86, 0.75, 0.50), (0.47, 0.60, 0.52), (0.83, 0.79, 0.70)]
COVER_WIDE = 204
PAPER = (0.94, 0.91, 0.84)
SUBJECTS = {
    "literature": ("913", """坊っちゃん 銀河鉄道の夜 走れメロス 羅生門 こころ 竹取物語 枕草子 源氏物語 草枕 三四郎 山月記 風の又三郎 注文の多い料理店
        鼻 蜘蛛の糸 杜子春 人間失格 斜陽 高瀬舟 舞姫 平家物語 徒然草 伊勢物語 土佐日記 奥の細道 百人一首 万葉集 門 それから 夢十夜 雨月物語 今昔物語"""),
    "history": ("210", """日本の歴史 世界の歴史 古代の日本 平安時代 鎌倉時代 室町時代 江戸の町 明治の人々 城の図鑑 京都の寺 武士の生活 古墳の話 遺跡を歩く
        地図の歴史 絵巻物 昔の道具 お祭りの本 茶の歴史 鉄道の歴史 船の歴史 町の記録 人物事典 年表 縄文の村 弥生の米 奈良の都 大正の街 世界の城 橋の話 着物の歴史 村の暮らし 発明の歴史"""),
    "science": ("460", """宇宙の本 星の図鑑 花の図鑑 鳥の図鑑 魚の図鑑 虫の図鑑 恐竜 海の生き物 森の生き物 天気の本 地震の話 火山 月と太陽 数の不思議
        化学の実験 電気の話 光と色 人の体 きのこ 木の図鑑 石の図鑑 雲の名前 川の水 北極と南極 犬と猫 植物の一年 細胞 元素 音の科学 空気の話 機械の本 望遠鏡"""),
    "language": ("810", """国語辞典 漢字辞典 英和辞典 和英辞典 日本語文法 ことばの本 漢字の話 ひらがな カタカナ 敬語の本 ことわざ 四字熟語 慣用句 手紙の書き方
        作文の本 話し方 方言の本 なぞなぞ しりとり 早口言葉 英会話 英文法 中国語 韓国語 フランス語 ドイツ語 スペイン語 語源の話 あいさつ 擬音語 俳句の本 短歌の本"""),
}


def shelf_of(subject: str) -> list[tuple]:
    """The books of a strip as (left, thickness, height, cover number, title) in pixels."""
    row = list(SUBJECTS).index(subject)
    rng, x, books = np.random.default_rng(70 + row), 2, []
    for title in SUBJECTS[subject][1].split():
        thick = int(rng.integers(24, 38))
        if x + thick > SIZE - 2:
            break
        cover = int(rng.integers(len(COVERS)))
        if books and cover == books[-1][3]:
            cover = (cover + 1) % len(COVERS)
        books.append((x, thick, int(rng.integers(166, 200)), cover, title))
        x += thick
    return books


def paint_books():
    font = bpy.data.fonts.load(str(FONT))
    canvas = np.ones((SIZE, SIZE, 3)) * PAPER
    for row, (subject, (number, _)) in enumerate(SUBJECTS.items()):
        low = row * STRIP
        for k, (x, thick, height, cover, title) in enumerate(shelf_of(subject)):
            color = np.array(COVERS[cover]) * (0.94 + 0.03 * (k % 4))
            canvas[low:low + STRIP, x:x + thick] = color
            light = cover in (2, 4)
            ink = INK if light else (0.96, 0.94, 0.88)
            for band in (height - 9, 46)[:1 + k % 2]:
                fill(canvas, box(x, low + band, thick, 2.5), ink)
            size = min(18, 128 / len(title), thick - 6)
            draw(canvas, font, title, (x + thick / 2, low + 44 + (height - 54) / 2), size, ink, vertical=True)
            fill(canvas, box(x + 2, low + 10, thick - 4, 24), PAPER)  # The label with the number of the subject
            draw(canvas, font, number, (x + thick / 2, low + 22), 9.5, INK)
            canvas[low:low + STRIP, x:x + 1] *= 0.80
    low = len(SUBJECTS) * STRIP
    for k, color in enumerate(COVERS):
        canvas[low:low + COVER_TALL, k * COVER_WIDE:(k + 1) * COVER_WIDE] = color
    return shared.tint(canvas, shared.noise(np.random.default_rng(61), SIZE, 26, 18) * 0.012)


# Signs, notices and covers: left, bottom, width and height in pixels
SIGNS = {"literature": ("9", "文学"), "history": ("2", "歴史"), "science": ("4", "自然科学"), "language": ("8", "言語")}
FACES = [("ことばの本", 0), ("宇宙の本", 1), ("花の図鑑", 2), ("日本の歴史", 3), ("星と月", 1), ("世界の料理", 0)]
REGIONS = {
    **{name: (k % 2 * 424, k // 2 * 154, 420, 150) for k, name in enumerate(SIGNS)},
    "white": (848, 0, 172, 150), "navy": (848, 154, 172, 150),
    **{f"cover{k}": (k * 154, 308, 150, 210) for k in range(len(FACES))}, "paper": (924, 308, 96, 210),
    "rules": (0, 522, 430, 304), "pages": (0, 830, 300, 190), "green": (304, 830, 126, 190),
    "recommend": (434, 522, 300, 440), "header": (434, 966, 300, 54), "quiet": (738, 522, 282, 300), "screen": (738, 826, 282, 160),
}
WHITE, NAVY = (0.95, 0.94, 0.90), (0.25, 0.32, 0.44)
RED, BLUE, YELLOW, GREEN = (0.78, 0.42, 0.38), (0.42, 0.55, 0.68), (0.90, 0.80, 0.56), (0.46, 0.62, 0.55)
PAGE = ("吾輩は猫である。", "名前はまだ無い。", "どこで生れたか", "とんと見当が", "つかぬ。")  # Natsume Soseki, 1905. Free of copyright.


def paint_sheet():
    font = bpy.data.fonts.load(str(FONT))
    canvas = np.ones((SIZE, SIZE, 3)) * WHITE

    def area(name, color):
        x, y, width, height = REGIONS[name]
        fill(canvas, box(x, y, width, height), color)
        return x, y, width, height

    def headline(name, text, color, tall=52, size=28):
        x, y, width, height = area(name, WHITE)
        fill(canvas, box(x, y + height - tall, width, tall), color)
        draw(canvas, font, text, (x + width / 2, y + height - tall / 2), size, WHITE)
        return x, y, width, height

    area("navy", NAVY)
    area("green", GREEN)
    for name, (number, text) in SIGNS.items():
        x, y, width, height = area(name, NAVY)
        fill(canvas, box(x + 8, y + 8, 110, height - 16), WHITE)
        draw(canvas, font, number, (x + 63, y + height / 2), 92, NAVY)
        draw(canvas, font, text, (x + 268, y + height / 2), 64, WHITE)

    for k, (title, color) in enumerate(FACES):
        x, y, width, height = area(f"cover{k}", (RED, BLUE, YELLOW, GREEN)[color])
        draw(canvas, font, title, (x + width / 2, y + 176), 24, INK if color == 2 else WHITE)
        middle = (x + width / 2, y + 88)
        fill(canvas, disc(*middle, 50), WHITE)
        if k == 0:
            draw(canvas, font, "あ", middle, 62, RED)
        elif k in (1, 4):  # A planet, and the moon
            fill(canvas, disc(*middle, 30), YELLOW)
            if k == 4:
                fill(canvas, disc(middle[0] + 13, middle[1] + 9, 25), WHITE)
            else:
                fill(canvas, box(middle[0] - 44, middle[1] - 3, 88, 6), BLUE)
        elif k == 2:
            for turn in np.arange(5) * 2 * np.pi / 5:
                fill(canvas, disc(middle[0] + 21 * np.sin(turn), middle[1] + 21 * np.cos(turn), 14), RED)
            fill(canvas, disc(*middle, 11), YELLOW)
        elif k == 3:  # A castle
            for wide, low in ((70, -32), (50, -8), (30, 14)):
                fill(canvas, box(middle[0] - wide / 2 + 6, middle[1] + low, wide - 12, 16), BLUE)
                fill(canvas, np.array([[(middle[0] - wide / 2, middle[1] + low + 14), (middle[0] + wide / 2, middle[1] + low + 14),
                                        (middle[0], middle[1] + low + 29)]]), NAVY)
        else:  # A bowl
            fill(canvas, np.array([[(middle[0] - 34, middle[1] + 4), (middle[0] - 14, middle[1] - 26), (middle[0] + 14, middle[1] - 26)],
                                   [(middle[0] - 34, middle[1] + 4), (middle[0] + 14, middle[1] - 26), (middle[0] + 34, middle[1] + 4)]]), NAVY)
            fill(canvas, box(middle[0] - 26, middle[1] + 4, 52, 7), YELLOW)

    x, y, width, _ = headline("rules", "本を借りるとき", BLUE)
    for row, (name, text) in enumerate((("冊数", "一人三冊まで"), ("期間", "二週間"), ("場所", "カウンター"))):
        at = y + 200 - row * 72
        draw(canvas, font, name, (x + 78, at), 34, RED)
        draw(canvas, font, text, (x + 278, at), 36, INK)
        fill(canvas, box(x + 20, at - 36, width - 40, 1.5), (0.72, 0.74, 0.74))

    x, y, width, _ = headline("recommend", "今月のおすすめ", RED)
    for row, (title, writer) in enumerate((("坊っちゃん", "夏目漱石"), ("銀河鉄道の夜", "宮沢賢治"), ("走れメロス", "太宰治"))):
        at = y + 336 - row * 126
        fill(canvas, box(x + 16, at - 64, width - 32, 106), (0.93, 0.88, 0.76))
        draw(canvas, font, title, (x + width / 2, at + 8), 36, NAVY)
        draw(canvas, font, writer, (x + width / 2, at - 40), 22, INK)

    x, y, width, height = area("quiet", GREEN)
    fill(canvas, box(x + 14, y + 14, width - 28, height - 28), WHITE)
    draw(canvas, font, "図書室では", (x + width / 2, y + 236), 32, INK)
    draw(canvas, font, "静かに", (x + width / 2, y + 150), 74, GREEN)
    draw(canvas, font, "しずかに", (x + width / 2, y + 74), 28, INK)

    x, y, width, height = area("header", NAVY)
    draw(canvas, font, "新しい本", (x + width / 2, y + height / 2), 34, WHITE)

    x, y, width, height = area("screen", (0.80, 0.87, 0.91))
    fill(canvas, box(x, y + height - 28, width, 28), BLUE)
    draw(canvas, font, "図書室", (x + 40, y + height - 14), 16, WHITE)
    draw(canvas, font, "本をさがす", (x + width / 2, y + 96), 26, NAVY)
    fill(canvas, box(x + 36, y + 40, 164, 30), WHITE)
    fill(canvas, box(x + 204, y + 40, 44, 30), RED)
    draw(canvas, font, "検索", (x + 226, y + 55), 15, WHITE)

    x, y, width, height = area("pages", (0.96, 0.94, 0.88))
    fill(canvas, box(x + width / 2 - 3, y, 6, height), (0.86, 0.83, 0.76))
    for column, text in enumerate(PAGE):  # Japanese books start on the right.
        draw(canvas, font, text, (x + width - 26 - column * 25, y + height / 2 + (8 - len(text)) * 9), 17, INK, vertical=True)
    for column in range(5):
        fill(canvas, box(x + 24 + column * 25, y + 26 + 12 * (column == 0), 1.5, 140 - 12 * (column == 0)), (0.62, 0.60, 0.58))
    return shared.tint(canvas, shared.noise(np.random.default_rng(67), SIZE, 26, 18) * 0.010)


def project(obj, region: str, view=None, other: str = "white") -> None:
    """Like home_print.project. Plain sides that are larger than their color area are scaled down to fit inside it."""
    home_print.project(obj, region, view, other, REGIONS, "M_Print_Library")
    if view is None:
        return
    left, bottom, width, height = (v / SIZE for v in REGIONS[other])
    uv = obj.data.uv_layers["UV0"].data
    for face in obj.data.polygons:
        if face.normal.dot(view) <= 0.5:
            for axis, (middle, room) in enumerate(((left + width / 2, width), (bottom + height / 2, height))):
                reach = max(abs(uv[loop].uv[axis] - middle) for loop in face.loop_indices)
                for loop in face.loop_indices:
                    uv[loop].uv[axis] = middle + (uv[loop].uv[axis] - middle) * min(1, 0.48 * room / reach if reach else 1)


if __name__ == "__main__":
    home_print.paint_texture(BOOKS, paint_books)
    home_print.paint_texture(SHEET, paint_sheet)
