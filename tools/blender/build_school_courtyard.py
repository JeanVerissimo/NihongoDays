# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Courtyard in the lunch break of a spring day.

blender --background --python-exit-code 1 --python tools/blender/build_school_courtyard.py

The school building is at y = 0 and x = 0, the main gate at y = 25.2 and the long fence at x = 19.8.
A straight path leads from the entrance to the gate. The large cherry tree stands on the lawn to the right of it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import nd_build as build  # noqa: E402
import nd_env as env  # noqa: E402
from build_courtyard_architecture import FLOOR_HIGH  # noqa: E402
from nd_paths import load_metadata  # noqa: E402

ID = "nd.env.school.courtyard"
ARCH, SCHOOL = "nd.arch.school.", "nd.prop.school."
STEP, COLUMNS, ROWS = 1.8, 11, 14
WIDTH, DEPTH = COLUMNS * STEP, ROWS * STEP
PATH = (3, 4)  # Columns between the entrance and the gate
AXIS = 7.2  # Middle of the path
TREE = (15.3, 11.7)
TEN_TO_ONE = {"HandHour": (0, 25, 0), "HandMinute": (0, 300, 0), "HandHourBack": (0, -25, 0), "HandMinuteBack": (0, -300, 0)}


def paved(column: int, row: int) -> bool:
    around_tree = 7 <= column <= 9 and 5 <= row <= 7
    return column in PATH or row < 2 or (row >= 12 and column < 3) or around_tree or (row == 6 and column in (5, 6))


def ground() -> None:
    for column in range(COLUMNS):
        for row in range(ROWS):
            place = (column * STEP, row * STEP, 0)
            env.place(ARCH + ("floor_paving_180" if paved(column, row) else "floor_grass_180"), place)
            # Edge stones wherever paving meets grass
            if column + 1 < COLUMNS and paved(column, row) != paved(column + 1, row):
                env.place(ARCH + "floor_curb_180", ((column + 1) * STEP, row * STEP, 0), 90)
            if row + 1 < ROWS and paved(column, row) != paved(column, row + 1):
                env.place(ARCH + "floor_curb_180", (column * STEP, (row + 1) * STEP, 0))


def building() -> dict:
    """Both wings of the school. Returns the door."""
    for level in range(2):
        z = level * FLOOR_HIGH
        for k in range(ROWS):  # Every fifth piece of the long wing has no window.
            env.place(ARCH + ("wall_facade_180" if k % 5 == 4 else "wall_facade_window_180"), (0, k * STEP, z), 90)
        for k in range(COLUMNS):
            if level or k not in PATH:
                env.place(ARCH + ("wall_facade_180" if k in (0, 10) else "wall_facade_window_180"), ((k + 1) * STEP, 0, z), 180)
    entrance = (AXIS + STEP, 0, 0)
    env.place(ARCH + "wall_facade_entrance_360", entrance, 180)
    for k in range(ROWS):
        env.place(ARCH + "wall_parapet_180", (0, k * STEP, 2 * FLOOR_HIGH), 90)
    for k in range(COLUMNS):
        env.place(ARCH + "wall_parapet_180", ((k + 1) * STEP, 0, 2 * FLOOR_HIGH), 180)
    env.place(ARCH + "canopy_entrance", (AXIS, 0, 0), 180)
    return {"Door": env.place(ARCH + "door_entrance", entrance, 180)}


def border() -> dict:
    """Fence, hedges, gate and the neighborhood behind them. Returns the gate."""
    for k in range(ROWS):
        env.place(ARCH + "wall_fence_180", (WIDTH, (k + 1) * STEP, 0), -90)
    for k in range(COLUMNS):
        if k not in PATH:
            env.place(ARCH + "wall_fence_180", (k * STEP, DEPTH, 0))
    for k in range(2, ROWS):
        env.place(SCHOOL + "hedge_clipped", (WIDTH - 0.32, (k + 0.5) * STEP, 0), 90 if k % 2 else -90, baked=False)
    for k in range(5, COLUMNS - 1):
        env.place(SCHOOL + "hedge_clipped", ((k + 0.5) * STEP + 0.06, DEPTH - 0.32, 0), 180 * (k % 2), baked=False)
    env.place(ARCH + "view_town", (WIDTH / 2, DEPTH / 2, 0), baked=False)
    return {"Gate": env.place(ARCH + "gate_main", (PATH[0] * STEP, DEPTH - 0.02, 0))}


