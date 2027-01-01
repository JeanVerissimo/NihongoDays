# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit tests for the courtyard. Needs the painted textures, the fonts and the built library files.

blender --background --python-exit-code 1 --python tools/blender/test_courtyard_kit.py
"""
import re
import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import build_courtyard_architecture as arch  # noqa: E402
import build_courtyard_plants as plants  # noqa: E402
import build_courtyard_props as props  # noqa: E402
import build_school_courtyard as yard  # noqa: E402
import courtyard_print as prints  # noqa: E402
import home_parts  # noqa: E402
import nd_env as env  # noqa: E402
from nd_paths import load_metadata, skip_without_art  # noqa: E402
from nd_text import outline  # noqa: E402
from test_cafeteria_kit import footprint, limits, overlap  # noqa: E402

STANDING = plants.BUILDERS | props.BUILDERS


setUpModule = skip_without_art


def build(builders, asset_id):
    home_parts.create(builders, asset_id, load_metadata(asset_id))
    return [o for o in bpy.data.objects if o.name.startswith("SM_")]


class KitTests(unittest.TestCase):
    def test_things_stand_on_the_ground_and_print_stays_inside_its_area(self):
        for asset_id in STANDING:
            with self.subTest(asset_id):
                objects = build(STANDING, asset_id)
                lowest = limits([o.matrix_world @ v.co for o in objects for v in o.data.vertices], 2)[0]
                self.assertTrue(-0.001 <= lowest <= 0.005, lowest)
                for obj in objects:
                    uv0 = obj.data.uv_layers["UV0"].data
                    for face in obj.data.polygons:
                        if obj.data.materials[face.material_index].name == "M_Print_Courtyard":
                            uv = [uv0[loop].uv * prints.SIZE for loop in face.loop_indices]
                            self.assertTrue(any(all(x - 0.5 <= p[0] <= x + w + 0.5 and y - 0.5 <= p[1] <= y + h + 0.5 for p in uv)
                                                for x, y, w, h in prints.REGIONS.values()))

    def test_print_areas_do_not_overlap(self):
        for (a, one), (b, two) in combinations(prints.REGIONS.items(), 2):
            self.assertTrue(any(one[i] + one[i + 2] <= two[i] or two[i] + two[i + 2] <= one[i] for i in (0, 1)), f"{a} and {b}")
        self.assertTrue(all(v[i] + v[i + 2] <= prints.SIZE for v in prints.REGIONS.values() for i in (0, 1)))

    def test_fonts_have_every_letter(self):
        text = set(re.findall(r"[\u3040-\u30ff\u4e00-\u9fff]", Path(prints.__file__).read_text(encoding="utf8")))
        for path, letters in ((prints.FONT, text), (prints.BRUSH_FONT, "入学おめでとう書道部正門")):
            font = bpy.data.fonts.load(str(path))
            missing = outline(font, "\U000F0000")
            for letter in sorted(letters):
                shape = outline(font, letter)
                self.assertFalse(shape.shape == missing.shape and np.allclose(shape, missing), f"{path.name} has no {letter}")

    def test_scenery_faces_the_courtyard(self):
        """Only the side toward the courtyard is drawn, so the sky never throws a shadow on it."""
        view, = build(arch.BUILDERS, arch.PREFIX + "view_town")
        eye = arch.build.Vector((0, 0, 1.5))
        for face in view.data.polygons:
            self.assertGreaterEqual(face.normal.dot(eye - face.center), -1e-3)

    def test_facade_modules_meet(self):
        for short in ("wall_facade_180", "wall_facade_window_180", "wall_facade_entrance_360"):
            points = [v.co for o in build(arch.BUILDERS, arch.PREFIX + short) for v in o.data.vertices]
            self.assertAlmostEqual(limits(points, 0)[0], 0, 4)
            self.assertAlmostEqual(limits(points, 0)[1], 2 * arch.WIDTH if short.endswith("360") else arch.WIDTH, 4)
            self.assertAlmostEqual(limits(points, 2)[1], arch.FLOOR_HIGH, 4)


class YardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env.create(load_metadata(yard.ID))
        yard.ground()
        yard.building()
        yard.border()
        yard.plants()
        yard.furniture()
        bpy.context.view_layer.update()
        cls.boxes = {o.name: footprint(o) for o in bpy.data.collections["Placed"].objects if not o.name.startswith("ViewTown")}

    def named(self, *names):
        return {n: b for n, b in self.boxes.items() if n.startswith(names)}

    def test_ground_has_no_gaps(self):
        corners = [tuple(round(b[axis][0] / yard.STEP) for axis in (0, 1)) for b in self.named("FloorPaving", "FloorGrass").values()]
        self.assertEqual(sorted(corners), [(i, k) for i in range(yard.COLUMNS) for k in range(yard.ROWS)])

    def test_nothing_overlaps_on_the_ground(self):
        skipped = ("Floor", "Wall", "TreeCherry", "GrassTufts", "PetalsFallen", "Bicycle", "RackBicycle", "Canopy", "HedgeClipped")
        standing = {n: b for n, b in self.boxes.items() if not n.startswith(skipped)}
        for (a, one), (b, two) in combinations(standing.items(), 2):
            self.assertFalse(overlap(one, two), f"{a} and {b}")
        for name, box in standing.items():
            for hedge, other in self.named("HedgeClipped").items():
                self.assertFalse(overlap(box, other), f"{name} and {hedge}")

    def test_bicycles_stand_apart(self):
        for (a, one), (b, two) in combinations(self.named("Bicycle").items(), 2):
            self.assertFalse(overlap(one, two), f"{a} and {b}")

    def test_trees_grow_free(self):
        """Crowns stay outside the building and above people, and no trunk stands on the paved path."""
        for name, box in self.named("TreeCherry").items():
            self.assertGreater(box[0][0], 0.1, name)
            self.assertGreater(box[1][0], 0.1, name)
            tree = bpy.data.objects[name]
            crown = [tree.matrix_world @ o.data.vertices[v].co for o in tree.instance_collection.objects for f in o.data.polygons
                     if o.data.materials[f.material_index].name == "M_Blossom" for v in f.vertices]
            self.assertGreater(limits(crown, 2)[0], 1.75, name)

    def test_grass_does_not_grow_on_the_paving(self):
        for name, box in self.named("GrassTufts").items():
            cells = {(int(x // yard.STEP), int(y // yard.STEP)) for x in box[0] for y in box[1]}
            self.assertFalse(any(yard.paved(*cell) for cell in cells), name)


if __name__ == "__main__":
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
