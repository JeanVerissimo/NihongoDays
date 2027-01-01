# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Kitchen of the home, with breakfast on the table.

blender --background --python-exit-code 1 --python tools/blender/build_home_kitchen.py

The units stand along the wall at y = 4.5, with the sink below a window. The table is beside the window at x = 0, and the
door is in the wall at y = 0.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import nd_build as build  # noqa: E402
import nd_env as env  # noqa: E402
from build_kitchen_furniture import BURNERS, TRIVET  # noqa: E402
from nd_paths import load_metadata  # noqa: E402

ID = "nd.env.home.kitchen"
ARCH, HOME = "nd.arch.home.", "nd.prop.home."
WORKTOP, TABLE_TOP, CUPBOARD_TOP = 0.85, 0.70, 0.85
TWENTY_PAST_SEVEN = {"HandHour": (0, 220, 0), "HandMinute": (0, 120, 0)}


def shell() -> None:
    for asset, x, y, turn in (
            ("wall_window_180", 0, 4.5, 0), ("wall_solid_180", 1.8, 4.5, 0),
            ("wall_solid_090", 0, 0, 90), ("wall_window_180", 0, 0.9, 90), ("wall_solid_180", 0, 2.7, 90),
            ("wall_solid_180", 3.6, 4.5, -90), ("wall_solid_180", 3.6, 2.7, -90), ("wall_solid_090", 3.6, 0.9, -90),
            ("wall_door_180", 3.6, 0, 180), ("wall_solid_180", 1.8, 0, 180),
            ("wall_corner", 0, 4.5, 0), ("wall_corner", 3.6, 4.5, -90), ("wall_corner", 3.6, 0, 180), ("wall_corner", 0, 0, 90),
            ("window_sliding", 0, 4.5, 0), ("window_sliding", 0, 0.9, 90)):
        env.place(ARCH + asset, (x, y, 0), turn)
    for surface, height in (("floor_wood", 0), ("ceiling_plain", 2.4)):
        for x in (0, 1.8):
            for size, y in (("180", 0), ("180", 1.8), ("090", 3.6)):
                env.place(f"{ARCH}{surface}_{size}", (x, y, height))


def breakfast():
    """Two meals across from each other. Rice stands on the left and soup on the right. Returns one of the bowls of rice."""
    table = env.place(HOME + "table_dining", (1.0, 1.8, 0), 90)
    bowls = []
    for side in (1, -1):
        # Positions as the person who eats sees them: to the right, and away from the edge of the table.
        for asset, right, away, turn in (("bowl_rice", -0.10, 0.125, 0), ("bowl_soup", 0.10, 0.125, 0), ("plate_fish", 0.0, 0.275, 0),
                                         ("cup_tea", 0.195, 0.225, 0), ("chopsticks", 0.0, 0.045, 0)):
            placed = env.place(HOME + asset, (side * (right - 0.28), side * (away - 0.40), TABLE_TOP), turn + (0 if side > 0 else 180), on=table)
            if asset == "bowl_rice":
                bowls.append(placed)
    for asset, x, y, turn in (("bowl_fruit", 0.40, -0.19, 20), ("plate_egg", 0.0, 0.0, 75), ("milk_carton", -0.36, 0.20, -53)):
        env.place(HOME + asset, (x, y, TABLE_TOP), turn, on=table)
    for x, y, turn in ((0.50, 2.10, 90), (0.50, 1.50, 90), (1.51, 2.08, -87), (1.56, 1.48, -96)):
        env.place(HOME + "chair_study", (x, y, 0), turn)
    return bowls[0]


def furniture() -> dict:
    """Returns the interactive pieces by anchor name."""
    sink = env.place(HOME + "counter_sink", (0.9, 4.5, 0))
    stove = env.place(HOME + "counter_stove", (2.25, 4.5, 0))
    env.place(HOME + "hood_range", (2.25, 4.5, 0))
    fridge = env.place(HOME + "fridge", (3.10, 4.5, 0))
    cupboard = env.place(HOME + "cupboard_dish", (3.6, 2.45, 0), -90)
    rice = breakfast()
    env.place(HOME + "lamp_pendant", (1.0, 1.8, 2.4))
    env.place(HOME + "curtain_window", (0, 0.9, 0), 90)
    env.place(HOME + "mat_kitchen", (0.95, 3.56, 0))
    env.place(HOME + "dish_rack", (-0.64, -0.33, WORKTOP), on=sink)
    env.place(HOME + "board_cutting", (0.64, -0.36, WORKTOP), 4, on=sink)
    env.place(HOME + "shopping_list", (-0.06, -0.633, 1.42), on=fridge)
    return {
        "Sink": sink, "Stove": stove, "Fridge": fridge, "Cupboard": cupboard, "Breakfast": rice,
        "Door": env.place(ARCH + "door_interior", (3.6, 0, 0), 180),
        "Kettle": env.place(HOME + "kettle", (BURNERS[0], -0.345, TRIVET), 35, on=stove),
        "Pot": env.place(HOME + "pot_cooking", (BURNERS[1], -0.345, TRIVET), 28, on=stove),
        "RiceCooker": env.place(HOME + "rice_cooker", (0.26, -0.21, CUPBOARD_TOP), on=cupboard),
        "Microwave": env.place(HOME + "microwave", (-0.17, -0.20, CUPBOARD_TOP), on=cupboard),
        "Clock": env.place(HOME + "clock_wall", (3.10, 4.5, 2.06), pose=TWENTY_PAST_SEVEN),
        "Calendar": env.place(HOME + "calendar_wall", (0, 3.20, 1.50), 90),
        "Bin": env.place(HOME + "bin_waste", (3.42, 3.25, 0), -90),
    }


def anchors(targets: dict) -> None:
    cook, talk = (1.00, 3.35, 0), (2.10, 2.95, 0)
    env.anchor("CAM", "Entrance", (3.05, 0.42, env.EYE_HEIGHT), look_at=(1.45, 3.40, 0.95))
    env.anchor("CHR", "Sink", cook, look_at=(1.00, 4.5, 0))
    env.anchor("CHR", "Table", (2.25, 1.80, 0), look_at=(1.0, 1.8, 0))
    env.anchor("DLG", "Sink", talk, look_at=cook)
    env.anchor("EXT", "Door", (2.70, 0.50, 0))
    for name, position, turn in (
            ("Door", (2.70, 0.50, 1.0), 0), ("Sink", (0.90, 3.35, 0.9), 180), ("Stove", (2.25, 3.35, 0.8), 180),
            ("Kettle", (2.10, 3.35, 1.0), 180), ("Pot", (2.40, 3.35, 1.0), 180), ("Fridge", (2.95, 3.30, 1.1), 180),
            ("Cupboard", (2.68, 2.45, 0.6), 90), ("RiceCooker", (2.70, 2.19, 1.0), 90), ("Microwave", (2.70, 2.62, 1.0), 90),
            ("Breakfast", (2.20, 1.80, 0.75), -90), ("Clock", (2.95, 3.25, 1.5), 180), ("Calendar", (0.60, 3.10, 1.5), -90),
            ("Bin", (2.90, 3.25, 0.5), 90)):
        env.anchor("INT", name, position, turn, target=targets[name])


if __name__ == "__main__":
    record = load_metadata(ID)
    env.create(record)
    env.shine((0.74, -0.36, -0.60))
    shell()
    anchors(furniture())
    build.save_source(record)
    print("BUILT", record["source"])
