# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Cafeteria of the school at lunch time.

blender --background --python-exit-code 1 --python tools/blender/build_school_cafeteria.py

The windows are at x = 0 and the doors to the corridor at x = 10.8. The kitchen is behind the serving counter, at y = 14.4.
Visitors enter near y = 0, buy a ticket, take a tray on the right and walk along the counter to the left.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import nd_build as build  # noqa: E402
import nd_env as env  # noqa: E402
from build_cafeteria_kit import COUNTER_TOP, TABLE_TOP  # noqa: E402
from nd_paths import load_metadata  # noqa: E402

ID = "nd.env.school.cafeteria"
ARCH, SCHOOL, HOME = "nd.arch.school.", "nd.prop.school.", "nd.prop.home."
WIDTH, DEPTH, HEIGHT = 10.8, 14.4, 3.0
STEP = 1.8
TRIM = 0.02  # Room for the skirting behind furniture
DOORS = {0: "DoorMain", 5: "DoorSide"}  # Places along the corridor
COUNTER = 12.2
COLUMNS, ROWS, SEATS = (1.9, 5.0, 8.1), (2.6, 5.4, 8.2), (-0.60, 0.0, 0.60)
# Table, side and seat of every meal. Side 1 is toward the corridor.
MEALS = {(1, 1, 1, 1): "meal_curry", (1, 1, -1, 1): "meal_ramen", (1, 1, 1, 0): "meal_set", (0, 1, 1, 2): "meal_set", (0, 2, -1, 1): "meal_curry",
         (2, 2, -1, 0): "meal_ramen", (2, 2, 1, 0): "meal_curry", (2, 0, -1, 2): "meal_set", (0, 0, 1, 1): "meal_ramen"}
TWENTY_PAST_TWELVE = {"HandHour": (0, 10, 0), "HandMinute": (0, 120, 0)}


def shell() -> dict:
    """Returns the doors by anchor name."""
    for k in range(6):
        env.place(ARCH + "wall_panel_180", (k * STEP, DEPTH, 0))
        env.place(ARCH + "wall_panel_180", ((k + 1) * STEP, 0, 0), 180)
    doors = {}
    for k in range(8):
        for asset in ("wall_panel_window_180", "window_classroom"):
            env.place(ARCH + asset, (0, k * STEP, 0), 90)
        env.place(SCHOOL + "curtain_classroom", (0, k * STEP, 0), 90)
        place = (WIDTH, (k + 1) * STEP, 0)
        if k in DOORS:
            env.place(ARCH + "wall_panel_door_180", place, -90)
            doors[DOORS[k]] = env.place(ARCH + "door_hall", place, -90)
        else:
            env.place(ARCH + "wall_panel_180", place, -90)
    for x, y, turn in ((0, DEPTH, 0), (WIDTH, DEPTH, -90), (WIDTH, 0, 180), (0, 0, 90)):
        env.place(ARCH + "wall_corner_300", (x, y, 0), turn)
    for i in range(6):
        for k in range(8):
            env.place(ARCH + "floor_board_180", ((i + 1) * STEP, k * STEP, 0), 90)
            env.place(ARCH + "ceiling_tile_180", (i * STEP, k * STEP, HEIGHT))
    env.place(ARCH + "view_outside", (0, DEPTH / 2, 0), 90)
    for x in (2.7, 8.1):
        for y in (1.8, 5.4, 9.0, 13.2):
            env.place(SCHOOL + "ceiling_light", (x, y, HEIGHT), 90)
    return doors


def tables() -> dict:
    """Returns the interactive pieces by anchor name."""
    found = {}
    for i, x in enumerate(COLUMNS):
        for k, y in enumerate(ROWS):
            placed = env.place(SCHOOL + "table_cafeteria", (x, y, 0), 90)
            condiments = env.place(SCHOOL + "condiments", (0, 0, TABLE_TOP), 180 * ((i + k) % 2), on=placed)
            for side in (1, -1):
                for seat, along in enumerate(SEATS):
                    meal = MEALS.get((i, k, side, seat))
                    pulled = 0.12 if meal else 0  # Somebody eats here.
                    env.place(SCHOOL + "chair_cafeteria", (x + side * (0.47 + pulled), y + along, 0), -90 * side)
                    if meal:  # Table positions: x runs along the table, and -y is the side toward the corridor.
                        tray = env.place(SCHOOL + meal, (along, -side * 0.225, TABLE_TOP), 0 if side > 0 else 180, on=placed)
                        found.setdefault({"meal_curry": "Curry", "meal_ramen": "Ramen", "meal_set": "MealSet"}[meal], tray)
            if (i, k) == (1, 1):
                found["Condiments"] = condiments
    return found


