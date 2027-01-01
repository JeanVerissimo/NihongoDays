# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Seeded-fault tests for the Blender checks and the exporter.

blender --background --python-exit-code 1 --python tools/blender/test_blender_tools.py
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402

import nd_build as build  # noqa: E402
import nd_checks  # noqa: E402
import nd_export  # noqa: E402
import nd_paths  # noqa: E402

BODY = "SM_Crate_LOD0"
COLLIDER = "COL_Crate_box_01"


def crate():
    build.new_file()
    image = bpy.data.images.new("T_Crate_BaseColor", 512, 512)
    surface = build.material("M_Crate", maps=[image])
    target = build.collection("SM_Crate")
    size, center = (0.9, 0.5, 0.5), (0, 0, 0.25)
    for name in (BODY, "SM_Crate_LOD1"):
        obj = build.boxes(name, [(size, center)], target)
        obj.data.materials.append(surface)
        build.unwrap(obj, 512)
    build.boxes(COLLIDER, [(size, center)], target)
    return target


def edit(name, change):
    mesh = bmesh.new()
    mesh.from_mesh(bpy.data.objects[name].data)
    mesh.faces.ensure_lookup_table()
    mesh.verts.ensure_lookup_table()
    change(mesh)
    mesh.to_mesh(bpy.data.objects[name].data)
    mesh.free()


def body():
    return bpy.data.objects[BODY]


def duplicate_face(mesh):
    bmesh.ops.duplicate(mesh, geom=[mesh.faces[0]])


def scale_uv(layer, factor):
    for loop in body().data.uv_layers[layer].data:
        loop.uv = loop.uv * factor


