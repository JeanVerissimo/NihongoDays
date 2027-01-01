# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Render an asset from the front, side and a three-quarter view into renders/.

blender --background --python-exit-code 1 --python tools/blender/preview_asset.py -- <id> [<id> ...]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import nd_checks  # noqa: E402
from nd_paths import ROOT, asset_name, load_metadata, script_args  # noqa: E402

VIEWS = {"front": (0, -1, 0.15), "side": (1, 0, 0.15), "angle": (0.7, -1, 0.6)}


def render(metadata: dict) -> None:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / metadata["source"]))
    scene = bpy.context.scene
    target = bpy.data.collections[f"SM_{asset_name(metadata)}"]
    shown = [o for o in target.all_objects if o.name.endswith("_LOD0")]
    for obj in scene.objects:
        obj.hide_render = obj not in shown
    low, high = nd_checks.bounds(shown)
    center = Vector((low + high) / 2)
    radius = float(((high - low) ** 2).sum() ** 0.5) / 2

    world = bpy.data.worlds.new("Preview")
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.50, 0.54, 0.60, 1)
    scene.world = world
    sun = bpy.data.objects.new("Preview_Sun", bpy.data.lights.new("Preview_Sun", "SUN"))
    sun.data.energy = 1.6
    sun.rotation_euler = (0.7, 0.2, 0.6)
    camera = bpy.data.objects.new("Preview_Camera", bpy.data.cameras.new("Preview_Camera"))
    for obj in (sun, camera):
        scene.collection.objects.link(obj)
    camera.data.clip_start = 0.01
    scene.camera = camera
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = 640
    scene.view_settings.view_transform = "Standard"
    for view, direction in VIEWS.items():
        direction = Vector(direction).normalized()
        camera.location = center + direction * radius * 3.6
        camera.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
        scene.render.filepath = str(ROOT / "renders" / f"{metadata['id']}_{view}.png")
        bpy.ops.render.render(write_still=True)


for asset_id in script_args() or [sys.exit(__doc__)]:
    render(load_metadata(asset_id))
