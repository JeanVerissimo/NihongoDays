"""Run with: python -m unittest discover -s tools/validate"""
import unittest

import environment


def box(name, shift=0.0, order=1):
    corners = [(x + shift, y, z) for x in (0, 1) for y in (0, 2) for z in (0, 3)][::order]
    return {"name": name, "corners": [v for corner in corners for v in corner]}


class CompareTests(unittest.TestCase):
    def test_same_place_in_another_corner_order_matches(self):
        self.assertEqual(environment.compare([box("Desk_01/A")], [box("Desk_01/A", order=-1)]), [])

    def test_moved_meshes_are_reported(self):
        errors = environment.compare([box("Desk_01/A")], [box("Desk_01/A", 0.001)])
        self.assertEqual(errors, ["Desk_01/A is 1.0 mm away from its place in Blender"])

    def test_meshes_in_only_one_program_are_reported(self):
        errors = environment.compare([box("A"), box("B")], [box("B"), box("C")])
        self.assertEqual(errors, ["A exists only in Blender", "C exists only in Unity"])


if __name__ == "__main__":
    unittest.main()
