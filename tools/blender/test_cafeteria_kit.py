# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit tests for the cafeteria. Needs the painted textures and the built library files.

blender --background --python-exit-code 1 --python tools/blender/test_cafeteria_kit.py
"""
import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402

import build_cafeteria_kit as kit  # noqa: E402
import build_school_cafeteria as room  # noqa: E402
import cafeteria_print as prints  # noqa: E402
import home_parts  # noqa: E402
import nd_env as env  # noqa: E402
from nd_paths import load_metadata, skip_without_art  # noqa: E402

HANGING = ("sign_", "menu_", "poster_")


setUpModule = skip_without_art


def build(asset_id):
    home_parts.create(kit.BUILDERS, asset_id, load_metadata(asset_id))
    return [o for o in bpy.data.objects if o.name.startswith("SM_")]


def limits(found, axis):
    values = [p[axis] for p in found]
    return min(values), max(values)


def points(placed):
    return [placed.matrix_world @ o.matrix_local @ v.co for o in placed.instance_collection.objects for v in o.data.vertices]


def footprint(placed):
    found = points(placed)
    return [limits(found, axis) for axis in range(3)]


def overlap(a, b, gap=0.001):
    return all(a[axis][0] + gap < b[axis][1] and b[axis][0] + gap < a[axis][1] for axis in range(3))


class KitTests(unittest.TestCase):
    def test_everything_stands_on_its_surface(self):
        for asset_id in kit.BUILDERS:
            if not asset_id.removeprefix(kit.PREFIX).startswith(HANGING):
                with self.subTest(asset_id):
                    found = [o.matrix_world @ v.co for o in build(asset_id) for v in o.data.vertices]
                    self.assertAlmostEqual(limits(found, 2)[0], 0, 3)

    def test_print_stays_inside_its_area(self):
        sheets = {"M_Print_Food": prints.FOOD_REGIONS, "M_Print_Cafeteria": prints.SIGN_REGIONS}
        for asset_id in kit.BUILDERS:
            for obj in build(asset_id):
                uv0 = obj.data.uv_layers["UV0"].data
                for face in obj.data.polygons:
                    regions = sheets.get(obj.data.materials[face.material_index].name)
                    if regions:
                        uv = [uv0[loop].uv * prints.SIZE for loop in face.loop_indices]
                        self.assertTrue(any(all(x - 0.5 <= p[0] <= x + w + 0.5 and y - 0.5 <= p[1] <= y + h + 0.5 for p in uv)
                                            for x, y, w, h in regions.values()), asset_id)

    def test_print_areas_do_not_overlap(self):
        for regions in (prints.FOOD_REGIONS, prints.SIGN_REGIONS):
            for (a, one), (b, two) in combinations(regions.items(), 2):
                apart = any(one[i] + one[i + 2] <= two[i] or two[i] + two[i + 2] <= one[i] for i in (0, 1))
                self.assertTrue(apart, f"{a} and {b}")
                self.assertTrue(all(v[i] + v[i + 2] <= prints.SIZE for v in (one, two) for i in (0, 1)))

    def test_menu_dishes_can_be_bought(self):
        self.assertTrue(set(prints.ON_MENU) <= set(prints.PRICES))
        self.assertEqual(len(prints.PRICES), 12, "the panel of the ticket machine has 12 buttons")

    def test_rice_is_left_and_soup_is_right(self):
        """As on every Japanese table. The person who eats is toward -Y."""
        obj = build(f"{kit.PREFIX}meal_set")[0]
        x, y, width, height = prints.FOOD_REGIONS["wine"]
        uv0, soup = obj.data.uv_layers["UV0"].data, []
        for face in obj.data.polygons:
            u, v = uv0[face.loop_indices[0]].uv * prints.SIZE
            if x <= u <= x + width and y <= v <= y + height:
                soup += [obj.data.vertices[k].co.x for k in face.vertices]
        self.assertGreater(min(soup), 0)


class RoomTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env.create(load_metadata(room.ID))
        room.tables()
        room.serving()
        room.machines()
        bpy.context.view_layer.update()
        cls.placed = list(bpy.data.collections["Placed"].objects)

    def test_furniture_does_not_overlap(self):
        # Chairs belong partly under their table, so another test checks them.
        standing = {o.name: footprint(o) for o in self.placed if o.parent is None and not o.name.startswith("ChairCafeteria")}
        for (a, one), (b, two) in combinations(standing.items(), 2):
            self.assertFalse(overlap(one, two), f"{a} and {b}")
        for name, box in standing.items():
            for axis, size in enumerate((room.WIDTH, room.DEPTH)):
                self.assertGreaterEqual(box[axis][0], -0.001, name)
                self.assertLessEqual(box[axis][1], size + 0.001, name)

    def test_chairs_face_their_table_and_stand_apart(self):
        tables = [footprint(o) for o in self.placed if o.name.startswith("TableCafeteria")]
        chairs = {o.name: points(o) for o in self.placed if o.name.startswith("ChairCafeteria")}
        self.assertEqual(len(chairs), len(tables) * 6)
        boxes = {name: [limits(found, axis) for axis in range(3)] for name, found in chairs.items()}
        for name, found in chairs.items():
            back = max(found, key=lambda p: p.z)
            for table in tables:
                inside = all(table[axis][0] < back[axis] < table[axis][1] for axis in (0, 1))
                self.assertFalse(inside, f"the backrest of {name} is over a table")
        for (a, one), (b, two) in combinations(boxes.items(), 2):
            self.assertFalse(overlap(one, two), f"{a} and {b}")

    def test_small_things_stay_on_their_furniture(self):
        groups = {}
        for o in self.placed:
            if o.parent and not o.name.startswith("Notices"):
                box, top = footprint(o), footprint(o.parent)
                for axis in (0, 1):
                    self.assertGreater(box[axis][0], top[axis][0], o.name)
                    self.assertLess(box[axis][1], top[axis][1], o.name)
                groups.setdefault(o.parent.name, []).append((o.name, box))
        self.assertGreaterEqual(sum(map(len, groups.values())), 20)
        for things in groups.values():
            for (a, one), (b, two) in combinations(things, 2):
                self.assertFalse(overlap(one, two), f"{a} and {b}")


if __name__ == "__main__":
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
