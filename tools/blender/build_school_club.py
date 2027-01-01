# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Club Room of the calligraphy club, after school.

blender --background --python-exit-code 1 --python tools/blender/build_school_club.py

The windows are at x = 0 and the corridor at x = 5.4. The members sit on the tatami and look at the works on the wall at y = 7.2.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import nd_build as build  # noqa: E402
import nd_env as env  # noqa: E402
from build_calligraphy_kit import DESK_TOP, MAT_HIGH, SHELF_TOP  # noqa: E402
from nd_paths import load_metadata  # noqa: E402

ID = "nd.env.school.club"
ARCH, SCHOOL, HOME, SHARED = "nd.arch.school.", "nd.prop.school.", "nd.prop.home.", "nd.prop.shared."
WIDTH, DEPTH, HEIGHT = 5.4, 7.2, 3.0
STEP = 1.8
TRIM = 0.02  # Room for the skirting behind furniture
TABLE_TOP, LOCKER_TOP = 0.70, 0.90
MATS = (0.03, 3.57)  # The corner of the tatami next to the windows
DESKS = {(0, 0): "paper_hana", (1, 0): "paper_ei", (0, 1): "paper_blank", (1, 1): None}  # Column and row, and the sheet on the desk
PLAYER_DESK = (1, 0)
TWENTY_PAST_FOUR = {"HandHour": (0, 130, 0), "HandMinute": (0, 120, 0)}


def shell():
    """Returns the door."""
    for k in range(3):
        env.place(ARCH + "wall_panel_180", (k * STEP, DEPTH, 0))
        env.place(ARCH + "wall_panel_180", ((k + 1) * STEP, 0, 0), 180)
    door = None
    for k in range(4):
        for asset in ("wall_panel_window_180", "window_classroom"):
            env.place(ARCH + asset, (0, k * STEP, 0), 90)
        env.place(SCHOOL + "curtain_classroom", (0, k * STEP, 0), 90)
        place = (WIDTH, (k + 1) * STEP, 0)
        if k == 0:
            env.place(ARCH + "wall_panel_door_180", place, -90)
            door = env.place(ARCH + "door_classroom", place, -90)
        elif k == 3:
            for asset in ("wall_panel_window_180", "window_corridor"):
                env.place(ARCH + asset, place, -90)
        else:
            env.place(ARCH + "wall_panel_180", place, -90)
    for x, y, turn in ((0, DEPTH, 0), (WIDTH, DEPTH, -90), (WIDTH, 0, 180), (0, 0, 90)):
        env.place(ARCH + "wall_corner_300", (x, y, 0), turn)
    for i in range(3):
        for k in range(4):
            env.place(ARCH + "floor_board_180", ((i + 1) * STEP, k * STEP, 0), 90)
            env.place(ARCH + "ceiling_tile_180", (i * STEP, k * STEP, HEIGHT))
    env.place(ARCH + "view_outside", (0, DEPTH / 2, 0), 90)
    for x in (1.35, 4.05):
        for y in (1.8, 5.4):
            env.place(SCHOOL + "ceiling_light", (x, y, HEIGHT), 90)
    return door


def writing_places() -> dict:
    """Tatami, desks and tools. Returns the interactive pieces by anchor name."""
    for i in range(2):
        for k in range(2):  # Mats of neighbors run across each other, as in a real tatami room.
            env.place(SCHOOL + "tatami_mat", (MATS[0] + 0.9 + i * STEP, MATS[1] + 0.9 + k * STEP, 0), 90 * ((i + k) % 2))
    found = {}
    for (i, k), paper in DESKS.items():
        x, y = 0.97 + i * 1.75, 4.72 + k * 1.72
        desk = env.place(SCHOOL + "desk_low", (x, y, MAT_HIGH))
        env.place(SCHOOL + "cushion_floor", (x, y - 0.50, MAT_HIGH), 4 * (i - k))
        if not paper:
            env.place(SHARED + "books_stack", (-0.25, 0.02, DESK_TOP), 12, on=desk)
            continue
        sheet = env.place(SCHOOL + paper, (-0.10, 0, DESK_TOP), on=desk)
        stone = env.place(SCHOOL + "inkstone", (0.19, 0.09, DESK_TOP), on=desk)
        brush = env.place(SCHOOL + "brush_calligraphy", (0.36, 0.01, DESK_TOP), on=desk)
        if (i, k) == PLAYER_DESK:
            found.update(Paper=sheet, Inkstone=stone, Brush=brush)
    return found


