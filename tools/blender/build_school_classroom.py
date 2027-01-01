# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Classroom.

blender --background --python-exit-code 1 --python tools/blender/build_school_classroom.py

The blackboard wall is at y = 9. Seen from the seats, the windows are on the left, at x = 0,
and the corridor is on the right, at x = 7.2.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import nd_build as build  # noqa: E402
import nd_env as env  # noqa: E402
from nd_paths import load_metadata  # noqa: E402

ID = "nd.env.school.classroom"
ARCH, SCHOOL, SHARED = "nd.arch.school.", "nd.prop.school.", "nd.prop.shared."
WIDTH, DEPTH, HEIGHT = 7.2, 9.0, 3.0
STEP = 1.8
DESK_TOP = 0.70
HANGING, LEAN = (0.437, -0.04, 0.226), (-13.5, 0)  # A bag hangs by one handle on the hook and leans on the desk leg.
PLAYER_DESK = (4, 2)  # Column and row. It is next to the free walkway along the corridor.
BAGS = ((1, 1), (2, 4), (3, 2))  # Not next to the walkway, which a bag would make too narrow.
TWENTY_PAST_EIGHT = {"HandHour": (0, 250, 0), "HandMinute": (0, 120, 0)}


def shell() -> dict:
    """Returns the doors by anchor name."""
    for k in range(4):
        env.place(ARCH + "wall_panel_180", (k * STEP, DEPTH, 0))
        env.place(ARCH + "wall_panel_180", ((k + 1) * STEP, 0, 0), 180)
    doors = {}
    for k in range(5):
        for asset in ("wall_panel_window_180", "window_classroom"):
            env.place(ARCH + asset, (0, k * STEP, 0), 90)
        place = (WIDTH, (k + 1) * STEP, 0)
        if k in (0, 4):
            env.place(ARCH + "wall_panel_door_180", place, -90)
            doors["DoorFront" if k else "DoorBack"] = env.place(ARCH + "door_classroom", place, -90)
        else:
            for asset in ("wall_panel_window_180", "window_corridor"):
                env.place(ARCH + asset, place, -90)
    for x, y, turn in ((0, DEPTH, 0), (WIDTH, DEPTH, -90), (WIDTH, 0, 180), (0, 0, 90)):
        env.place(ARCH + "wall_corner_300", (x, y, 0), turn)
    for i in range(4):
        for k in range(5):
            env.place(ARCH + "floor_board_180", ((i + 1) * STEP, k * STEP, 0), 90)  # The boards run to the blackboard.
            env.place(ARCH + "ceiling_tile_180", (i * STEP, k * STEP, HEIGHT))
    return doors


def furniture() -> dict:
    """Returns the interactive pieces by anchor name."""
    desks = {}
    for row in range(6):
        for column in range(5):
            x, y = 1.2 + column * 1.2, 1.8 + row * 0.92
            desks[column, row] = env.place(SCHOOL + "desk_student", (x, y, 0))
            env.place(SCHOOL + "chair_student", (x, y - 0.26, 0), 180)
    for place in BAGS:
        env.place(SHARED + "bag_school", HANGING, 90, LEAN, on=desks[place])
    lockers = [env.place(SCHOOL + "lockers_open", (x, 0.22, 0), 180) for x in (1.8, 3.6, 5.4)]  # In front of the trim
    for asset, k, x, z in (("books_row_a", 0, 0.0, 0.485), ("books_row_b", 1, 0.36, 0.485), ("books_stack", 2, -0.36, 0.485)):
        env.place(SHARED + asset, (x, -0.02, z), on=lockers[k])
    for x, asset in ((4.65, "notices_a"), (2.55, "notices_b")):
        env.place(SCHOOL + asset, (0, 0, 0), on=env.place(SCHOOL + "notice_board", (x, 0, 1.65), 180))

    desk = desks[PLAYER_DESK]
    textbook = env.place(SHARED + "book_japanese", (-0.13, 0.02, DESK_TOP), 3, on=desk)
    for asset, x, y, turn in (("notebook", 0.11, 0.02, -4), ("pencil", 0.10, -0.15, 6), ("eraser", 0.26, -0.13, 20)):
        env.place(SHARED + asset, (x, y, DESK_TOP), turn, on=desk)

    board = env.place(SCHOOL + "blackboard", (3.6, DEPTH, 1.55))
    env.place(SCHOOL + "board_writing", (0, 0, 0), on=board)
    for asset, x in (("chalk_set", -0.55), ("blackboard_eraser", 0.50)):
        env.place(SCHOOL + asset, (x, -0.066, -0.586), on=board)
    return {"Blackboard": board, "StudentDesk": desk, "Textbook": textbook,
            "TeacherDesk": env.place(SCHOOL + "desk_teacher", (3.6, 7.55, 0), 180),
            "Clock": env.place("nd.prop.home.clock_wall", (3.6, DEPTH, 2.50), pose=TWENTY_PAST_EIGHT)}


def fittings() -> None:
    env.place(ARCH + "view_outside", (0, DEPTH / 2, 0), 90)
    for k in range(5):
        env.place(SCHOOL + "curtain_classroom", (0, k * STEP, 0), 90)
    for x in (1.8, 5.4):
        for y in (1.8, 4.5, 7.2):
            env.place(SCHOOL + "ceiling_light", (x, y, HEIGHT), 90)


def anchors(doors: dict, targets: dict) -> None:
    env.anchor("CAM", "Back", (6.3, 0.6, env.EYE_HEIGHT), look_at=(2.6, 7.6, 1.1))
    teacher, by_window, by_corridor = (3.6, 8.25, 0), (1.3, 7.55, 0), (6.75, 5.3, 0)
    ask, chat = (4.75, 7.50, 0), (2.4, 7.20, 0)
    env.anchor("CHR", "Teacher", teacher, look_at=(3.6, 0, 0))
    env.anchor("CHR", "ByWindow", by_window, look_at=chat)
    env.anchor("CHR", "ByCorridor", by_corridor, look_at=(6.75, 3.0, 0))
    env.anchor("DLG", "Teacher", ask, look_at=teacher)
    env.anchor("DLG", "ByWindow", chat, look_at=by_window)
    for name, y in (("DoorFront", 8.1), ("DoorBack", 0.9)):
        env.anchor("INT", name, (6.6, y, 1.0), 90, target=doors[name])
    env.anchor("INT", "Blackboard", (2.4, 8.45, 1.4), 180, target=targets["Blackboard"])
    env.anchor("INT", "TeacherDesk", (3.6, 8.15, 0.8), target=targets["TeacherDesk"])
    env.anchor("INT", "Clock", (4.9, 8.45, 1.5), look_at=(3.6, DEPTH, 1.5), target=targets["Clock"])
    for name, y, height in (("StudentDesk", 3.90, 0.8), ("Textbook", 3.66, 0.95)):
        env.anchor("INT", name, (6.75, y, height), 270, target=targets[name])
    env.anchor("EXT", "DoorBack", (6.6, 0.9, 0), 90)


if __name__ == "__main__":
    record = load_metadata(ID)
    env.create(record)
    env.shine((0.75, 0.25, -0.62))
    doors = shell()
    fittings()
    anchors(doors, furniture())
    build.save_source(record)
    print("BUILT", record["source"])
