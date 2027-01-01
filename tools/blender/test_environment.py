# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Seeded-fault tests for the environment exporter. They need the library .blend files, which are local only.

blender --background --python-exit-code 1 --python tools/blender/test_environment.py
"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402

import build_environment_test as test_room  # noqa: E402
import nd_build as build  # noqa: E402
import nd_layout  # noqa: E402
from nd_paths import ROOT, load_metadata, skip_without_art  # noqa: E402


setUpModule = skip_without_art


def placed(name):
    return bpy.data.objects[name]


def library_of(name):
    return next(iter(placed(name).instance_collection.all_objects)).library


def add_loose_mesh():
    build.boxes("Desk_01", [((1, 1, 1), (0, 0, 0))], bpy.data.collections["Placed"])


def skew():
    placed("DeskStudy_01").scale = (1, 2, 1)
    bpy.context.view_layer.update()


FAULTS = {
    "Desk_01: is not a linked library asset": add_loose_mesh,
    "LampDesk_01: linked file not found": lambda: setattr(library_of("LampDesk_01"), "filepath", "//gone.blend"),
    "LampDesk_01: link must be relative": lambda: setattr(
        library_of("LampDesk_01"), "filepath", bpy.path.abspath(library_of("LampDesk_01").filepath)),
    "Pencil_02: is skewed": skew,
}


class EnvironmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory(dir=ROOT / "art")  # On the same drive, so that links can be relative.
        cls.addClassCleanup(folder.cleanup)
        cls.metadata = load_metadata(test_room.ID)
        cls.file = Path(folder.name, "room.blend")
        test_room.room(cls.metadata)
        build.save_source({**cls.metadata, "source": str(cls.file)})
        cls.addClassCleanup(build.new_file)

    def setUp(self):
        bpy.ops.wm.open_mainfile(filepath=str(self.file))
        bpy.context.view_layer.update()

    def export(self):
        """Export without writing any file. Returns the layout text that would be written."""
        written = {}
        with mock.patch.object(Path, "write_text", lambda path, text, **_: written.update({path.name: text})), \
                mock.patch.object(nd_layout, "write_fbx"), mock.patch.object(nd_layout, "write_json"):
            nd_layout.export_environment(self.metadata)
        return written[Path(self.metadata["export"]).name]

    def test_a_rebuilt_room_gives_the_same_layout(self):
        text = self.export()
        self.assertEqual(text, self.export())
        self.assertEqual(text, (ROOT / self.metadata["export"]).read_text(encoding="utf-8"))

    def test_every_seeded_fault_is_caught(self):
        for expected, break_it in FAULTS.items():
            with self.subTest(expected):
                self.setUp()
                break_it()
                self.assertIn(expected, "\n".join(nd_layout.read_placed(nd_layout.library())[2]))

    def test_assets_without_an_id_are_named(self):
        records = {p: r for p, r in nd_layout.library().items() if not r["id"].endswith("lamp_desk")}
        self.assertIn("LampDesk_01: no asset ID for SM_LampDesk", "\n".join(nd_layout.read_placed(records)[2]))

    def test_validator_errors_stop_the_export(self):
        bpy.data.objects.remove(placed("ANC_EXT_Door_01"))
        with self.assertRaisesRegex(SystemExit, "missing anchor of type EXT"):
            self.export()

    def test_whole_collections_from_the_asset_browser_work(self):
        path = ROOT / load_metadata("nd.prop.home.bookshelf_tall")["source"]
        with bpy.data.libraries.load(str(path), link=True, relative=True) as (_, wanted):
            wanted.collections = ["SM_BookshelfTall"]
        obj = bpy.data.objects.new("BookshelfTall_01", None)
        obj.instance_type, obj.instance_collection = "COLLECTION", wanted.collections[0]
        bpy.data.collections["Placed"].objects.link(obj)
        bpy.context.view_layer.update()
        entries, _, errors = nd_layout.read_placed(nd_layout.library())
        self.assertEqual(errors, [])
        self.assertIn("nd.prop.home.bookshelf_tall", {e["id"] for e in entries})

    def test_colliders_do_not_cover_the_room(self):
        self.assertFalse([o.name for o in bpy.data.objects if o.library and o.name.startswith("COL_")])


if __name__ == "__main__":
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