def furniture() -> dict:
    """Returns the interactive pieces by anchor name."""
    table = env.place(SCHOOL + "table_reading", (1.55, 1.95, 0))
    large = env.place(SCHOOL + "paper_large", (0.08, -0.12, TABLE_TOP), on=table)
    env.place(SCHOOL + "brush_large", (-0.62, 0.28, TABLE_TOP), 15, on=table)
    env.place(SCHOOL + "ink_bottle", (-0.80, 0.34, TABLE_TOP), 20, on=table)
    for x, turn in ((1.15, 3), (1.95, -4)):
        env.place(SCHOOL + "chair_student", (x, 2.48, 0), turn)
    lockers = env.place(SCHOOL + "lockers_open", (1.25, 0.22, 0), 180)
    env.place(SHARED + "bag_school", (0.60, 0.02, LOCKER_TOP), on=lockers)
    env.place(SHARED + "books_stack", (-0.55, 0, LOCKER_TOP), 10, on=lockers)
    env.place(SHARED + "books_row_b", (0.36, -0.02, 0.485), on=lockers)

    wall = DEPTH - TRIM
    shelf = env.place(SCHOOL + "shelf_calligraphy", (4.58, wall, 0))
    brushes = env.place(SCHOOL + "rack_brushes", (-0.42, -0.19, SHELF_TOP), on=shelf)
    bottle = env.place(SCHOOL + "ink_bottle", (0.10, -0.20, SHELF_TOP), -8, on=shelf)
    env.place(SCHOOL + "ink_bottle", (0.19, -0.16, SHELF_TOP), 14, on=shelf)
    env.place(SCHOOL + "plant_pot", (4.90, 5.90, 0), 30)
    sink = env.place(SCHOOL + "sink_hall", (WIDTH - TRIM, 2.72, 0), -90)
    env.place(HOME + "bin_waste", (WIDTH - 0.20, 3.86, 0), -90)
    return {"LargePaper": large, "Supplies": shelf, "BrushRack": brushes, "InkBottle": bottle, "Sink": sink,
            "DryingRack": env.place(SCHOOL + "rack_drying", (WIDTH - TRIM, 4.50, 0), -90)}


def walls() -> dict:
    """Works and notices. Returns the interactive pieces by anchor name."""
    board = env.place(SCHOOL + "notice_board", (3.35, 0, 1.60), 180)
    env.place(HOME + "clock_wall", (3.35, 0, 2.45), 180, pose=TWENTY_PAST_FOUR)
    env.place(SCHOOL + "sign_club", (4.72, 0, 1.62), 180)
    env.place(SCHOOL + "banner_club", (1.85, DEPTH, 1.85))
    env.place(SCHOOL + "scroll_progress", (3.25, DEPTH, 2.55))
    return {"Notices": env.place(SCHOOL + "notices_club", (0, 0, 0), on=board), "Scroll": env.place(SCHOOL + "scroll_once", (0.45, DEPTH, 2.55)),
            "WorksNature": env.place(SCHOOL + "works_nature", (1.25, 0, 1.62), 180), "WorksDreams": env.place(SCHOOL + "works_dreams", (WIDTH, 2.72, 1.60), -90)}


def anchors(targets: dict) -> None:
    leader, ask, member, talk = (2.95, 1.90, 0), (3.60, 2.75, 0), (2.72, 5.94, 0), (3.75, 5.40, 0)
    env.anchor("CAM", "Entrance", (4.75, 0.65, env.EYE_HEIGHT), look_at=(2.1, 6.4, 1.05))
    env.anchor("CHR", "Leader", leader, look_at=ask)
    env.anchor("CHR", "Member", member, look_at=(2.72, DEPTH, 0))
    env.anchor("CHR", "Shelf", (4.00, 6.35, 0), look_at=(4.30, DEPTH, 0))
    env.anchor("DLG", "Leader", ask, look_at=leader)
    env.anchor("DLG", "Member", talk, look_at=member)
    env.anchor("EXT", "Door", (4.8, 0.9, 0), 90)
    for name, position, turn in (
            ("Door", (4.8, 0.9, 1.0), 90), ("Paper", (2.72, 4.20, 0.8), 180), ("Inkstone", (2.90, 4.20, 0.8), 180), ("Brush", (3.08, 4.20, 0.8), 180),
            ("LargePaper", (1.55, 1.05, 1.0), 180), ("Supplies", (4.45, 6.45, 1.0), 180), ("BrushRack", (4.05, 6.45, 1.2), 180), ("InkBottle", (4.55, 6.45, 1.2), 180),
            ("DryingRack", (4.55, 4.50, 1.0), 90), ("Sink", (4.50, 2.72, 1.0), 90), ("WorksDreams", (4.45, 2.30, 1.5), 90), ("WorksNature", (1.25, 0.95, 1.5), 0),
            ("Notices", (3.35, 0.65, 1.5), 0), ("Scroll", (0.45, 6.70, 1.5), 180)):
        env.anchor("INT", name, position, turn, target=targets[name])


if __name__ == "__main__":
    record = load_metadata(ID)
    env.create(record)
    env.shine((0.80, 0.22, -0.52))
    anchors({"Door": shell(), **writing_places(), **furniture(), **walls()})
    build.save_source(record)
    print("BUILT", record["source"])
