# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Classroom. The small props and the final anchors follow.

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
ARCH, SCHOOL = "nd.arch.school.", "nd.prop.school."
WIDTH, DEPTH, HEIGHT = 7.2, 9.0, 3.0
STEP = 1.8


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
    for row in range(6):
        for column in range(5):
            x, y = 1.2 + column * 1.2, 1.8 + row * 0.92
            env.place(SCHOOL + "desk_student", (x, y, 0))
            env.place(SCHOOL + "chair_student", (x, y - 0.26, 0), 180)
    for x in (1.8, 3.6, 5.4):  # Just in front of the trim on the wall
        env.place(SCHOOL + "lockers_open", (x, 0.22, 0), 180)
    for x in (2.55, 4.65):
        env.place(SCHOOL + "notice_board", (x, 0, 1.65), 180)
    return {"Blackboard": env.place(SCHOOL + "blackboard", (3.6, DEPTH, 1.55)),
            "TeacherDesk": env.place(SCHOOL + "desk_teacher", (3.6, 7.55, 0), 180)}


def anchors(doors: dict, targets: dict) -> None:
    env.anchor("CAM", "Back", (6.3, 0.6, env.EYE_HEIGHT), look_at=(2.6, 7.6, 1.1))
    env.anchor("CHR", "Teacher", (3.6, 8.25, 0), look_at=(3.6, 0, 0))
    for name, y in (("DoorFront", 8.1), ("DoorBack", 0.9)):
        env.anchor("INT", name, (6.6, y, 1.0), 90, target=doors[name])
    env.anchor("INT", "Blackboard", (2.4, 8.45, 1.4), 180, target=targets["Blackboard"])
    env.anchor("INT", "TeacherDesk", (3.6, 8.15, 0.8), target=targets["TeacherDesk"])
    env.anchor("EXT", "DoorBack", (6.6, 0.9, 0), 90)


if __name__ == "__main__":
    record = load_metadata(ID)
    env.create(record)
    env.shine((0.75, 0.25, -0.62))
    anchors(shell(), furniture())
    build.save_source(record)
    print("BUILT", record["source"])
