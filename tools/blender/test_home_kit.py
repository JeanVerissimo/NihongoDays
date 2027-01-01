# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit tests for the home kit. Needs the painted textures.

blender --background --python-exit-code 1 --python tools/blender/test_home_kit.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

import build_home_architecture as home  # noqa: E402
import nd_export  # noqa: E402
from nd_paths import load_metadata  # noqa: E402


def points(name):
    obj = bpy.data.objects[name]
    return [obj.matrix_world @ v.co for v in obj.data.vertices]


def build(short_id):
    asset_id = f"nd.arch.home.{short_id}"
    home.create(asset_id, load_metadata(asset_id))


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
        leaf = bpy.data.objects["SM_DoorInterior_Leaf_LOD0"]
        edge = home.DOOR[0] + 0.035
        for angle in range(0, 91, 10):
            turned = leaf.matrix_world @ Matrix.Rotation(-angle * 3.14159 / 180, 4, "Z")
            inside = [p for p in (turned @ v.co for v in leaf.data.vertices) if 0.001 < p.y < home.THICKNESS]
            self.assertGreaterEqual(min((p.x for p in inside), default=edge), edge, f"{angle} degrees")
        self.assertGreaterEqual(home.DOOR[1] - home.DOOR[0] - 2 * 0.035, 0.8)

    def test_sashes_slide_past_each_other(self):
        build("window_sliding")
        right, left = (points(f"SM_WindowSliding_{side}_LOD0") for side in ("SashRight", "SashLeft"))
        self.assertLess(max(p.y for p in right), min(p.y for p in left))
        self.assertGreater(max(p.x for p in left), min(p.x for p in right))

    def test_only_glass_is_see_through(self):
        build("window_sliding")
        described = {m: nd_export.describe_material(bpy.data.materials[m]) for m in ("M_Glass_Clear", "M_Trim_White")}
        self.assertLess(described["M_Glass_Clear"]["opacity"], 1)
        self.assertNotIn("opacity", described["M_Trim_White"])


if __name__ == "__main__":
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
