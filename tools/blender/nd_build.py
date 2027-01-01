# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Helpers for scripts that create assets."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from nd_paths import ROOT, TEXTURES

TEXELS_PER_METER = 512


def new_file() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"


def collection(name: str) -> bpy.types.Collection:
    result = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(result)
    return result


def boxes(name, parts, target, origin=(0, 0, 0), bevel=0.0) -> bpy.types.Object:
    """One mesh object made of boxes. Each part is (size, center) in meters.

    Centers are world positions. The object pivot sits at origin.
    """
    mesh = bmesh.new()
    for size, center in parts:
        matrix = Matrix.Translation(Vector(center) - Vector(origin)) @ Matrix.Diagonal((*size, 1))
        geometry = bmesh.ops.create_cube(mesh, size=1, matrix=matrix)
        if bevel:
            edges = list({e for v in geometry["verts"] for e in v.link_edges})
            bmesh.ops.bevel(mesh, geom=edges, offset=bevel, segments=1, affect="EDGES", profile=0.5)
    data = bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    mesh.free()
    obj = bpy.data.objects.new(name, data)
    obj.location = origin
    target.objects.link(obj)
    return obj


def unwrap(obj, texture_px: int, texels_per_meter: int = TEXELS_PER_METER) -> None:
    """UV0: box projection at a fixed texel density. UV1: packed lightmap layout."""
    data = obj.data
    while data.uv_layers:
        data.uv_layers.remove(data.uv_layers[0])
    uv0 = data.uv_layers.new(name="UV0")
    scale = texels_per_meter / texture_px
    for face in data.polygons:
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        u, v = [i for i in range(3) if i != axis]
        for loop in face.loop_indices:
            position = data.vertices[data.loops[loop].vertex_index].co
            uv0.data[loop].uv = (position[u] * scale, position[v] * scale)

    data.uv_layers.active = data.uv_layers.new(name="UV1")
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")
    data.uv_layers.active = uv0 = data.uv_layers["UV0"]
    uv0.active_render = True


def material(name, color=(1, 1, 1), metallic=0.0, roughness=0.5, emission=(0, 0, 0), maps=()):
    """A material the exporter understands. Colors are linear RGB.

    maps: saved images named T_<Name>_<BaseColor, Normal, Mask or Emission>.
    """
    result = bpy.data.materials.new(name)
    nodes, links = result.node_tree.nodes, result.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Emission Color"].default_value = (*emission, 1)
    shader.inputs["Emission Strength"].default_value = 1.0 if any(emission) else 0.0
    for image in maps:
        node = nodes.new("ShaderNodeTexImage")
        node.image = image
        kind = image.name.rsplit("_", 1)[1]
        if kind == "BaseColor":
            links.new(node.outputs["Color"], shader.inputs["Base Color"])
        elif kind == "Emission":
            links.new(node.outputs["Color"], shader.inputs["Emission Color"])
            shader.inputs["Emission Strength"].default_value = 1.0
        elif kind == "Normal":
            bump = nodes.new("ShaderNodeNormalMap")
            links.new(node.outputs["Color"], bump.inputs["Color"])
            links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        elif kind == "Mask":
            split = nodes.new("ShaderNodeSeparateColor")
            invert = nodes.new("ShaderNodeInvert")
            links.new(node.outputs["Color"], split.inputs["Color"])
            links.new(split.outputs["Red"], shader.inputs["Metallic"])
            links.new(node.outputs["Alpha"], invert.inputs["Color"])
            links.new(invert.outputs["Color"], shader.inputs["Roughness"])
    return result


def save_image(image: bpy.types.Image) -> bpy.types.Image:
    """Write the only copy of a texture into the Unity project and link to it."""
    TEXTURES.mkdir(parents=True, exist_ok=True)
    image.filepath_raw = str(TEXTURES / f"{image.name}.png")
    image.file_format = "PNG"
    image.save()
    image.source = "FILE"
    return image


def flat_image(name: str, color, size: int = 32) -> bpy.types.Image:
    """A single-color Normal or Mask texture."""
    image = bpy.data.images.new(name, size, size, alpha=True, is_data=True)
    image.pixels[:] = list(color) * (size * size)
    return save_image(image)


def bake_tile(source: bpy.types.Material, name: str, size_px: int, size_m: float = 1.0) -> bpy.types.Image:
    """Bake the base color of a non-metallic procedural material to a square tile."""
    scene = bpy.context.scene
    previous_engine = scene.render.engine
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 4
    bpy.ops.mesh.primitive_plane_add(size=size_m)
    plane = bpy.context.active_object
    plane.data.materials.append(source)
    image = bpy.data.images.new(name, size_px, size_px)
    node = source.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    source.node_tree.nodes.active = node
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=0)
    source.node_tree.nodes.remove(node)
    bpy.data.objects.remove(plane, do_unlink=True)
    scene.render.engine = previous_engine
    return save_image(image)


def save_source(metadata: dict) -> None:
    """Save the .blend, unless the owner has locked the item."""
    if metadata["locked"]:
        raise SystemExit(f"{metadata['id']} is locked. Generated files may not replace it")
    path = ROOT / metadata["source"]
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile(compress=True)