def plants() -> dict:
    found = {"Tree": env.place(SCHOOL + "tree_cherry_large", (*TREE, 0), 20, baked=False)}
    for kind, x, y, turn in (("a", 2.75, 13.0, 0), ("b", 16.9, 5.6, 70), ("a", 11.6, 20.3, 130), ("b", 16.6, 18.6, 200)):
        env.place(f"{SCHOOL}tree_cherry_{kind}", (x, y, 0), turn, baked=False)
    for x, y, turn in ((*TREE, 0), (2.9, 12.6, 40), (16.4, 6.2, 80), (11.4, 19.4, 120), (16.2, 18.2, 160), (8.2, 19.2, 200), (12.6, 13.9, 240), (7.0, 9.0, 300)):
        env.place(SCHOOL + "petals_fallen", (x, y, 0.001), turn, baked=False)
    beds = [env.place(SCHOOL + "bed_tulips", (x, y, 0), turn, baked=False) for x, y, turn in
            ((9.72, 5.1, 90), (9.72, 7.3, 90), (4.68, 9.2, -90), (0.62, 6.4, 90), (0.62, 9.1, 90), (0.62, 17.2, 90), (0.62, 19.9, 90))]
    for x, y, turn in ((10.5, 23.9, 0), (12.9, 24.0, 90), (4.75, 20.6, 30), (18.4, 15.9, 200), (18.5, 8.4, 60), (1.0, 15.0, 120), (13.3, 4.6, 10), (18.6, 23.9, 60)):
        env.place(SCHOOL + "shrub_azalea", (x, y, 0), turn, baked=False)
    for k, (x, y) in enumerate(((3.6, 7.4), (2.0, 7.6), (3.9, 15.9), (2.2, 17.9), (3.6, 19.6), (11.3, 5.2), (11.2, 8.6), (14.6, 7.0), (17.2, 7.4), (10.2, 14.2), (12.3, 16.4),
                                (15.0, 16.2), (17.9, 16.9), (10.6, 18.2), (14.2, 19.8), (14.6, 22.6), (17.4, 21.6), (11.2, 22.2))):
        env.place(SCHOOL + "grass_tufts", (x, y, 0), 90 * (k % 4) + 7 * k, baked=False)
    for x in (4.72, 9.68):
        found["Pansies"] = env.place(SCHOOL + "planter_pansies", (x, 0.46, 0), 180, baked=False)
    return found | {"Tulips": beds[0]}


def furniture() -> dict:
    """Returns the interactive pieces by anchor name."""
    found = {"RingBench": env.place(SCHOOL + "bench_ring", (*TREE, 0), 30)}
    for y in (7.0, 15.2, 18.2):
        found["Bench"] = env.place(SCHOOL + "bench_garden", (4.72, y, 0), 90)
    env.place(SCHOOL + "bench_garden", (9.70, 16.2, 0), -90)
    found["Fountain"] = env.place(SCHOOL + "fountain_drinking", (13.5, 0.03, 0), 180)
    env.place(SCHOOL + "machine_vending", (16.9, 0.45, 0), 180)
    found["Clock"] = env.place(SCHOOL + "clock_yard", (9.75, 9.9, 0), pose=TEN_TO_ONE)
    found["NoticeBoard"] = env.place(SCHOOL + "board_outdoor", (2.75, 4.6, 0))
    found["WelcomeSign"] = env.place(SCHOOL + "sign_welcome", (9.35, 24.1, 0))
    found["FlowerSign"] = env.place(SCHOOL + "sign_flowers", (9.72, 4.0, 0))
    env.place(SCHOOL + "rack_bicycle", (2.6, 24.1, 0))
    found["BicycleSign"] = env.place(SCHOOL + "sign_bicycles", (4.55, 24.85, 0))
    for kind, x, turn in (("blue", 1.70, 1), ("wine", 2.30, -2), ("blue", 3.50, 2)):
        found["Bicycle"] = env.place(f"{SCHOOL}bicycle_{kind}", (x, 23.72, 0), 180 + turn)
    found["WateringCan"] = env.place(SCHOOL + "can_watering", (10.45, 6.2, 0), 40)
    return found


def anchors(targets: dict) -> None:
    env.anchor("CAM", "Entrance", (7.0, 2.1, env.EYE_HEIGHT), look_at=(10.6, 13.0, 1.75))
    env.anchor("CAM", "Gate", (6.6, 23.6, env.EYE_HEIGHT), look_at=(8.3, 8.0, 2.1))
    tree, friend = (13.55, 10.9, 0), (12.75, 11.9, 0)
    gate, guest = (6.5, 21.4, 0), (7.5, 20.6, 0)
    env.anchor("CHR", "Tree", tree, look_at=friend)
    env.anchor("CHR", "Gate", gate, look_at=guest)
    env.anchor("CHR", "Garden", (10.85, 7.2, 0), look_at=(9.7, 7.2, 0))
    env.anchor("DLG", "Tree", friend, look_at=tree)
    env.anchor("DLG", "Gate", guest, look_at=gate)
    env.anchor("EXT", "Door", (AXIS, 1.0, 0), 0)
    env.anchor("EXT", "Gate", (AXIS, 24.2, 0), 180)
    for name, position, turn in (
            ("Door", (AXIS, 1.0, 1.0), 0), ("Gate", (AXIS, 24.2, 1.0), 180), ("Tree", (15.3, 9.9, 1.5), 180), ("RingBench", (14.0, 12.9, 0.6), 90),
            ("Bench", (5.5, 18.2, 0.6), -90), ("Tulips", (8.8, 5.1, 0.6), 90), ("Pansies", (9.7, 1.35, 0.6), 0), ("Fountain", (13.5, 1.15, 1.0), 0),
            ("Clock", (8.9, 9.3, 1.5), 120), ("NoticeBoard", (2.75, 3.6, 1.5), 180), ("WelcomeSign", (8.9, 23.2, 1.3), 180), ("FlowerSign", (9.5, 3.2, 1.0), 180),
            ("Bicycle", (4.2, 23.4, 0.8), 90), ("BicycleSign", (4.55, 24.1, 1.2), 180), ("WateringCan", (11.1, 5.9, 0.5), -90)):
        env.anchor("INT", name, position, turn, target=targets[name])


if __name__ == "__main__":
    record = load_metadata(ID)
    env.create(record)
    env.shine((-0.52, -0.34, -0.80))
    ground()
    anchors({**building(), **border(), **plants(), **furniture()})
    build.save_source(record)
    print("BUILT", record["source"])
