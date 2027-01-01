# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit tests for the home kit. Needs the painted textures.

blender --background --python-exit-code 1 --python tools/blender/test_home_kit.py
"""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

import build_home_architecture as home  # noqa: E402
import build_home_furniture as furniture  # noqa: E402
import home_parts  # noqa: E402
import nd_export  # noqa: E402
from nd_paths import load_metadata  # noqa: E402


def points(name):
    obj = bpy.data.objects[name]
    return [obj.matrix_world @ v.co for v in obj.data.vertices]


def build(short_id):
    builders = {**home.BUILDERS, **furniture.BUILDERS}
    asset_id = next(i for i in builders if i.endswith(f".{short_id}"))
    home_parts.create(builders, asset_id, load_metadata(asset_id))


def swing(name, degrees):
    """Points of a door turned around its pivot."""
    obj = bpy.data.objects[name]
    matrix = obj.matrix_world @ Matrix.Rotation(math.radians(degrees), 4, "Z")
    return [matrix @ v.co for v in obj.data.vertices]


class FitTests(unittest.TestCase):
    def test_wall_ends_match(self):
        """Any wall can stand next to any other: both ends have the same shape."""
        shapes = set()
        for wall in ("solid_090", "solid_180", "door_180", "window_180"):
            build(f"wall_{wall}")
            found = points(f"SM_Wall{wall.replace('_', '').capitalize()}_LOD0")
            width = max(p.x for p in found)
            self.assertAlmostEqual(width / 0.9, round(width / 0.9), 4)
            for end in (0, width):
                shapes.add(frozenset((round(p.y, 4), round(p.z, 4)) for p in found if abs(p.x - end) < 1e-4))
        # Walls with an opening have extra points along the same outline, so compare the outline only.
        outlines = {(min(s), max(s), frozenset(p for p in s if p[0] < 0)) for s in shapes}
        self.assertEqual(len(outlines), 1)

    def test_slabs_meet_the_walls(self):
        build("floor_wood_180")
        self.assertAlmostEqual(max(p.z for p in points("SM_FloorWood180_LOD0")), 0, 5)
        build("ceiling_plain_180")
        self.assertAlmostEqual(min(p.z for p in points("SM_CeilingPlain180_LOD0")), 0, 5)

    def test_door_opens_freely(self):
        build("door_interior")
        edge = home.DOOR[0] + 0.035
        for angle in range(0, 91, 10):
            inside = [p for p in swing("SM_DoorInterior_Leaf_LOD0", -angle) if 0.001 < p.y < home.THICKNESS]
            self.assertGreaterEqual(min((p.x for p in inside), default=edge), edge, f"{angle} degrees")
        self.assertGreaterEqual(home.DOOR[1] - home.DOOR[0] - 2 * 0.035, 0.8)

    def test_sashes_slide_past_each_other(self):
        build("window_sliding")
        right, left = (points(f"SM_WindowSliding_{side}_LOD0") for side in ("SashRight", "SashLeft"))
        self.assertLess(max(p.y for p in right), min(p.y for p in left))
        self.assertGreater(max(p.x for p in left), min(p.x for p in right))

    def test_furniture_stands_on_the_floor(self):
        for asset_id in furniture.BUILDERS:
            with self.subTest(asset_id):
                build(asset_id.rsplit(".", 1)[1])
                shown = [o for o in bpy.data.objects if o.name.startswith("SM_")]
                self.assertAlmostEqual(min(p.z for o in shown for p in points(o.name)), 0, 4)

    def test_drawers_fit_and_do_not_touch_each_other(self):
        build("desk_study")
        drawers = [points(f"SM_DeskStudy_Drawer{n}_LOD0") for n in (1, 2, 3)]
        for upper, lower in zip(drawers, drawers[1:]):
            self.assertGreater(min(p.z for p in upper), max(p.z for p in lower))
        for drawer in drawers:  # The part behind the front slides between the two sides.
            box = [p.x for p in drawer if p.y > -0.25]
            self.assertGreater(min(box), 0.215)
            self.assertLess(max(box), 0.557)

    def test_wardrobe_doors_open_freely(self):
        build("wardrobe_double")
        for side, turn in (("Left", -1), ("Right", 1)):
            for angle in range(0, 96, 5):
                behind = max(p.y for p in swing(f"SM_WardrobeDouble_Door{side}_LOD0", turn * angle))
                self.assertLess(behind, -0.267, f"{side} {angle}")

    def test_chair_goes_under_the_desk(self):
        build("chair_study")
        chair = points("SM_ChairStudy_LOD0")
        width = max(p.x for p in chair) - min(p.x for p in chair)
        seat = max(p.z for p in chair if p.y < 0.1)
        build("desk_study")
        self.assertLess(width, 0.187 + 0.557)
        self.assertGreater(0.72 - 0.028 - seat, 0.2, "room for the legs")
        self.assertAlmostEqual(max(p.z for p in points("SM_DeskStudy_LOD0")), 0.72, 3)

    def test_only_glass_is_see_through(self):
        build("window_sliding")
        described = {m: nd_export.describe_material(bpy.data.materials[m]) for m in ("M_Glass_Clear", "M_Trim_White")}
        self.assertLess(described["M_Glass_Clear"]["opacity"], 1)
        self.assertNotIn("opacity", described["M_Trim_White"])


if __name__ == "__main__":
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
