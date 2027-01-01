# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit tests for the school kit. Needs the painted textures.

blender --background --python-exit-code 1 --python tools/blender/test_school_kit.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402

import build_school_architecture as school  # noqa: E402
import build_school_furniture as furniture  # noqa: E402
import build_school_props as props  # noqa: E402
import build_school_view as scenery  # noqa: E402
import home_parts  # noqa: E402
from nd_paths import load_metadata, skip_without_art  # noqa: E402

WALLS = {"wall_panel_180": "WallPanel180", "wall_panel_door_180": "WallPanelDoor180", "wall_panel_window_180": "WallPanelWindow180"}


setUpModule = skip_without_art


def build(short_id):
    builders = {**school.BUILDERS, **furniture.BUILDERS, **props.BUILDERS, **scenery.BUILDERS}
    asset_id = next(i for i in builders if i.endswith(f".{short_id}"))
    home_parts.create(builders, asset_id, load_metadata(asset_id))


def points(name):
    obj = bpy.data.objects[name]
    return [obj.matrix_world @ v.co for v in obj.data.vertices]


def limits(name, axis):
    values = [p[axis] for p in points(name)]
    return min(values), max(values)


class FitTests(unittest.TestCase):
    def test_wall_ends_match(self):
        """Any wall can stand next to any other, apart from the trim that stops at a door."""
        outlines = {}
        for short_id, name in WALLS.items():
            build(short_id)
            found = points(f"SM_{name}_LOD0")
            self.assertAlmostEqual(max(p.x for p in found), school.WIDTH, 5)
            self.assertAlmostEqual(min(p.x for p in found), 0, 5)
            for end in (0, school.WIDTH):
                outlines[short_id, end] = {(round(p.y, 4), round(p.z, 4)) for p in found if abs(p.x - end) < 1e-4}
        solid = outlines["wall_panel_180", 0]
        for (short_id, end), outline in outlines.items():
            expected = {p for p in solid if p[1] in (0, school.PANEL, school.HEIGHT) and p[0] >= 0}
            self.assertLessEqual(expected, outline, (short_id, end))

    def test_paneling_and_plaster_share_one_plane(self):
        """Unity bakes light only on faces in the plane of the pivot."""
        for short_id, name in WALLS.items():
            build(short_id)
            mesh = bpy.data.objects[f"SM_{name}_LOD0"].data
            seen = set()
            for face in mesh.polygons:
                material = mesh.materials[face.material_index].name
                if material != "M_Trim_BlueGray" and face.normal.y < -0.9:
                    self.assertAlmostEqual(face.center.y, 0, 5)
                    self.assertEqual(material == "M_Panel_School", face.center.z < school.PANEL)
                    seen.add(material)
            self.assertEqual(seen, {"M_Panel_School", "M_Wall_School"})

    def test_slabs_meet_the_walls(self):
        build("floor_board_180")
        self.assertAlmostEqual(limits("SM_FloorBoard180_LOD0", 2)[1], 0, 5)
        build("ceiling_tile_180")
        self.assertAlmostEqual(limits("SM_CeilingTile180_LOD0", 2)[0], 0, 5)

    def test_sliding_parts_pass_each_other_and_close_the_opening(self):
        for short_id, name, opening, parts in (
                ("window_classroom", "WindowClassroom", school.WINDOW, ("SashRight", "SashLeft")),
                ("window_corridor", "WindowCorridor", school.WINDOW, ("SashRight", "SashLeft")),
                ("door_classroom", "DoorClassroom", school.DOOR, ("LeafRight", "LeafLeft"))):
            with self.subTest(short_id):
                build(short_id)
                right, left = (f"SM_{name}_{part}_LOD0" for part in parts)
                self.assertLess(limits(right, 1)[1], limits(left, 1)[0], "they slide in separate tracks")
                self.assertGreater(limits(left, 0)[1], limits(right, 0)[0], "no gap in the middle")
                self.assertAlmostEqual(limits(left, 0)[0], opening[0] + 0.03, 2)
                self.assertAlmostEqual(limits(right, 0)[1], opening[1] - 0.03, 2)

    def test_open_door_leaves_room_to_walk(self):
        build("door_classroom")
        left, right = (limits(f"SM_DoorClassroom_Leaf{side}_LOD0", 0) for side in ("Left", "Right"))
        self.assertGreaterEqual(right[0] - (school.DOOR[0] + 0.03), 0.8)
        self.assertGreaterEqual(school.DOOR[1] - 0.03 - left[1], 0.8)
        self.assertGreaterEqual(school.DOOR_HEAD, 1.95)

    def test_door_and_windows_stay_inside_their_module(self):
        for short_id, name in (("door_classroom", "DoorClassroom"), ("window_classroom", "WindowClassroom")):
            build(short_id)
            low, high = limits(f"SM_{name}_LOD0", 0)
            self.assertGreaterEqual(low, 0)
            self.assertLessEqual(high, school.WIDTH)

    def test_furniture_stands_on_the_floor(self):
        for short_id, name in (("desk_student", "DeskStudent"), ("chair_student", "ChairStudent"),
                               ("desk_teacher", "DeskTeacher"), ("lockers_open", "LockersOpen")):
            build(short_id)
            self.assertAlmostEqual(limits(f"SM_{name}_LOD0", 2)[0], 0, 4, name)

    def test_chair_goes_under_the_desk(self):
        build("chair_student")
        chair = points("SM_ChairStudent_LOD0")
        width = max(p.x for p in chair) - min(p.x for p in chair)
        seat = max(p.z for p in chair if p.y < 0.1)
        build("desk_student")
        desk = points("SM_DeskStudent_LOD0")
        legs = [abs(p.x) for p in desk if p.z < 0.5]
        tray = min(p.z for p in desk if abs(p.x) < 0.265 and p.z > 0.4)
        self.assertLess(width / 2, min(x for x in legs if x > 0.1) - 0.05)
        self.assertGreater(tray - seat, 0.12, "room for the legs")

    def test_repeated_furniture_uses_two_materials(self):
        """A classroom has 30 of each, and every material is one more draw call."""
        for short_id, name in (("desk_student", "DeskStudent"), ("chair_student", "ChairStudent")):
            build(short_id)
            self.assertEqual(len(bpy.data.objects[f"SM_{name}_LOD0"].data.materials), 2)

    def test_drawer_slides_between_the_sides(self):
        build("desk_teacher")
        name = "SM_DeskTeacher_Drawer_LOD0"
        low, high = limits(name, 0)
        self.assertLess(max(-low, high), 0.478)
        self.assertLess(limits(name, 2)[1], 0.90 - 0.026)
        self.assertGreater(limits(name, 2)[0], 0.730)

    def test_wall_pieces_clear_the_trim(self):
        build("lockers_open")
        self.assertLessEqual(limits("SM_LockersOpen_LOD0", 2)[1], school.PANEL + 1e-5)
        for short_id, name, height in (("blackboard", "Blackboard", 1.55), ("notice_board", "NoticeBoard", 1.65)):
            build(short_id)
            self.assertGreater(height + limits(f"SM_{name}_LOD0", 2)[0], school.PANEL + 0.01)
            self.assertLessEqual(limits(f"SM_{name}_LOD0", 1)[1], 1e-5)


    def test_curtains_hang_free_between_trim_and_ceiling(self):
        build("curtain_classroom")
        name = "SM_CurtainClassroom_LOD0"
        self.assertGreaterEqual(limits(name, 0)[0], -1e-5)
        self.assertLessEqual(limits(name, 0)[1], school.WIDTH + 1e-5)
        self.assertLess(limits(name, 2)[1], school.HEIGHT - 0.1)
        cloth = [p for p in points(name) if p.z < 2.7]
        self.assertLess(max(p.y for p in cloth), -0.045, "in front of the window sill")
        self.assertFalse([p for p in cloth if 0.3 < p.x < 1.5], "the middle of the window stays free")

    def test_ceiling_light_hangs_from_the_ceiling(self):
        build("ceiling_light")
        self.assertAlmostEqual(limits("SM_CeilingLight_LOD0", 2)[1], 0, 5)

    def test_notices_stay_on_the_felt(self):
        for short_id, name in (("notices_a", "NoticesA"), ("notices_b", "NoticesB")):
            build(short_id)
            name = f"SM_{name}_LOD0"
            self.assertLess(max(map(abs, limits(name, 0))), 0.86)
            self.assertLess(max(map(abs, limits(name, 2))), 0.41)
            self.assertLess(limits(name, 1)[1], -0.012, "in front of the felt")

    def test_writing_stays_on_the_blackboard(self):
        build("board_writing")
        name = "SM_BoardWriting_LOD0"
        self.assertLess(max(map(abs, limits(name, 0))), 1.75)
        self.assertLess(max(map(abs, limits(name, 2))), 0.55)
        self.assertLess(limits(name, 1)[1], -0.018, "in front of the board")
        self.assertTrue(all(f.normal.y < 0 for f in bpy.data.objects[name].data.polygons))

    def test_chalk_and_eraser_fit_in_the_tray(self):
        for short_id, name in (("chalk_set", "ChalkSet"), ("blackboard_eraser", "BlackboardEraser")):
            build(short_id)
            low, high = limits(f"SM_{name}_LOD0", 1)
            self.assertLess(high - low, 0.060)
            self.assertAlmostEqual(limits(f"SM_{name}_LOD0", 2)[0], 0, 5)


    def test_view_outside_never_blocks_the_sun(self):
        build("view_outside")
        found = points("SM_ViewOutside_LOD0")
        self.assertGreaterEqual(min(p.y for p in found), -1e-4, "it stays outside the room")
        slope = 0.62 / 0.75  # How fast the sunlight rises away from the window wall
        in_front = [p for p in found if abs(p.x) < 4.5 + p.y and p.y > 0.1]
        self.assertTrue(all(p.z < school.WINDOW[2] + slope * p.y for p in in_front))


    def test_short_wall_continues_the_long_one(self):
        outlines = []
        for short_id, name, width in (("wall_panel_180", "WallPanel180", 1.8), ("wall_panel_045", "WallPanel045", 0.45)):
            build(short_id)
            self.assertAlmostEqual(limits(f"SM_{name}_LOD0", 0)[1], width, 5)
            outlines.append({(round(p.y, 4), round(p.z, 4)) for p in points(f"SM_{name}_LOD0") if abs(p.x - width) < 1e-4})
        self.assertEqual(*outlines)

    def test_hall_door_leaves_fit_the_frame(self):
        build("door_hall")
        left, right = (limits(f"SM_DoorHall_Leaf{side}_LOD0", 0) for side in ("Left", "Right"))
        self.assertGreater(left[0], school.DOOR[0] + 0.03)
        self.assertLess(right[1], school.DOOR[1] - 0.03)
        self.assertGreater(left[1], right[0], "no light between the leaves")

    def test_sink_fits_below_a_window(self):
        build("sink_hall")
        name = "SM_SinkHall_LOD0"
        self.assertAlmostEqual(limits(name, 2)[0], 0, 4)
        self.assertLess(limits(name, 2)[1], school.PANEL - 0.022, "below the sill")
        self.assertLessEqual(limits(name, 0)[1], school.WIDTH / 2)

    def test_class_signs_hang_above_people(self):
        for letter in "AB":
            build(f"class_sign_{letter.lower()}")
            self.assertGreater(2.36 + limits(f"SM_ClassSign{letter}_LOD0", 2)[0], 2.1)


if __name__ == "__main__":
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
