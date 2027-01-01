# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit tests for the calligraphy club. Needs the painted textures, the fonts and the built library files.

blender --background --python-exit-code 1 --python tools/blender/test_calligraphy_kit.py
"""
import re
import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import build_calligraphy_kit as kit  # noqa: E402
import build_school_club as room  # noqa: E402
import calligraphy_print as prints  # noqa: E402
import home_parts  # noqa: E402
import nd_env as env  # noqa: E402
from nd_paths import load_metadata, skip_without_art  # noqa: E402
from nd_text import outline  # noqa: E402
from test_cafeteria_kit import footprint, limits, overlap  # noqa: E402

ON_WALL = ("scroll_", "banner_", "works_", "sign_", "notices_")


setUpModule = skip_without_art


def build(asset_id):
    home_parts.create(kit.BUILDERS, asset_id, load_metadata(asset_id))
    return [o for o in bpy.data.objects if o.name.startswith("SM_")]


class KitTests(unittest.TestCase):
    def test_pivots_are_on_the_surface(self):
        for asset_id in kit.BUILDERS:
            with self.subTest(asset_id):
                found = [o.matrix_world @ v.co for o in build(asset_id) for v in o.data.vertices]
                if asset_id.removeprefix(kit.PREFIX).startswith(ON_WALL):
                    self.assertLessEqual(limits(found, 1)[1], 0.0005)
                else:
                    self.assertAlmostEqual(limits(found, 2)[0], 0, 3)

    def test_print_stays_inside_its_area(self):
        sheets = {"M_Print_Works": prints.WORK_REGIONS, "M_Print_Calligraphy": prints.TOOL_REGIONS}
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
        for regions in (prints.WORK_REGIONS, prints.TOOL_REGIONS):
            for (a, one), (b, two) in combinations(regions.items(), 2):
                apart = any(one[i] + one[i + 2] <= two[i] or two[i] + two[i + 2] <= one[i] for i in (0, 1))
                self.assertTrue(apart, f"{a} and {b}")
            self.assertTrue(all(v[i] + v[i + 2] <= prints.SIZE for v in regions.values() for i in (0, 1)))

    def test_fonts_have_every_letter(self):
        """A missing letter would be painted as an empty box."""
        brush = prints.NATURE + prints.DREAMS + prints.ONCE + prints.PROGRESS + prints.SPIRIT + prints.LARGE + "書道部永花墨汁"
        source = Path(prints.__file__).read_text(encoding="utf8")
        plain = "".join(re.findall(r"[\u3040-\u30ff\u4e00-\u9fff]", source))
        for path, text in ((prints.BRUSH_FONT, brush), (prints.FONT, plain)):
            font = bpy.data.fonts.load(str(path))
            missing = outline(font, "\U000F0000")
            for letter in sorted(set(text)):
                shape = outline(font, letter)
                self.assertFalse(shape.shape == missing.shape and np.allclose(shape, missing), f"{path.name} has no {letter}")


class RoomTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env.create(load_metadata(room.ID))
        room.writing_places()
        room.furniture()
        room.walls()
        bpy.context.view_layer.update()
        cls.placed = list(bpy.data.collections["Placed"].objects)

    def boxes(self, *names):
        return {o.name: footprint(o) for o in self.placed if o.name.startswith(names)}

    def test_furniture_does_not_overlap(self):
        # Chairs belong partly under their table, and everything on the tatami stands on it.
        skipped = ("ChairStudent", "TatamiMat")
        standing = {o.name: footprint(o) for o in self.placed if o.parent is None and not o.name.startswith(skipped)}
        for (a, one), (b, two) in combinations(standing.items(), 2):
            self.assertFalse(overlap(one, two), f"{a} and {b}")
        for name, box in (standing | self.boxes(*skipped)).items():
            for axis, size in enumerate((room.WIDTH, room.DEPTH)):
                self.assertGreaterEqual(box[axis][0], -0.001, name)
                self.assertLessEqual(box[axis][1], size + 0.001, name)

    def test_tatami_lies_flat_and_carries_the_writing_places(self):
        mats = list(self.boxes("TatamiMat").values())
        for one, two in combinations(mats, 2):
            self.assertFalse(overlap(one, two))
        low, high = ([f(m[axis][side] for m in mats) for axis in (0, 1)] for side, f in ((0, min), (1, max)))
        for name, box in self.boxes("DeskLow", "CushionFloor").items():
            for axis in (0, 1):
                self.assertGreater(box[axis][0], low[axis], name)
                self.assertLess(box[axis][1], high[axis], name)
            self.assertAlmostEqual(box[2][0], kit.MAT_HIGH, 3)

    def test_every_writer_has_room(self):
        """A person who kneels needs about 0.6 m behind the desk. The next desk must not be closer."""
        desks = list(self.boxes("DeskLow").values())
        self.assertEqual(len(desks), len(self.boxes("CushionFloor")))
        for desk in desks:
            for other in desks:
                if other[0][0] < desk[0][1] and desk[0][0] < other[0][1] and other[1][1] < desk[1][0]:
                    self.assertGreater(desk[1][0] - other[1][1], 0.85)

    def test_small_things_stay_on_their_furniture(self):
        groups = {}
        for o in self.placed:
            if o.parent and not o.name.startswith("Notices"):
                box, top = footprint(o), footprint(o.parent)
                for axis in (0, 1):
                    self.assertGreater(box[axis][0], top[axis][0], o.name)
                    self.assertLess(box[axis][1], top[axis][1], o.name)
                groups.setdefault(o.parent.name, []).append((o.name, box))
        self.assertGreaterEqual(sum(map(len, groups.values())), 15)
        for things in groups.values():
            for (a, one), (b, two) in combinations(things, 2):
                self.assertFalse(overlap(one, two), f"{a} and {b}")


if __name__ == "__main__":
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
