# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the small room that tests the environment pipeline. It is not game content.

blender --background --python-exit-code 1 --python tools/blender/build_environment_test.py

It is lopsided on purpose, so that a mirrored or turned room cannot pass the tests.
EnvironmentBuilderTests.cs compares Unity with some of the numbers below.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import nd_build as build  # noqa: E402
import nd_env as env  # noqa: E402
from home_parts import boards, colliders, finish, span  # noqa: E402
from nd_paths import environment_name, load_metadata  # noqa: E402

ID = "nd.env.home.pipeline_test"
ARCH, HOME, SHARED = "nd.arch.home.", "nd.prop.home.", "nd.prop.shared."


def room(metadata: dict) -> None:
    unique = env.create(metadata)
    name = environment_name(metadata)
    shelf = span((1.20, 2.50, 1.30), (1.75, 2.70, 1.33))
    finish([boards([shelf], unique, "M_Wood_Light", 0.004)], f"SM_{name}_LOD0")
    colliders(name, [shelf], unique)
    env.shine((0.80, 0.30, -0.62))

    for asset, x, y, turn in (
            ("wall_solid_180", 0, 2.7, 0), ("wall_solid_090", 0, 0, 90), ("wall_window_180", 0, 0.9, 90),
            ("wall_solid_180", 1.8, 2.7, -90), ("wall_solid_090", 1.8, 0.9, -90), ("wall_door_180", 1.8, 0, 180),
            ("wall_corner", 0, 2.7, 0), ("wall_corner", 1.8, 2.7, -90), ("wall_corner", 1.8, 0, 180),
            ("wall_corner", 0, 0, 90), ("floor_wood_180", 0, 0, 0), ("floor_wood_090", 0, 1.8, 0),
            ("window_sliding", 0, 0.9, 90)):
        env.place(ARCH + asset, (x, y, 0), turn)
    for asset, y in (("ceiling_plain_180", 0), ("ceiling_plain_090", 1.8)):
        env.place(ARCH + asset, (0, y, 2.4))
    door = env.place(ARCH + "door_interior", (1.8, 0, 0), 180)

    desk = env.place(HOME + "desk_study", (0.325, 1.72, 0), 90)
    env.place(HOME + "chair_study", (0.95, 1.60, 0), -70)
    env.place(HOME + "curtain_window", (0, 0.9, 0), 90)
    lamp = env.place(HOME + "lamp_desk", (-0.46, 0.08, 0.72), on=desk)
    env.spotlight("LampLight", (0.12, -0.06, 0.36), (0.37, 0, -0.93), lamp, (1, 0.7, 0.4), 3, 0.8, 110)
    env.place(HOME + "clock_wall", (0.9, 2.7, 1.85), pose={"HandHour": (0, 215, 0), "HandMinute": (0, 60, 0)})
    book = env.place(SHARED + "book_japanese", (0.05, -0.08, 0.72), 5, on=desk)
    env.place(SHARED + "pencil", (0.03, 0.02, 0.016), 38, on=book)
    # A pencil that leans in every direction tests the full rotation.
    env.place(SHARED + "pencil", (0.35, 0.10, 0.80), 25, (20, -40), on=desk)
    env.place(SHARED + "books_stack", (1.48, 2.60, 1.33), 4)
    bag = env.place(SHARED + "bag_school", (1.58, 2.10, 0), -84)

    env.anchor("CAM", "Entrance", (1.45, 0.30, env.EYE_HEIGHT), look_at=(0.35, 1.95, 0.85))
    env.anchor("CHR", "Student", (1.25, 1.05, 0), 30)
    env.anchor("DLG", "Student", (0.90, 0.50, 0), 150)
    env.anchor("EXT", "Door", (1.35, 0.45, 0))
    for label, place, turn, target in (("Door", (1.35, 0.50, 1.0), 0, door), ("Lamp", (0.60, 1.26, 1.0), -90, lamp),
                                       ("Desk", (0.75, 1.90, 0.9), -90, desk), ("Bag", (1.30, 2.10, 0.5), 90, bag)):
        env.anchor("INT", label, place, turn, target=target)


if __name__ == "__main__":
    record = load_metadata(ID)
    room(record)
    build.save_source(record)
    print("BUILT", record["source"])
