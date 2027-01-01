# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Library of the school, after the lessons.

blender --background --python-exit-code 1 --python tools/blender/build_school_library.py

The windows are at x = 0 and the door to the corridor is at x = 9, near y = 0. Literature fills the wall at y = 10.8.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import nd_build as build  # noqa: E402
import nd_env as env  # noqa: E402
from build_library_kit import LOW, WALL  # noqa: E402
from nd_paths import load_metadata  # noqa: E402

ID = "nd.env.school.library"
ARCH, SCHOOL, SHARED = "nd.arch.school.", "nd.prop.school.", "nd.prop.shared."
WIDTH, DEPTH, HEIGHT = 9.0, 10.8, 3.0
STEP = 1.8
TRIM = 0.02  # Room for the skirting behind furniture
TABLE_TOP, COUNTER_TOP = 0.70, 0.92
TWENTY_TO_FOUR = {"HandHour": (0, 110, 0), "HandMinute": (0, 240, 0)}


def shell():
    """Returns the door."""
    for k in range(5):
        env.place(ARCH + "wall_panel_180", (k * STEP, DEPTH, 0))
        env.place(ARCH + "wall_panel_180", ((k + 1) * STEP, 0, 0), 180)
    for k in range(6):
        for asset in ("wall_panel_window_180", "window_classroom"):
            env.place(ARCH + asset, (0, k * STEP, 0), 90)
        env.place(SCHOOL + "curtain_classroom", (0, k * STEP, 0), 90)
        inside = {0: ("wall_panel_door_180",), 5: ("wall_panel_window_180", "window_corridor")}.get(k, ("wall_panel_180",))
        for asset in inside:
            env.place(ARCH + asset, (WIDTH, (k + 1) * STEP, 0), -90)
    for x, y, turn in ((0, DEPTH, 0), (WIDTH, DEPTH, -90), (WIDTH, 0, 180), (0, 0, 90)):
        env.place(ARCH + "wall_corner_300", (x, y, 0), turn)
    for i in range(5):
        for k in range(6):
            env.place(ARCH + "floor_board_180", ((i + 1) * STEP, k * STEP, 0), 90)
            env.place(ARCH + "ceiling_tile_180", (i * STEP, k * STEP, HEIGHT))
    env.place(ARCH + "view_outside", (0, DEPTH / 2, 0), 90)
    for x in (1.8, 4.5, 7.2):
        for y in (1.8, 5.4, 9.0):
            env.place(SCHOOL + "ceiling_light", (x, y, HEIGHT), 90)
    return env.place(ARCH + "door_classroom", (WIDTH, STEP, 0), -90)


def shelf(kind, books, position, turn, sign=None):
    """A full shelf. Returns its books."""
    placed = env.place(SCHOOL + kind, position, turn)
    if sign:
        high, deep = (WALL["height"], -0.15) if kind == "shelf_wall" else (LOW["height"], 0)
        env.place(SCHOOL + sign, (0, deep, high), on=placed)
    return env.place(SCHOOL + books, (0, 0, 0), on=placed, baked=False)


def shelves() -> dict:
    """Returns one set of books of each subject by anchor name."""
    literature = [shelf("shelf_wall", f"books_literature_{'ab'[k % 2]}", ((k + 0.5) * STEP, DEPTH - TRIM, 0), 0,
                        "sign_literature" if k in (1, 3) else None) for k in range(5)]
    language = [shelf("shelf_wall", "books_language", (WIDTH - TRIM, (k + 0.5) * STEP, 0), -90, "sign_language" if k == 3 else None) for k in (2, 3, 4)]
    low = {}
    for row, subject in enumerate(("science", "history", "history")):
        for side in range(2):  # Turning every second shelf keeps the same books from standing side by side.
            low[row, side] = shelf("shelf_low", f"books_{subject}", (4.85 + side * 1.826, 5.3 + row * 1.65, 0), 180 * ((row + side) % 2),
                                   f"sign_{subject}" if side == 0 else None)
    return {"Literature": literature[2], "Language": language[1], "Science": low[0, 0], "History": low[1, 0]}


