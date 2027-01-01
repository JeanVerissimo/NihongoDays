# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the asymmetric object that proves the Blender to Unity pipeline.

blender --background --python-exit-code 1 --python tools/blender/build_pipeline_test.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402

import nd_build as build  # noqa: E402
from nd_paths import load_metadata  # noqa: E402

TEXTURE_PX = 512


def checker() -> bpy.types.Material:
    result = build.material("Checker_Source")
    nodes, links = result.node_tree.nodes, result.node_tree.links
    texture = nodes.new("ShaderNodeTexChecker")
    texture.inputs["Color1"].default_value = (0.80, 0.66, 0.45, 1)
    texture.inputs["Color2"].default_value = (0.55, 0.40, 0.24, 1)
    texture.inputs["Scale"].default_value = 8
    coordinates = nodes.new("ShaderNodeTexCoord")
    links.new(coordinates.outputs["UV"], texture.inputs["Vector"])
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    return result


def create():
    """A 0.9 x 0.6 x 0.8 m block. The red part marks the front, off to one side."""
    build.new_file()
    source = checker()
    base = build.bake_tile(source, "T_PipelineTest_BaseColor", TEXTURE_PX)
    bpy.data.materials.remove(source)
    textured = build.material("M_PipelineTest_Textured", maps=[
        base,
        build.flat_image("T_PipelineTest_Normal", (0.5, 0.5, 1, 1)),
        build.flat_image("T_PipelineTest_Mask", (0, 1, 0, 0.4)),
    ])
    red = build.material("M_PipelineTest_Red", color=(0.8, 0.05, 0.05), roughness=0.3)

    target = build.collection("SM_PipelineTest")
    body = [((0.9, 0.6, 0.5), (0, 0, 0.25)), ((0.3, 0.6, 0.3), (-0.3, 0, 0.65))]
    marker = [((0.2, 0.1, 0.1), (0.3, -0.35, 0.4))]
    hinge = (0.3, -0.3, 0.4)
    shown = [
        (build.boxes("SM_PipelineTest_LOD0", body, target, bevel=0.01), textured),
        (build.boxes("SM_PipelineTest_LOD1", body, target), textured),
        (build.boxes("SM_PipelineTest_Marker_LOD0", marker, target, hinge, bevel=0.01), red),
        (build.boxes("SM_PipelineTest_Marker_LOD1", marker, target, hinge), red),
    ]
    for obj, surface in shown:
        obj.data.materials.append(surface)
        build.unwrap(obj, TEXTURE_PX)
    build.boxes("COL_PipelineTest_box_01", body[:1], target)
    build.boxes("COL_PipelineTest_convex_01", body[1:], target)
    return target


if __name__ == "__main__":
    metadata = load_metadata("nd.prop.shared.pipeline_test")
    create()
    build.save_source(metadata)
    print("BUILT", metadata["source"])