def serving() -> dict:
    """The counter and the kitchen behind it. Returns the interactive pieces by anchor name."""
    units = [env.place(SCHOOL + "counter_serving", (2.7 + k * STEP, COUNTER, 0)) for k in range(4)]
    for sign, x in (("sign_rice", 2.7), ("sign_set", 4.5), ("sign_noodles", 6.3), ("sign_return", 9.9)):
        env.place(SCHOOL + sign, (x, COUNTER - 0.42, HEIGHT))
    pans = env.place(SCHOOL + "pans_serving", (0, 0.13 - 0.02, COUNTER_TOP), on=units[1])
    env.place(SCHOOL + "jar_rice", (-0.10, 0.13, COUNTER_TOP), on=units[0])
    for asset, x in (("meal_ramen", -0.35), ("meal_ramen", 0.25)):
        env.place(SCHOOL + asset, (x, 0.13, COUNTER_TOP), on=units[2])
    trays = env.place(SCHOOL + "trays_stack", (0.45, 0.10, COUNTER_TOP), on=units[3])
    env.place(SCHOOL + "trays_stack", (-0.10, 0.10, COUNTER_TOP), on=units[3])
    for asset, x in (("fridge_kitchen", 2.2), ("worktable_kitchen", 3.6), ("range_kitchen", 5.4), ("worktable_kitchen", 7.2), ("fridge_kitchen", 8.6)):
        env.place(SCHOOL + asset, (x, DEPTH - TRIM, 0))
    return {"Food": pans, "Trays": trays, "Return": env.place(SCHOOL + "station_return", (9.9, COUNTER, 0))}


def machines() -> dict:
    """Everything along the walls. Returns the interactive pieces by anchor name."""
    wall = WIDTH - TRIM
    first = env.place(SCHOOL + "machine_vending", (wall, 5.68, 0), -90)
    env.place(SCHOOL + "machine_vending", (wall, 6.71, 0), -90)
    env.place(HOME + "bin_waste", (WIDTH - 0.20, 4.98, 0), -90)
    env.place(SCHOOL + "notices_hall", (0, 0, 0), on=env.place(SCHOOL + "notice_board", (3.6, 0, 1.65), 180))
    env.place(HOME + "clock_wall", (5.4, 0, 2.50), 180, pose=TWENTY_PAST_TWELVE)
    env.place(SCHOOL + "poster_meal", (7.2, 0, 1.65), 180)
    for x, y, turn in ((0.55, 0.55, 0), (8.4, 0.52, 60)):
        env.place(SCHOOL + "plant_pot", (x, y, 0), turn)
    return {"VendingMachine": first, "TicketMachine": env.place(SCHOOL + "machine_ticket", (wall, 2.35, 0), -90),
            "Menu": env.place(SCHOOL + "menu_cafeteria", (WIDTH, 3.75, 1.62), -90), "Water": env.place(SCHOOL + "dispenser_water", (TRIM, 11.0, 0), 90)}


def anchors(targets: dict) -> None:
    cook, order, student, talk = (4.4, 13.10, 0), (4.4, 11.05, 0), (6.55, 6.85, 0), (6.55, 8.00, 0)
    env.anchor("CAM", "Entrance", (10.1, 0.75, env.EYE_HEIGHT), look_at=(4.3, 9.4, 0.95))
    env.anchor("CHR", "Cook", cook, look_at=order)
    env.anchor("CHR", "Student", student, look_at=talk)
    env.anchor("CHR", "TicketMachine", (9.75, 3.05, 0), look_at=(10.6, 2.6, 0))
    env.anchor("DLG", "Cook", order, look_at=cook)
    env.anchor("DLG", "Student", talk, look_at=student)
    for name, y in (("DoorMain", 0.9), ("DoorSide", 9.9)):
        env.anchor("INT", name, (10.2, y, 1.0), 90, target=targets[name])
        env.anchor("EXT", name, (10.2, y, 0), 90)
    for name, position, turn in (
            ("TicketMachine", (9.85, 2.35, 1.2), 90), ("Menu", (9.75, 3.75, 1.5), 90), ("VendingMachine", (9.55, 5.68, 1.1), 90),
            ("Trays", (8.55, 11.05, 1.0), 180), ("Food", (4.5, 11.05, 1.0), 180), ("Return", (9.9, 11.20, 1.0), 180), ("Water", (0.98, 11.0, 1.0), -90),
            ("Curry", (6.50, 5.4, 0.8), -90), ("MealSet", (6.50, 4.8, 0.8), -90), ("Ramen", (3.50, 5.4, 0.8), 90), ("Condiments", (6.50, 5.1, 0.8), -90)):
        env.anchor("INT", name, position, turn, target=targets[name])


if __name__ == "__main__":
    record = load_metadata(ID)
    env.create(record)
    env.shine((0.62, 0.12, -0.78))
    anchors({**shell(), **tables(), **serving(), **machines()})
    build.save_source(record)
    print("BUILT", record["source"])
