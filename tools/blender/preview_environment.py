# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Render an environment from every camera anchor and from above into renders/<id>/.

blender --background --python-exit-code 1 --python tools/blender/preview_environment.py -- <id>
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

import nd_build as build  # noqa: E402
from nd_env import ANCHOR_COLORS  # noqa: E402
from nd_paths import ROOT, load_metadata, script_args  # noqa: E402

# A camera looks along its -Z axis and an anchor faces -Y.
TURN = Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")


def render(metadata: dict) -> None:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / metadata["source"]))
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Preview")
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.9, 0.9, 0.9, 1)
    scene.world = world
    camera = bpy.data.objects.new("Preview_Camera", bpy.data.cameras.new("Preview_Camera"))
    camera.data.sensor_fit, camera.data.angle, camera.data.clip_start = "VERTICAL", math.radians(60), 0.05
    scene.collection.objects.link(camera)
    scene.camera = camera
    bpy.data.collections["Anchors"].hide_render = True
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.view_settings.view_transform = "Standard"
    for anchor in list(bpy.data.collections["Anchors"].all_objects):
        if anchor.name.startswith("ANC_CAM_"):
            camera.matrix_world = anchor.matrix_world @ TURN
            scene.render.filepath = str(ROOT / "renders" / metadata["id"] / f"{anchor.name}_blender.png")
            bpy.ops.render.render(write_still=True)
    plan(metadata, camera)


def plan(metadata: dict, camera) -> None:
    """A floor plan without the ceiling. Every anchor is drawn on top, in the color of its type."""
    width, depth, height = metadata["size_m"]
    for obj in list(bpy.data.collections["Placed"].all_objects):  # Hiding objects changes the collection.
        obj.hide_render = obj.name.startswith("Ceiling")
    bpy.data.collections["Anchors"].hide_render = False
    for kind, color in ANCHOR_COLORS.items():
        if f"Anchor_{kind}" in bpy.data.meshes:
            paint = build.material(f"Plan_{kind}", (0, 0, 0), emission=color[:3])
            bpy.data.meshes[f"Anchor_{kind}"].materials.append(paint)
    for anchor in list(bpy.data.collections["Anchors"].all_objects):
        turn = anchor.matrix_world.to_euler().z
        anchor.rotation_euler, anchor.location.z = (0, 0, turn), height + 0.1
    scene = bpy.context.scene
    camera.data.type, camera.data.sensor_fit, camera.data.ortho_scale = "ORTHO", "VERTICAL", depth + 0.4
    camera.matrix_world = Matrix.Translation((width / 2, depth / 2, height + 2))
    scene.render.resolution_y = 1600
    scene.render.resolution_x = round(1600 * (width + 0.4) / (depth + 0.4))
    scene.render.filepath = str(ROOT / "renders" / metadata["id"] / "plan.png")
    bpy.ops.render.render(write_still=True)


for environment_id in script_args() or [sys.exit(__doc__)]:
    render(load_metadata(environment_id))
