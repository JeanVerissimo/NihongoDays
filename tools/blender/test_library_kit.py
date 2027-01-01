# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit tests for the library. Needs the painted textures and the built library files.

blender --background --python-exit-code 1 --python tools/blender/test_library_kit.py
"""
import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402

import build_library_kit as kit  # noqa: E402
import build_school_library as room  # noqa: E402
import home_parts  # noqa: E402
import library_print as prints  # noqa: E402
import nd_env as env  # noqa: E402
from nd_paths import load_metadata, skip_without_art  # noqa: E402


setUpModule = skip_without_art


def build(short_id):
    home_parts.create(kit.BUILDERS, kit.PREFIX + short_id, load_metadata(kit.PREFIX + short_id))
    return [o for o in bpy.data.objects if o.name.startswith("SM_")]


def points(objects):
    return [o.matrix_world @ v.co for o in objects for v in o.data.vertices]


def limits(found, axis):
    values = [p[axis] for p in found]
    return min(values), max(values)


def footprint(placed):
    found = [placed.matrix_world @ o.matrix_local @ v.co for o in placed.instance_collection.objects for v in o.data.vertices]
    return [limits(found, axis) for axis in range(3)]


def overlap(a, b, gap=0.001):
    return all(a[axis][0] + gap < b[axis][1] and b[axis][0] + gap < a[axis][1] for axis in range(3))


class KitTests(unittest.TestCase):
    def test_everything_stands_on_its_surface(self):
        for asset_id in kit.BUILDERS:
            short_id = asset_id.removeprefix(kit.PREFIX)
            if not short_id.startswith(("books_", "notices_")):
                with self.subTest(short_id):
                    self.assertAlmostEqual(limits(points(build(short_id)), 2)[0], 0, 3)

    def test_books_fit_their_shelf(self):
        for names, shape in ((("literature_a", "literature_b", "language"), kit.WALL), (("history", "science"), kit.LOW)):
            boards = kit.heights(**shape)
            room_above = boards[1] - boards[0] - kit.THICK
            for name in names:
                found = points(build(f"books_{name}"))
                for p in found:
                    self.assertTrue(any(low - 1e-5 <= p.x <= high + 1e-5 for low, high in kit.BAYS), name)
                    self.assertLess(abs(p.y), shape["depth"] - 0.01, name)
                    board = max(z for z in boards if z <= p.z + 1e-4)
                    self.assertLess(p.z - board, room_above, name)
                self.assertEqual({round(z, 4) for z in boards}, {round(p.z, 4) for p in found} & {round(z, 4) for z in boards})

    def test_both_sides_of_a_low_shelf_stay_apart(self):
        found = points(build("books_history"))
        self.assertGreater(min(abs(p.y) for p in found), 0.006)

    def test_print_stays_inside_its_area(self):
        for name in ("book_open", "laptop", "display_books", "notices_library", *(f"sign_{s}" for s in prints.SIGNS)):
            for obj in build(name):
                for face in obj.data.polygons:
                    if obj.data.materials[face.material_index].name != "M_Print_Library":
                        continue
                    uv = [obj.data.uv_layers["UV0"].data[loop].uv * prints.SIZE for loop in face.loop_indices]
                    inside = any(all(x - 0.5 <= p[0] <= x + w + 0.5 and y - 0.5 <= p[1] <= y + h + 0.5 for p in uv)
                                 for x, y, w, h in prints.REGIONS.values())
                    self.assertTrue(inside, name)

    def test_print_areas_do_not_overlap(self):
        for (a, one), (b, two) in combinations(prints.REGIONS.items(), 2):
            apart = any(one[i] + one[i + 2] <= two[i] or two[i] + two[i + 2] <= one[i] for i in (0, 1))
            self.assertTrue(apart, f"{a} and {b}")

    def test_words_agree(self):
        """Signs and spines use the same number, and the recommended books are on the shelf."""
        for subject, (number, _) in prints.SIGNS.items():
            self.assertEqual(prints.SUBJECTS[subject][0][0], number)
        titles = {subject: [book[4] for book in prints.shelf_of(subject)] for subject in prints.SUBJECTS}
        for subject, (_, names) in prints.SUBJECTS.items():
            self.assertEqual(titles[subject], names.split(), "every title has room on the texture")
            self.assertEqual(len(set(titles[subject])), len(titles[subject]))
        for title in ("坊っちゃん", "銀河鉄道の夜", "走れメロス"):
            self.assertIn(title, titles["literature"])


class RoomTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env.create(load_metadata(room.ID))
        room.shelves()
        room.furniture()
        bpy.context.view_layer.update()
        cls.placed = list(bpy.data.collections["Placed"].objects)

    def test_furniture_does_not_overlap(self):
        standing = {o.name: footprint(o) for o in self.placed if o.parent is None and not o.name.startswith("ChairStudent")}
        self.assertGreater(len(standing), 20)
        for (a, one), (b, two) in combinations(standing.items(), 2):
            self.assertFalse(overlap(one, two), f"{a} and {b}")
        for name, box in standing.items():
            for axis, size in enumerate((room.WIDTH, room.DEPTH)):
                self.assertGreaterEqual(box[axis][0], -0.001, name)
                self.assertLessEqual(box[axis][1], size + 0.001, name)

    def test_books_without_backs_stay_out_of_light_baking(self):
        sets = tuple("Books" + "".join(w.title() for w in i.split("books_")[1].split("_")) for i in kit.BUILDERS if ".books_" in i)
        unbaked = {o.name for o in self.placed if o.get("light") == "unbaked"}
        self.assertEqual(unbaked, {o.name for o in self.placed if o.name.startswith(sets)})
        self.assertEqual(len(unbaked), 14)

    def test_chairs_face_their_table(self):
        tables = [footprint(o) for o in self.placed if o.name.startswith("TableReading")]
        chairs = [o for o in self.placed if o.name.startswith("ChairStudent")]
        self.assertEqual(len(chairs), 12)
        for chair in chairs:
            box = footprint(chair)
            back = max((chair.matrix_world @ o.matrix_local @ v.co for o in chair.instance_collection.objects for v in o.data.vertices), key=lambda p: p.z)
            near = min(tables, key=lambda t: abs(sum(t[1]) - sum(box[1])))
            self.assertFalse(near[0][0] < back.x < near[0][1], "the backrest is outside the table")
            self.assertTrue(near[1][0] < box[1][0] and box[1][1] < near[1][1])

    def test_small_things_stay_on_their_furniture(self):
        groups = {}
        for o in self.placed:
            if o.parent and not o.name.startswith(("Books", "Sign", "Notices")) or o.parent and o.name.startswith("BooksStack"):
                box, top = footprint(o), footprint(o.parent)
                for axis in (0, 1):
                    self.assertGreater(box[axis][0], top[axis][0], o.name)
                    self.assertLess(box[axis][1], top[axis][1], o.name)
                groups.setdefault(o.parent.name, []).append((o.name, box))
        self.assertGreaterEqual(sum(map(len, groups.values())), 6)
        for things in groups.values():
            for (a, one), (b, two) in combinations(things, 2):
                self.assertFalse(overlap(one, two), f"{a} and {b}")


if __name__ == "__main__":
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
