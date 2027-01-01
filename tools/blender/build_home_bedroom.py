# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Home Bedroom, the pilot environment.

blender --background --python-exit-code 1 --python tools/blender/build_home_bedroom.py

The window is in the wall at x = 0, and the door is in the wall at y = 0.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import nd_build as build  # noqa: E402
import nd_env as env  # noqa: E402
from nd_paths import load_metadata  # noqa: E402

ID = "nd.env.home.bedroom"
ARCH, HOME, SHARED = "nd.arch.home.", "nd.prop.home.", "nd.prop.shared."
DESK_TOP = 0.72
TEN_PAST_SEVEN = {"HandHour": (0, 215, 0), "HandMinute": (0, 60, 0)}


def shell() -> None:
    for asset, x, y, turn in (
            ("wall_solid_180", 0, 4.5, 0), ("wall_solid_180", 1.8, 4.5, 0),
            ("wall_solid_090", 0, 0, 90), ("wall_window_180", 0, 0.9, 90), ("wall_solid_180", 0, 2.7, 90),
            ("wall_solid_180", 3.6, 4.5, -90), ("wall_solid_180", 3.6, 2.7, -90), ("wall_solid_090", 3.6, 0.9, -90),
            ("wall_door_180", 3.6, 0, 180), ("wall_solid_180", 1.8, 0, 180),
            ("wall_corner", 0, 4.5, 0), ("wall_corner", 3.6, 4.5, -90), ("wall_corner", 3.6, 0, 180),
            ("wall_corner", 0, 0, 90), ("window_sliding", 0, 0.9, 90)):
        env.place(ARCH + asset, (x, y, 0), turn)
    for surface, height in (("floor_wood", 0), ("ceiling_plain", 2.4)):
        for x in (0, 1.8):
            for size, y in (("180", 0), ("180", 1.8), ("090", 3.6)):
                env.place(f"{ARCH}{surface}_{size}", (x, y, height))


def dressing(desk, shelf) -> None:
    """Small props. Positions are relative to the desk and the shelf."""
    for asset, x, y, turn, lift in (
            ("notebook", 0.27, -0.09, -7, 0), ("pencil", 0.28, -0.10, 38, 0.0064), ("eraser", 0.14, -0.23, 20, 0),
            ("pencil_cup", -0.24, 0.16, 15, 0), ("books_stack", 0.42, 0.13, 0, 0)):
        env.place(SHARED + asset, (x, y, DESK_TOP + lift), turn, on=desk)
    for asset, x, board, turn in (
            ("books_row_a", -0.2, 0, 0), ("books_row_b", -0.2, 1, 0), ("books_row_a", 0.1, 1, 0), ("books_row_b", 0.2, 2, 0),
            ("books_row_a", -0.2, 3, 0), ("books_stack", 0.2, 3, 4), ("books_stack", -0.2, 4, -3)):
        env.place(SHARED + asset, (x, 0, 0.082 + board * 0.3356), turn, on=shelf)


def furniture() -> dict:
    """Place the large pieces and the interactive props. Returns the interactive ones by anchor name."""
    env.place(HOME + "bed_single", (0.535, 3.44, 0))
    env.place(HOME + "chair_study", (0.92, 1.60, 0), -78)
    shelf = env.place(HOME + "bookshelf_tall", (3.44, 2.90, 0), -90)  # In front of the wardrobe, so the entrance view shows it.
    env.place(HOME + "curtain_window", (0, 0.9, 0), 90)
    env.place(HOME + "rug_bedroom", (1.95, 2.30, 0), 90)
    desk = env.place(HOME + "desk_study", (0.325, 1.72, 0), 90)
    dressing(desk, shelf)
    return {
        "Desk": desk,
        "Door": env.place(ARCH + "door_interior", (3.6, 0, 0), 180),
        "Wardrobe": env.place(HOME + "wardrobe_double", (3.29, 3.93, 0), -90),
        "Clock": env.place(HOME + "clock_wall", (2.2, 4.5, 1.85), pose=TEN_PAST_SEVEN),
        "Bag": env.place(SHARED + "bag_school", (1.2, 2.72, 0), 84),
        "Lamp": env.place(HOME + "lamp_desk", (-0.46, 0.08, DESK_TOP), on=desk),
        "Book": env.place(SHARED + "book_japanese", (0, -0.08, DESK_TOP), 5, on=desk),
    }


def anchors(targets: dict) -> None:
    rug, talk = (1.95, 2.75, 0), (2.15, 1.50, 0)
    env.anchor("CAM", "Entrance", (2.90, 0.45, env.EYE_HEIGHT), look_at=(1.20, 3.20, 0.85))
    env.anchor("CHR", "Rug", rug, look_at=talk)
    env.anchor("CHR", "Desk", (1.50, 1.25, 0), look_at=(3.0, 0.6, 0))
    env.anchor("DLG", "Rug", talk, look_at=rug)
    env.anchor("EXT", "Door", (3.15, 0.45, 0))
    for name, position, turn in (
            ("Door", (3.15, 0.50, 1.0), 0), ("Wardrobe", (2.75, 3.93, 1.0), 90), ("Desk", (0.85, 2.10, 0.7), -90),
            ("Lamp", (0.70, 1.26, 1.0), -90), ("Book", (0.72, 1.72, 0.95), -90), ("Clock", (2.20, 4.10, 1.5), 180),
            ("Bag", (1.55, 2.72, 0.4), -90)):
        env.anchor("INT", name, position, turn, target=targets[name])


if __name__ == "__main__":
    record = load_metadata(ID)
    env.create(record)
    env.shine((0.80, 0.30, -0.62))
    shell()
    targets = furniture()
    anchors(targets)
    lamp = targets["Lamp"]
    env.spotlight("LampLight", (0.12, -0.06, 0.36), (0.37, 0, -0.93), lamp, (1, 0.7, 0.4), 3, 0.8, 110)
    build.save_source(record)
    print("BUILT", record["source"])
