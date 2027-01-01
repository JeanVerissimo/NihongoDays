# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Render an environment from every camera anchor into renders/<id>/, to compare it with Unity.

blender --background --python-exit-code 1 --python tools/blender/preview_environment.py -- <id>
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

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
    for anchor in bpy.data.collections["Anchors"].all_objects:
        if anchor.name.startswith("ANC_CAM_"):
            camera.matrix_world = anchor.matrix_world @ TURN
            scene.render.filepath = str(ROOT / "renders" / metadata["id"] / f"{anchor.name}_blender.png")
            bpy.ops.render.render(write_still=True)


for environment_id in script_args() or [sys.exit(__doc__)]:
    render(load_metadata(environment_id))
