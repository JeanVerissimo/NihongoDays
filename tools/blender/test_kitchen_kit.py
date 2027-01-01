# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit tests for the kitchen. Needs the painted textures and the built library files.

blender --background --python-exit-code 1 --python tools/blender/test_kitchen_kit.py
"""
import datetime
import math
import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

import build_home_architecture as home  # noqa: E402
import build_home_kitchen as room  # noqa: E402
import build_kitchen_furniture as furniture  # noqa: E402
import build_kitchen_props as props  # noqa: E402
import home_parts  # noqa: E402
import home_print  # noqa: E402
import nd_env as env  # noqa: E402
from nd_paths import load_metadata, skip_without_art  # noqa: E402

BUILDERS = {**furniture.BUILDERS, **props.BUILDERS, **home.BUILDERS}


setUpModule = skip_without_art


def build(short_id):
    asset_id = next(i for i in BUILDERS if i.endswith(f".{short_id}"))
    home_parts.create(BUILDERS, asset_id, load_metadata(asset_id))


def points(name, turn=0, axis="Z"):
    """Corners of a part, turned around its pivot by some degrees."""
    obj = bpy.data.objects[name]
    matrix = Matrix.Translation(obj.location) @ Matrix.Rotation(math.radians(turn), 4, axis)
    return [matrix @ v.co for v in obj.data.vertices]


def limits(found, axis):
    values = [p[axis] for p in found]
    return min(values), max(values)


def footprint(placed):
    """Limits of a placed asset in the room."""
    bpy.context.view_layer.update()
    found = [placed.matrix_world @ o.matrix_local @ v.co for o in placed.instance_collection.objects for v in o.data.vertices]
    return [limits(found, axis) for axis in range(3)]


class KitchenTests(unittest.TestCase):
    def test_everything_stands_on_its_surface(self):
        hanging = {"hood_range", "lamp_pendant", "calendar_wall", "shopping_list"}
        for asset_id in {**furniture.BUILDERS, **props.BUILDERS}:
            short_id = asset_id.rsplit(".", 1)[1]
            if short_id not in hanging:
                with self.subTest(short_id):
                    build(short_id)
                    shown = [p for o in bpy.data.objects if o.name.startswith("SM_") for p in points(o.name)]
                    self.assertAlmostEqual(limits(shown, 2)[0], 0, 3)

    def test_units_share_one_worktop(self):
        for short_id, name in (("counter_sink", "CounterSink"), ("counter_stove", "CounterStove")):
            build(short_id)
            slab = [p for p in points(f"SM_{name}_LOD0") if p.y < -furniture.DEPTH + 0.007 and p.z > furniture.HIGH]
            self.assertAlmostEqual(limits(slab, 2)[1], furniture.TOP, 4)
            self.assertAlmostEqual(limits(slab, 1)[0], -furniture.DEPTH, 4)

    def test_units_fit_below_the_window(self):
        build("window_sliding")
        frame = points("SM_WindowSliding_LOD0")
        build("counter_sink")
        unit = points("SM_CounterSink_LOD0")
        sill = limits(frame, 2)[0]
        self.assertLess(max(p.z for p in unit if p.y > -0.012), sill)
        tap = [p for p in unit if p.z > sill]  # Everything above the tiles is the tap.
        self.assertLess(limits(tap, 1)[1], limits(frame, 1)[0], "the tap stays in front of the sill")

    def test_doors_open_freely(self):
        cases = {("counter_sink", "CounterSink"): {"DoorLeft": -1, "DoorRight": 1, "DoorSide": 1},
                 ("counter_stove", "CounterStove"): {"DoorLeft": -1, "DoorRight": 1},
                 ("fridge", "Fridge"): {"DoorTop": 1, "DoorBottom": 1}, ("microwave", "Microwave"): {"Door": -1},
                 ("cupboard_dish", "CupboardDish"): {"DoorLeft": -1, "DoorRight": 1, "GlassLeft": -1, "GlassRight": 1}}
        for (short_id, name), doors in cases.items():
            build(short_id)
            for part, turn in doors.items():
                pivot = bpy.data.objects[f"SM_{name}_{part}_LOD0"].location.y
                for angle in range(0, 91, 10):
                    behind = limits(points(f"SM_{name}_{part}_LOD0", turn * angle), 1)[1]
                    self.assertLessEqual(behind, pivot + 0.001, f"{short_id} {part} {angle}")

    def test_drawers_do_not_touch(self):
        build("counter_sink")
        drawers = [points(f"SM_CounterSink_Drawer{n}_LOD0") for n in (1, 2, 3)]
        for upper, lower in zip(drawers, drawers[1:]):
            self.assertGreater(limits(upper, 2)[0], limits(lower, 2)[1])

    def test_lids_open_freely(self):
        for short_id, name in (("rice_cooker", "RiceCooker"), ("bin_waste", "BinWaste")):
            build(short_id)
            body = limits(points(f"SM_{name}_LOD0"), 2)[1]
            for angle in range(0, 81, 10):  # The front of the lid goes up.
                front = [p for p in points(f"SM_{name}_Lid_LOD0", -angle, "X") if p.y < 0]
                self.assertGreater(limits(front, 2)[0] if front else 1, body - 0.008, f"{short_id} {angle}")

    def test_pots_stand_on_the_burners(self):
        build("counter_stove")
        stove = [p for p in points("SM_CounterStove_LOD0") if -0.5 < p.y < -0.2]
        self.assertAlmostEqual(limits(stove, 2)[1], furniture.TRIVET, 4)
        self.assertGreater(1.60 - furniture.TRIVET, 0.6, "room below the hood")

    def test_appliances_fit_into_the_cupboard(self):
        build("cupboard_dish")
        shelf = 1.24 - 0.022
        for short_id in ("microwave", "rice_cooker"):
            high = load_metadata(f"nd.prop.home.{short_id}")["dimensions_m"][2]
            self.assertLess(room.CUPBOARD_TOP + high, shelf)

    def test_dishes_do_not_overlap(self):
        env.create(load_metadata(room.ID))
        room.breakfast()
        placed = list(bpy.data.collections["Placed"].objects)
        table = next(o for o in placed if o.name.startswith("TableDining"))
        dishes = {o.name: footprint(o) for o in placed if o.parent == table}
        self.assertEqual(len(dishes), 13)
        top = footprint(table)
        for name, box in dishes.items():
            self.assertAlmostEqual(box[2][0], top[2][1], 2, name)
            for axis in (0, 1):
                self.assertGreater(box[axis][0], top[axis][0], name)
                self.assertLess(box[axis][1], top[axis][1], name)
        for (first, a), (second, b) in combinations(dishes.items(), 2):
            apart = any(a[axis][1] <= b[axis][0] or b[axis][1] <= a[axis][0] for axis in (0, 1))
            round_ = math.dist(*[[sum(box[axis]) / 2 for axis in (0, 1)] for box in (a, b)]) >= \
                sum((box[0][1] - box[0][0]) / 2 for box in (a, b))
            self.assertTrue(apart or round_, f"{first} and {second}")

    def test_calendar_matches_the_blackboard(self):
        """The Classroom says Wednesday, April 7."""
        self.assertEqual((home_print.CALENDAR_START + home_print.TODAY - 1) % 7, 3)
        year = next(y for y in range(2020, 2040) if datetime.date(y, 4, home_print.TODAY).weekday() == 2)
        self.assertEqual(datetime.date(year, 4, 1).isoweekday() % 7, home_print.CALENDAR_START)


if __name__ == "__main__":
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
