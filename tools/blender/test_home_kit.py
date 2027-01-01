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
import build_small_props as props  # noqa: E402
import home_parts  # noqa: E402
import home_print  # noqa: E402
import nd_export  # noqa: E402
from nd_paths import load_metadata, skip_without_art  # noqa: E402


setUpModule = skip_without_art


def points(name):
    obj = bpy.data.objects[name]
    return [obj.matrix_world @ v.co for v in obj.data.vertices]


def build(short_id):
    builders = {**home.BUILDERS, **furniture.BUILDERS, **props.BUILDERS}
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

    def test_everything_stands_on_its_surface(self):
        hanging = {"nd.prop.home.clock_wall", "nd.prop.home.curtain_window"}
        for asset_id in {**furniture.BUILDERS, **props.BUILDERS}.keys() - hanging:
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

    def test_clock_hands_turn_freely(self):
        build("clock_wall")
        hour, minute = (points(f"SM_ClockWall_Hand{part}_LOD0") for part in ("Hour", "Minute"))
        face = points("SM_ClockWall_LOD0")
        for hand in (hour, minute):
            self.assertLess(max(math.hypot(p.x, p.z) for p in hand), 0.085, "numbers stay visible")
        # Nearer to the viewer means a smaller y.
        self.assertLess(max(p.y for p in minute), min(p.y for p in hour))
        self.assertLess(max(p.y for p in hour), min(p.y for p in face if math.hypot(p.x, p.z) < 0.1355))

    def test_curtains_clear_the_window(self):
        build("window_sliding")
        sill = min(p.y for p in points("SM_WindowSliding_LOD0"))
        build("curtain_window")
        cloth = [p for p in points("SM_CurtainWindow_LOD0") if p.z < 2.1]
        self.assertLess(max(p.y for p in cloth), sill)
        self.assertFalse([p for p in cloth if 0.56 < p.x < 1.24], "the glass stays free")

    def test_textbook_cover_opens(self):
        build("book_japanese")
        cover, pages = points("SM_BookJapanese_Cover_LOD0"), points("SM_BookJapanese_LOD0")
        self.assertGreaterEqual(min(p.z for p in cover), max(p.z for p in pages) - 1e-5)
        pivot = bpy.data.objects["SM_BookJapanese_Cover_LOD0"].location
        self.assertAlmostEqual(pivot.x, min(p.x for p in pages), 4)

    def test_print_areas_do_not_overlap(self):
        areas = list(home_print.REGIONS.values())
        for k, (x, y, w, h) in enumerate(areas):
            self.assertTrue(x + w <= home_print.SIZE and y + h <= home_print.SIZE)
            for a, b, c, d in areas[k + 1:]:
                self.assertTrue(x + w <= a or a + c <= x or y + h <= b or b + d <= y)

    def test_only_glass_is_see_through(self):
        build("window_sliding")
        described = {m: nd_export.describe_material(bpy.data.materials[m]) for m in ("M_Glass_Clear", "M_Trim_White")}
        self.assertLess(described["M_Glass_Clear"]["opacity"], 1)
        self.assertNotIn("opacity", described["M_Trim_White"])


if __name__ == "__main__":
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