def stack_uv1():
    data = body().data
    for face in data.polygons:
        for loop, uv in zip(face.loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            data.uv_layers["UV1"].data[loop].uv = uv


def pack_image():
    image = bpy.data.images["T_Crate_BaseColor"]
    image.pixels[0] = 0.5  # An untouched generated image cannot be packed.
    image.update()
    image.pack()


FAULTS = {
    "unexpected object type or name": lambda: setattr(body(), "name", "Cube.001"),
    "must not have a parent": lambda: setattr(body(), "parent", bpy.data.objects[COLLIDER]),
    "rotation and scale must be applied": lambda: setattr(body(), "scale", (1, 1, 2)),
    "modifiers must be applied": lambda: body().modifiers.new("Bevel", "BEVEL"),
    "loose vertices": lambda: edit(BODY, lambda m: m.verts.new((0, 0, 0))),
    "faces with no area": lambda: edit(BODY, lambda m: m.faces.new([m.verts.new((i, 0, 0)) for i in range(3)])),
    "duplicate faces": lambda: edit(BODY, duplicate_face),
    "flipped normals": lambda: edit(BODY, lambda m: m.faces[0].normal_flip()),
    "flipped normals ": lambda: edit(BODY, lambda m: [f.normal_flip() for f in m.faces]),
    "is not an axis-aligned box": lambda: edit(COLLIDER, lambda m: setattr(m.verts[0], "co", (0, 0, 0))),
    "is not convex": lambda: (
        edit(COLLIDER, lambda m: [f.normal_flip() for f in m.faces]),
        setattr(bpy.data.objects[COLLIDER], "name", "COL_Crate_convex_01")),
    "must have every LOD": lambda: setattr(bpy.data.objects["SM_Crate_LOD1"], "name", "SM_Crate_Lid_LOD1"),
    "every slot needs a material": lambda: body().data.materials.clear(),
    "two UV layers": lambda: body().data.uv_layers.remove(body().data.uv_layers["UV1"]),
    "px/m, expected": lambda: scale_uv("UV0", 0.25),
    "leaves the 0 to 1 range": lambda: scale_uv("UV1", 3),
    "UV1 faces overlap": stack_uv1,
    "bake these procedural nodes": lambda: bpy.data.materials["M_Crate"].node_tree.nodes.new("ShaderNodeTexNoise"),
    "powers of two": lambda: bpy.data.images["T_Crate_BaseColor"].scale(500, 512),
    "must not be packed": pack_image,
}


class CheckTests(unittest.TestCase):
    def check(self, interactive=False, size_class="module"):
        return nd_checks.check_collection(bpy.data.collections["SM_Crate"], "Crate", interactive, size_class)

    def test_good_asset_passes_and_is_measured(self):
        crate()
        report = self.check()
        self.assertEqual((report.errors, report.warnings), ([], []))
        self.assertEqual(report.measured["dimensions_m"], [0.9, 0.5, 0.5])
        self.assertEqual(report.measured["triangles"], [12, 12])

    def test_every_seeded_fault_is_caught(self):
        for expected, break_it in FAULTS.items():
            with self.subTest(expected):
                crate()
                break_it()
                self.assertIn(expected.strip(), "\n".join(self.check().errors))

    def test_open_edges_are_a_warning(self):
        crate()
        edit(BODY, lambda m: m.faces.remove(m.faces[0]))
        report = self.check()
        self.assertEqual(report.errors, [])
        self.assertIn("open edges", report.warnings[0])

    def test_module_must_fit_the_grid(self):
        crate()
        edit(BODY, lambda m: bmesh.ops.scale(m, vec=(1.1, 1, 1), verts=m.verts))
        self.assertIn("not a multiple", "\n".join(self.check().errors))
        self.assertNotIn("not a multiple", "\n".join(self.check(size_class="small").errors))

    def test_moving_parts_need_an_interactive_prop(self):
        crate()
        for level in (0, 1):
            part = bpy.data.objects[f"SM_Crate_LOD{level}"].copy()
            part.data = part.data.copy()
            part.name = f"SM_Crate_Lid_LOD{level}"
            bpy.data.collections["SM_Crate"].objects.link(part)
        self.assertIn("must be one mesh", "\n".join(self.check().errors))
        self.assertEqual(self.check(interactive=True).errors, [])


class ExportTests(unittest.TestCase):
    def test_validator_checks_measured_metadata(self):
        faults = {
            None: lambda: None,
            "bad material name": lambda: setattr(bpy.data.materials["M_Crate"], "name", "Material"),
            "bad texture name": lambda: setattr(bpy.data.images["T_Crate_BaseColor"], "name", "wood_BaseColor"),
        }
        metadata = {**nd_paths.load_metadata("nd.prop.shared.pipeline_test"), "export": "x/SM_Crate.fbx"}
        for expected, break_it in faults.items():
            with self.subTest(expected):
                crate()
                break_it()
                report = nd_checks.check_collection(bpy.data.collections["SM_Crate"], "Crate", True, "module")
                self.assertEqual(report.errors, [])
                # Equal triangle counts are the crate's own fault, so give the second LOD fewer.
                errors = nd_paths.metadata_errors({**metadata, **report.measured, "triangles": [12, 6]})
                self.assertEqual([e.split(" '")[0] for e in errors], [expected] if expected else [])

    def test_broken_validator_stops_the_export(self):
        with mock.patch.object(nd_paths, "VALIDATOR", Path("missing.py")), self.assertRaises(RuntimeError):
            nd_paths.metadata_errors({})

    def test_exporting_twice_gives_identical_files(self):
        # Separate processes, because Python seeds its hashes differently in each one.
        with tempfile.TemporaryDirectory() as folder:
            first, second = Path(folder, "a", "SM_Crate.fbx"), Path(folder, "b", "SM_Crate.fbx")
            for path in (first, second):
                path.parent.mkdir()
                subprocess.run([bpy.app.binary_path, "--background", "--factory-startup", "--python-exit-code", "1",
                                "--python", __file__, "--", "--write-crate", str(path)],
                               check=True, capture_output=True, timeout=60)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            self.assertNotIn(Path(folder).name.encode(), first.read_bytes())

    def test_locked_source_is_never_overwritten(self):
        crate()
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder, "locked.blend")
            source.write_bytes(b"approved")
            with self.assertRaisesRegex(SystemExit, "locked"):
                build.save_source({"id": "x", "locked": True, "source": str(source)})
            self.assertEqual(source.read_bytes(), b"approved")

    def test_missing_locked_source_can_be_rebuilt(self):
        crate()
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder, "new", "locked.blend")
            build.save_source({"id": "x", "locked": True, "source": str(source)})
            self.assertTrue(source.is_file())
            build.new_file()

    def test_changed_shared_material_is_detected(self):
        crate()
        description = nd_export.describe_material(bpy.data.materials["M_Crate"])
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(nd_export, "MATERIALS", Path(folder)):
            self.assertFalse(nd_export.changed("M_Crate", description))
            nd_export.write_json(Path(folder, "M_Crate.ndmat"), description)
            self.assertFalse(nd_export.changed("M_Crate", description))
            self.assertTrue(nd_export.changed("M_Crate", {**description, "metallic": 1.0}))


def write_crate(path: Path) -> None:
    target = crate()
    bpy.ops.wm.save_as_mainfile(filepath=str(path.with_suffix(".blend")))
    nd_export.write_fbx(target, path)


if __name__ == "__main__":
    if "--write-crate" in sys.argv:
        write_crate(Path(sys.argv[-1]))
        sys.exit(0)
    result = unittest.main(argv=["blender"], exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
