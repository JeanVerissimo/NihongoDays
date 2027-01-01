# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Corridor in front of two classrooms.

blender --background --python-exit-code 1 --python tools/blender/build_school_corridor.py

It runs along y. The outside windows are at x = 0, the classrooms at x = 2.7, and the stairs behind the door at y = 0.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import nd_build as build  # noqa: E402
import nd_env as env  # noqa: E402
from nd_paths import load_metadata  # noqa: E402

ID = "nd.env.school.corridor"
ARCH, SCHOOL = "nd.arch.school.", "nd.prop.school."
WIDTH, LENGTH, HEIGHT = 2.7, 18.0, 3.0
STEP, COUNT = 1.8, 10
DOORS = {0: "ClassOneBack", 4: "ClassOneFront", 5: "ClassTwoBack", 9: "ClassTwoFront"}  # Each classroom is 9 m long.
BOARD, SINK = 3, 5  # Places along the window side. The notice board needs a wall without a window.


def shell() -> dict:
    """Returns the doors by anchor name."""
    doors = {}
    for k in range(COUNT):
        outside, inside = (0, k * STEP, 0), (WIDTH, (k + 1) * STEP, 0)
        for asset in ("wall_panel_180",) if k == BOARD else ("wall_panel_window_180", "window_classroom"):
            env.place(ARCH + asset, outside, 90)
        if k in DOORS:
            env.place(ARCH + "wall_panel_door_180", inside, -90)
            doors[DOORS[k]] = env.place(ARCH + "door_classroom", inside, -90)
        else:
            for asset in ("wall_panel_window_180", "window_corridor"):
                env.place(ARCH + asset, inside, -90)
        for asset, x in (("180", STEP), ("090", WIDTH)):  # The boards run along the corridor.
            env.place(f"{ARCH}floor_board_{asset}", (x, k * STEP, 0), 90)
            env.place(f"{ARCH}ceiling_tile_{asset}", (x, k * STEP, HEIGHT), 90)
    for x in (0, 2.25):
        env.place(ARCH + "wall_panel_045", (x, LENGTH, 0))
        env.place(ARCH + "wall_panel_045", (x + 0.45, 0, 0), 180)
    for asset in ("wall_panel_window_180", "window_corridor"):  # Frosted, because there is no scenery on this side.
        env.place(ARCH + asset, (0.45, LENGTH, 0))
    env.place(ARCH + "wall_panel_door_180", (2.25, 0, 0), 180)
    doors["Stairs"] = env.place(ARCH + "door_hall", (2.25, 0, 0), 180)
    for x, y, turn in ((0, LENGTH, 0), (WIDTH, LENGTH, -90), (WIDTH, 0, 180), (0, 0, 90)):
        env.place(ARCH + "wall_corner_300", (x, y, 0), turn)
    env.place(ARCH + "view_outside", (0, LENGTH / 2, 0), 90)
    return doors


def props():
    """Returns the sink."""
    for k in range(5):
        env.place(SCHOOL + "ceiling_light", (WIDTH / 2, 1.8 + k * 3.6, HEIGHT), 90)
    for sign, y in (("class_sign_a", 7.17), ("class_sign_b", 10.83)):
        env.place(SCHOOL + sign, (WIDTH, y, 2.36), -90)
    middle = (BOARD + 0.5) * STEP
    env.place(SCHOOL + "notices_hall", (0, 0, 0), on=env.place(SCHOOL + "notice_board", (0, middle, 1.65), 90))
    env.place(SCHOOL + "fire_extinguisher", (0, middle + 0.55, 0), 90)
    return env.place(SCHOOL + "sink_hall", (0, (SINK + 0.5) * STEP, 0), 90)


def anchors(doors: dict, sink) -> None:
    by_window, talk = (0.75, 4.6, 0), (1.75, 5.1, 0)
    env.anchor("CAM", "Stairs", (1.75, 0.65, env.EYE_HEIGHT), look_at=(1.1, 12, 1.25))
    env.anchor("CHR", "ByWindow", by_window, look_at=talk)
    env.anchor("CHR", "Sink", (1.02, 9.9, 0), look_at=(0, 9.9, 0))
    env.anchor("CHR", "FarEnd", (1.35, 15.5, 0), look_at=(1.35, 0, 0))
    env.anchor("DLG", "ByWindow", talk, look_at=by_window)
    env.anchor("INT", "Sink", (1.02, 9.9, 0.9), -90, target=sink)
    env.anchor("INT", "Stairs", (1.35, 0.65, 1.0), target=doors["Stairs"])
    env.anchor("EXT", "Stairs", (1.35, 0.65, 0))
    for k, name in DOORS.items():
        y = (k + 0.5) * STEP
        env.anchor("INT", name, (2.1, y, 1.0), 90, target=doors[name])
        env.anchor("EXT", name, (2.1, y, 0), 90)


if __name__ == "__main__":
    record = load_metadata(ID)
    env.create(record)
    env.shine((0.75, 0.25, -0.62))
    anchors(shell(), props())
    build.save_source(record)
    print("BUILT", record["source"])