def furniture() -> dict:
    """Returns the interactive pieces by anchor name."""
    tables = [env.place(SCHOOL + "table_reading", (1.9, y, 0), 90) for y in (2.9, 5.6, 8.3)]
    for k, table in enumerate(tables):
        for side in (1, -1):
            for along in (-0.44, 0.44):
                pulled = 0.16 if (k, side, along) == (1, -1, -0.44) else 0  # Somebody reads here.
                env.place(SCHOOL + "chair_student", (1.9 + side * (0.52 + pulled), 2.9 + k * 2.7 + along, 0), -90 * side)
    # Table positions: x runs along the table, and -y is the side toward the shelves.
    book = env.place(SCHOOL + "book_open", (-0.42, -0.23, TABLE_TOP), -4, on=tables[1])
    for asset, x, y, turn in (("notebook", -0.10, -0.24, 6), ("pencil", 0.07, -0.24, 82)):
        env.place(SHARED + asset, (x, y, TABLE_TOP), turn, on=tables[1])
    env.place(SHARED + "books_stack", (0.45, 0.10, TABLE_TOP), 25, on=tables[0])

    counter = env.place(SCHOOL + "counter_library", (5.2, 1.55, 0), 180)
    laptop = env.place(SCHOOL + "laptop", (-0.50, -0.10, COUNTER_TOP), 10, on=counter)
    env.place(SHARED + "books_stack", (0.55, 0.02, COUNTER_TOP), -15, on=counter)
    cart = env.place(SCHOOL + "cart_books", (3.70, 1.30, 0), 94)
    for asset, z in (("books_row_a", 0.598), ("books_row_b", 0.218)):
        env.place(SHARED + asset, (0, 0, z), on=cart)
    env.place(SCHOOL + "notices_library", (0, 0, 0), on=env.place(SCHOOL + "notice_board", (5.2, 0, 1.65), 180))
    env.place("nd.prop.home.clock_wall", (5.2, 0, 2.50), 180, pose=TWENTY_TO_FOUR)
    env.place(SCHOOL + "bench_reading", (1.75, 0.34, 0), 180)
    env.place(SCHOOL + "stool_step", (6.3, 10.13, 0))
    for x, y, turn in ((0.52, 0.52, 0), (8.5, 9.72, 70)):
        env.place(SCHOOL + "plant_pot", (x, y, 0), turn)
    return {"Counter": counter, "Laptop": laptop, "Cart": cart, "Book": book,
            "NewBooks": env.place(SCHOOL + "display_books", (WIDTH - TRIM, 2.75, 0), -90)}


def anchors(targets: dict) -> None:
    librarian, ask, reader, talk = (5.2, 0.85, 0), (5.2, 2.50, 0), (3.35, 7.78, 0), (3.35, 6.60, 0)
    env.anchor("CAM", "Entrance", (8.35, 0.70, env.EYE_HEIGHT), look_at=(4.5, 7.0, 1.0))
    env.anchor("CHR", "Librarian", librarian, look_at=ask)
    env.anchor("CHR", "Reader", reader, look_at=talk)
    env.anchor("CHR", "Shelves", (4.5, 9.75, 0), look_at=(4.5, DEPTH, 0))
    env.anchor("DLG", "Librarian", ask, look_at=librarian)
    env.anchor("DLG", "Reader", talk, look_at=reader)
    env.anchor("EXT", "Door", (8.4, 0.9, 0), 90)
    for name, position, turn in (
            ("Door", (8.4, 0.9, 1.0), 90), ("Counter", (4.75, 2.35, 0.9), 0), ("Laptop", (5.70, 2.35, 1.0), 0), ("Cart", (3.70, 2.20, 0.8), 0),
            ("NewBooks", (8.10, 2.75, 1.0), 90), ("Book", (2.95, 5.15, 0.8), -90), ("Literature", (4.5, 9.90, 1.4), 180),
            ("Language", (8.15, 6.3, 1.4), 90), ("Science", (4.85, 4.50, 0.9), 180), ("History", (4.85, 6.13, 0.9), 180)):
        env.anchor("INT", name, position, turn, target=targets[name])


if __name__ == "__main__":
    record = load_metadata(ID)
    env.create(record)
    env.shine((0.75, -0.25, -0.58))
    door = shell()
    anchors({"Door": door, **shelves(), **furniture()})
    build.save_source(record)
    print("BUILT", record["source"])
