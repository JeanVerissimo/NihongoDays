# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write one asset collection to FBX, its materials and its measured metadata."""
import datetime
import hashlib
import json
from contextlib import contextmanager
from types import SimpleNamespace
from unittest import mock

import bpy
from io_scene_fbx import export_fbx_bin, fbx_utils

import nd_checks
from nd_paths import MATERIALS, ROOT, asset_name, metadata_errors, metadata_path, write_json

FIXED_TIME = datetime.datetime(2000, 1, 1)


def export_asset(metadata: dict, update_materials: bool = False) -> list[str]:
    """Export the collection for this item from the open file. Returns warnings."""
    name = asset_name(metadata)
    target = bpy.data.collections.get(f"SM_{name}")
    if target is None:
        raise SystemExit(f"collection SM_{name} not found")
    report = nd_checks.check_collection(target, name, metadata["interactive"], metadata["size_class"])
    updated = {**metadata, **report.measured}
    if not report.errors:
        report.errors = metadata_errors(updated)
    if not report.errors:
        descriptions, report.errors = shared_materials(updated["materials"], update_materials)
    if report.errors:
        raise SystemExit("\n".join(f"ERROR {e}" for e in report.errors))

    write_fbx(target, ROOT / metadata["export"])
    for material, description in descriptions.items():
        write_json(MATERIALS / f"{material}.ndmat", description)
    write_json(metadata_path(metadata["id"]), updated)
    return report.warnings


def shared_materials(names: list[str], update: bool) -> tuple[dict, list[str]]:
    """Descriptions of the materials, and an error for each that would change a shared one."""
    descriptions = {name: describe_material(bpy.data.materials[name]) for name in names}
    return descriptions, [f"{m} differs from the shared material. Rename it, or use --update-materials"
                          for m, d in descriptions.items() if not update and changed(m, d)]


def write_fbx(target, path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in target.all_objects:
        obj.select_set(True)
    # No timestamp, local paths or random IDs: unchanged assets stay byte-identical
    # on any computer, so a changed file always means a changed asset.
    set_property = fbx_utils.elem_props_set

    def set_without_path(element, kind, name, *values, **options):
        if name == b"Original|ApplicationNativeFile":
            values = ("",)
        set_property(element, kind, name, *values, **options)

    def stable_hash(key):
        return int.from_bytes(hashlib.sha256(repr(key).encode()).digest()[:7], "big")

    clock = SimpleNamespace(datetime=SimpleNamespace(now=lambda *_: FIXED_TIME))
    with mock.patch.object(export_fbx_bin, "datetime", clock), \
            mock.patch.object(fbx_utils, "elem_props_set", set_without_path), \
            mock.patch.object(fbx_utils, "hash", stable_hash, create=True), images_unlinked(target):
        bpy.ops.export_scene.fbx(
            filepath=str(path), use_selection=True, object_types={"MESH"},
            axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True,
            mesh_smooth_type="OFF", use_tspace=False, colors_type="NONE", bake_anim=False,
            path_mode="STRIP", embed_textures=False)


@contextmanager
def images_unlinked(target):
    """Hide textures from the FBX exporter, which would store absolute local paths.

    Unity reads the textures from the .ndmat files instead.
    """
    materials = {m for o in target.all_objects for m in o.data.materials if m}
    linked = [(n, n.image) for m in materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]
    try:
        for node, _ in linked:
            node.image = None
        yield
    finally:
        for node, image in linked:
            node.image = image


def describe_material(material) -> dict:
    """The values Unity needs, read from the Principled shader. Colors are linear."""
    shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
    images = {i.name.rsplit("_", 1)[1]: i.name for i in nd_checks.material_images(material)}
    strength = shader["Emission Strength"].default_value

    def color(socket, factor=1.0):
        return [round(c * factor, 5) for c in shader[socket].default_value[:3]]

    description = {
        "baseColor": [1.0, 1.0, 1.0] if "BaseColor" in images else color("Base Color"),
        "metallic": round(shader["Metallic"].default_value, 4),
        "smoothness": round(1 - shader["Roughness"].default_value, 4),
        "emission": [strength] * 3 if "Emission" in images else color("Emission Color", strength),
        "baseMap": images.get("BaseColor", ""),
        "normalMap": images.get("Normal", ""),
        "maskMap": images.get("Mask", ""),
        "emissionMap": images.get("Emission", ""),
    }
    opacity = round(shader["Alpha"].default_value, 4)
    return description if opacity == 1 else {**description, "opacity": opacity}


def changed(material: str, description: dict) -> bool:
    path = MATERIALS / f"{material}.ndmat"
    return path.exists() and json.loads(path.read_text(encoding="utf-8")) != description
