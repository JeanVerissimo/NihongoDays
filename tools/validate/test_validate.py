"""Run with: python -m unittest discover -s tools/validate"""
import copy
import json
import tempfile
import unittest
from pathlib import Path

import validate

EXAMPLES = json.loads(Path(__file__).with_name("examples.json").read_text(encoding="utf-8"))
DESK, CLASSROOM, STUDENT = (EXAMPLES[key] for key in ("assets", "environments", "characters"))


class LicenseTests(unittest.TestCase):
    def test_mixed_licenses_are_rejected(self):
        header = "# SPDX-License-Identifier: GPL-3.0-or-later\n"
        cases = [
            ("blender/a.py", header + "import bpy\n", None),
            ("blender/a.py", "import bpy\n", "missing the GPL"),
            ("blender/a.py", header + "    from validate import git\n", "must not import"),
            ("validate/a.py", "import bpy\n", "belong in tools/blender"),
        ]
        for file, text, expected in cases:
            with self.subTest(file=file, text=text), tempfile.TemporaryDirectory() as folder:
                for name, content in (("validate/validate.py", ""), (file, text)):
                    path = Path(folder, "tools", name)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(content, encoding="utf-8")
                errors = "\n".join(validate.check_licenses(Path(folder)))
                self.assertIn(expected, errors) if expected else self.assertEqual(errors, "")


class MetadataTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "licenses").mkdir()
        (self.root / "licenses/third-party-register.md").write_text(
            "| Item | Version |\n|---|---|\n| VRoid Studio presets | 1 |\n", encoding="utf-8")
        for folder, data in EXAMPLES.items():
            self.write(folder, data)

    def write(self, folder, data, stem=None):
        path = self.root / "metadata" / folder / f"{stem or data['id']}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")

    def errors_after(self, folder, **changes):
        data = copy.deepcopy(EXAMPLES[folder])
        data.update(changes)
        self.write(folder, data, EXAMPLES[folder]["id"])
        return "\n".join(validate.check_metadata(self.root))

    def test_examples_are_valid(self):
        self.assertEqual(validate.check_metadata(self.root), [])

    def test_broken_metadata_is_rejected(self):
        cases = [
            ("assets", {"id": "nd.prop.school.DeskA"}, "bad id"),
            ("assets", {"id": "nd.char.student.desk"}, "bad id"),
            ("assets", {"id": "nd.prop.moon.desk_student_a"}, "unknown area"),
            ("assets", {"id": "nd.prop.school.other"}, "file name must be"),
            ("assets", {"version": True}, "wrong type"),
            ("assets", {"version": 0}, "version must be"),
            ("assets", {"colour": "red"}, "unknown field"),
            ("assets", {"category": "weapon"}, "unknown category"),
            ("assets", {"size_class": "huge"}, "unknown size_class"),
            ("assets", {"dimensions_m": [1, 2]}, "dimensions_m must be 3"),
            ("assets", {"triangles": []}, "triangles must be"),
            ("assets", {"triangles": [2501]}, "over the budget"),
            ("assets", {"triangles": [900, 900]}, "fewer triangles"),
            ("assets", {"export": "x/Desk.fbx"}, "export file must be named"),
            ("assets", {"colliders": ["COL_Chair_box_01"]}, "bad collider name"),
            ("assets", {"materials": ["Material.001"]}, "bad material name"),
            ("assets", {"textures": ["T_Wood"]}, "bad texture name"),
            ("assets", {"dependencies": ["nd.prop.home.gone"]}, "unknown dependency"),
            ("assets", {"provenance": {}}, "provenance: missing"),
            ("assets", {"provenance": {"creator": "x", "ai_assisted": True, "third_party": ["Font"]}},
             "not in licenses"),
            ("assets", {"status": "done"}, "unknown status"),
            ("assets", {"status": "validated"}, "file not found"),
            ("assets", {"status": "approved"}, "must be locked"),
            ("assets", {"status": "approved", "locked": True}, "need an approval record"),
            ("assets", {"approval": {"gate": "G4"}}, "approval: missing"),
            ("environments", {"measured": {"triangles": 300001, "draw_calls": 1, "texture_mb": 1}},
             "over the budget"),
            ("environments", {"measured": {"triangles": 1}}, "measured: missing"),
            ("environments", {"status": "validated"}, "measured performance is required"),
            ("characters", {"triangles": 51418}, "over the budget"),
            ("characters", {"materials": ["M_A"] * 18}, "over the budget"),
            ("characters", {"max_texture_px": 4096}, "over the budget"),
            ("characters", {"expressions": ["neutral"]}, "missing expression 'happy'"),
            ("characters", {"height_m": 158}, "height_m must be"),
            ("characters", {"dependencies": [CLASSROOM["id"]]}, "must not depend on environments"),
        ]
        for folder, changes, expected in cases:
            with self.subTest(folder=folder, changes=changes):
                self.assertIn(expected, self.errors_after(folder, **changes))
                self.write(folder, EXAMPLES[folder])

    def layout_errors(self, change=None, **metadata):
        """Errors of a small room with one desk and one lamp, after one change."""
        lamp = {**DESK, "id": "nd.prop.home.lamp", "interactive": True, "export": "unity/AssetLab/Assets/SM_Lamp.fbx"}
        wall = {**DESK, "id": "nd.arch.home.wall", "size_class": "module", "export": "unity/AssetLab/Assets/SM_Wall.fbx"}
        records = {a["id"]: a for a in (lamp, wall)}
        place = {"position": [-0.9, 0.0, -0.45], "rotation": [0.0, 0.707107, 0.0, 0.707107]}
        assets = [{"name": f"{n}_01", "id": r["id"], "model": r["export"].removeprefix("unity/AssetLab/"), "light": "probe",
                   "scale": [1.0, 1.0, 1.0], "parts": [], **copy.deepcopy(place)} for n, r in (("Lamp", lamp), ("Wall", wall))]
        anchors = [{"name": f"ANC_{t}_A_01", "target": "Lamp_01" if t == "INT" else "", **copy.deepcopy(place)}
                   for t in ("CAM", "CHR", "EXT", "INT")]
        environment = {**CLASSROOM, "dependencies": list(records), **metadata}
        light = {"name": "LampLight", "target": "Lamp_01", "position": [-0.9, 1.0, -0.45], "direction": [0.0, -1.0, 0.0],
                 "color": [1.0, 0.7, 0.4], "intensity": 0.1, "range": 1.0, "angle": 90.0}
        layout = {"format": 2, "id": CLASSROOM["id"], "name": "Classroom", "size_m": [7.2, 9.0, 3.0],
                  "sun": [0.0, -1.0, 0.0], "unique": "", "assets": assets, "anchors": anchors, "lights": [light]}
        if change:
            change(layout)
        return "\n".join(validate.check_layout(layout, environment, records))

    def test_layout_faults_are_caught(self):
        def put(group, index, **values):
            return lambda layout: layout[group][index].update(values)

        self.assertEqual(self.layout_errors(), "")
        cases = [
            (lambda layout: layout.pop("sun"), "missing field 'sun'"),
            (put("assets", 0, scale=None), "wrong type"),
            (lambda layout: layout.update(size_m=[1, 1, 1]), "another environment or size"),
            (lambda layout: layout["assets"].pop(), "dependencies do not match"),
            (put("assets", 0, id="nd.prop.home.gone"), "unknown asset ID 'nd.prop.home.gone'"),
            (put("assets", 0, model="Assets/SM_Old.fbx"), "model path changed"),
            (put("assets", 0, name="Lamp.001"), "two-digit number"),
            (put("assets", 0, scale=[-1, 1, 1]), "mirrored"),
            (put("assets", 0, position=[0.5, 0, -1]), "outside the room"),
            (put("assets", 1, position=[-1.0, 0, -0.45]), "modules must sit"),
            (put("assets", 1, rotation=[0, 0.1, 0, 0.995]), "modules must sit"),
            (put("assets", 1, parts=[{"name": "SM_Wall_Door_LOD0"}]), "missing field 'position'"),
            (put("assets", 1, parts=[{"name": "SM_Wall_Door_LOD0", "position": [0, 0, 0], "rotation": [0, 0, 0, 1]}]),
             "only interactive assets have moving parts"),
            (put("lights", 0, target=""), "needs a placed asset as its owner"),
            (put("anchors", 0, name="ANC_CAM_A_1"), "bad anchor name"),
            (put("anchors", 0, name="ANC_FOO_A_01"), "bad anchor name"),
            (put("anchors", 1, name="ANC_CAM_A_01"), "duplicate name"),
            (put("anchors", 3, target=""), "needs an interactive asset"),
            (put("anchors", 3, target="Wall_01"), "needs an interactive asset"),
            (put("anchors", 1, target="Gone_01"), "unknown target"),
            (lambda layout: layout["anchors"].pop(2), "missing anchor of type EXT"),
        ]
        for change, expected in cases:
            with self.subTest(expected):
                self.assertIn(expected, self.layout_errors(change))

    def test_a_finished_room_needs_finished_assets(self):
        room = {**CLASSROOM, "status": "approved", "dependencies": [DESK["id"]]}
        records = {DESK["id"]: DESK}
        self.assertIn("only draft", "\n".join(validate.check_built_environment(room, records, self.root)))
        records = {DESK["id"]: {**DESK, "status": "approved"}}
        self.assertEqual(validate.check_built_environment(room, records, self.root), [])

    def test_missing_field(self):
        data = copy.deepcopy(DESK)
        del data["source"]
        self.write("assets", data)
        self.assertIn("missing field 'source'", "\n".join(validate.check_metadata(self.root)))

    def test_duplicate_id(self):
        self.write("assets", DESK, "nd.prop.school.copy")
        self.assertIn("duplicate id", "\n".join(validate.check_metadata(self.root)))

    def test_unreadable_files_are_reported_not_raised(self):
        for text in ("{", "[]"):
            (self.root / "metadata/assets/bad.json").write_text(text, encoding="utf-8")
            self.assertEqual(len(validate.check_metadata(self.root)), 1)


class StorageTests(unittest.TestCase):
    def test_binary_art_must_stay_out_of_git(self):
        for path in ("art/library/desk.blend", "unity/Art/SM_Desk.FBX", "art/characters/a.vroid"):
            self.assertIn("must stay local", validate.storage_errors({path: 10})[0])

    def test_large_files_are_rejected(self):
        self.assertIn("over 1 MB", validate.storage_errors({"data.json": 2_000_000})[0])

    def test_normal_files_pass(self):
        self.assertEqual(validate.storage_errors({"docs/plan.md": 20_000, "a/M_Wood.ndmat": 300}), [])

    def test_this_repository_follows_the_rules(self):
        self.assertEqual(validate.check_storage(validate.ROOT), [])


if __name__ == "__main__":
    unittest.main()
