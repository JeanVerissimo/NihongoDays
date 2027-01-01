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


def add_object(name, mesh, target) -> bpy.types.Object:
    """Turn a bmesh into an object and free the bmesh."""
    data = bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    mesh.free()
    obj = bpy.data.objects.new(name, data)
    target.objects.link(obj)
    return obj


def prism(name, outline, start, end, target, axis="x") -> bpy.types.Object:
    """Stretch a convex or concave outline along an axis. Outline points use the other two axes, in order."""
    mesh = bmesh.new()

    def point(along, pair):
        return {"x": (along, *pair), "y": (pair[0], along, pair[1]), "z": (*pair, along)}[axis]

    first, last = ([mesh.verts.new(point(a, p)) for p in outline] for a in (start, end))
    mesh.faces.new(first)
    mesh.faces.new(last)
    for i, j in zip(range(len(outline)), [*range(1, len(outline)), 0]):
        mesh.faces.new((first[i], first[j], last[j], last[i]))
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces)
    return add_object(name, mesh, target)


def wall(name, xs, zs, holes, thickness, target) -> bpy.types.Object:
    """A closed wall whose room side is at y = 0 and faces -Y.

    xs and zs are the grid lines. holes lists the (column, row) cells to leave open.
    """
    mesh, points = bmesh.new(), {}
    cells = {(i, j) for i in range(len(xs) - 1) for j in range(len(zs) - 1)} - set(holes)

    def vert(i, back, j):
        key = (i, back, j)
        if key not in points:
            points[key] = mesh.verts.new((xs[i], thickness * back, zs[j]))
        return points[key]

    for i, j in cells:
        corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        mesh.faces.new([vert(a, 0, b) for a, b in corners])
        mesh.faces.new([vert(a, 1, b) for a, b in reversed(corners)])
        for side, (a, b) in zip([(0, -1), (1, 0), (0, 1), (-1, 0)], zip(corners, corners[1:] + corners[:1])):
            if (i + side[0], j + side[1]) not in cells:
                mesh.faces.new([vert(a[0], 0, a[1]), vert(a[0], 1, a[1]), vert(b[0], 1, b[1]), vert(b[0], 0, b[1])])
    return add_object(name, mesh, target)


def lathe(name, profile, target, origin=(0, 0, 0), direction=(0, 0, 1), sides=16) -> bpy.types.Object:
    """Turn (radius, height) points around a direction that starts at origin."""
    mesh, rings = bmesh.new(), []
    matrix = Matrix.Translation(origin) @ Vector(direction).to_track_quat("Z", "Y").to_matrix().to_4x4()
    for radius, height in profile:
        rings.append([mesh.verts.new(matrix @ Vector((radius * math.cos(a), radius * math.sin(a), height)))
                      for a in (2 * math.pi * k / sides for k in range(sides))])
    for low, high in zip(rings, rings[1:]):
        for k in range(sides):
            mesh.faces.new((low[k], low[(k + 1) % sides], high[(k + 1) % sides], high[k]))
    mesh.faces.new(reversed(rings[0]))
    mesh.faces.new(rings[-1])
    return add_object(name, mesh, target)


def sheet(name, rows, thickness, target) -> bpy.types.Object:
    """A soft sheet, such as cloth, through a grid of points. The thickness grows along the normals."""
    mesh = bmesh.new()
    grid = [[mesh.verts.new(p) for p in row] for row in rows]
    for low, high in zip(grid, grid[1:]):
        for k in range(len(low) - 1):
            mesh.faces.new((low[k], low[k + 1], high[k + 1], high[k]))
    obj = add_object(name, mesh, target)
    select([obj])
    solid = obj.modifiers.new("Thickness", "SOLIDIFY")
    solid.thickness, solid.offset = thickness, 1
    bpy.ops.object.modifier_apply(modifier=solid.name)
    return obj


def strap(name, path, width, thickness, target) -> bpy.types.Object:
    """A flat band along points that mostly lie in an XZ plane. Its thin side points along Y."""
    path = [Vector(p) for p in path]
    mesh, rings = bmesh.new(), []
    for k, point in enumerate(path):
        along = path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]
        side = Vector((along.z, 0, -along.x)).normalized() * width / 2
        deep = Vector((0, thickness / 2, 0))
        rings.append([mesh.verts.new(point + a * side + b * deep) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for low, high in zip(rings, rings[1:]):
        for k in range(4):
            mesh.faces.new((low[k], low[(k + 1) % 4], high[(k + 1) % 4], high[k]))
    mesh.faces.new(rings[0])
    mesh.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces)
    return add_object(name, mesh, target)


def select(objects) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def soften(obj, width: float, segments: int = 2) -> None:
    """Round every sharp edge and shade it smoothly, while large faces stay flat."""
    select([obj])
    if width:
        bevel = obj.modifiers.new("Bevel", "BEVEL")
        bevel.width, bevel.segments = width, segments
        bevel.limit_method, bevel.angle_limit = "ANGLE", math.radians(40)
        bpy.ops.object.modifier_apply(modifier=bevel.name)
    for face in obj.data.polygons:
        face.use_smooth = True
    obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
    bpy.ops.object.modifier_apply(modifier="Normals")


def join(objects, name: str, pivot=(0, 0, 0)) -> bpy.types.Object:
    """Merge objects built at their world position. The result keeps every material slot."""
    select(objects)
    if len(objects) > 1:
        bpy.ops.object.join()
    result = objects[0]
    result.name = result.data.name = name
    result.data.transform(Matrix.Translation(-Vector(pivot)))
    result.location = pivot
    return result


def unwrap(obj, texture_px: int, texels_per_meter: int = TEXELS_PER_METER) -> None:
    """UV0: box projection at a fixed texel density. UV1: packed lightmap layout."""
    project_uv(obj, texels_per_meter / texture_px)
    lightmap_uv(obj)


def project_uv(obj, scale: float, grain: bool = False) -> None:
    """UV0 by box projection. scale is the number of texture repeats per meter.

    With grain, the texture runs along the longest side of each board, and
    every board uses another part of the texture.
    """
    data = obj.data
    while data.uv_layers:
        data.uv_layers.remove(data.uv_layers[0])
    uv0 = data.uv_layers.new(name="UV0")
    boards = loose_parts(data) if grain else [range(len(data.polygons))]
    for number, board in enumerate(boards):
        points = [data.vertices[v].co for face in board for v in data.polygons[face].vertices]
        extent = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
        longest = extent.index(max(extent))
        shift = (number * 0.37 % 1, number * 0.61 % 1) if grain else (0, 0)
        for face in (data.polygons[i] for i in board):
            axis = max(range(3), key=lambda i: abs(face.normal[i]))
            u, v = [i for i in range(3) if i != axis]
            if grain and v == longest:
                u, v = v, u
            for loop in face.loop_indices:
                position = data.vertices[data.loops[loop].vertex_index].co
                uv0.data[loop].uv = (position[u] * scale + shift[0], position[v] * scale + shift[1])


def loose_parts(data) -> list[list[int]]:
    """Face numbers of each separate piece of a mesh."""
    mesh = bmesh.new()
    mesh.from_mesh(data)
    remaining, parts = set(mesh.faces), []
    while remaining:
        first = min(remaining, key=lambda f: f.index)
        stack, part = [first], [first.index]
        remaining.discard(first)
        while stack:
            linked = {f for e in stack.pop().edges for f in e.link_faces} & remaining
            remaining -= linked
            stack += linked
            part += [f.index for f in linked]
        parts.append(part)
    mesh.free()
    return parts


def lightmap_uv(obj) -> None:
    data = obj.data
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


def material(name, color=(1, 1, 1), metallic=0.0, roughness=0.5, emission=(0, 0, 0), maps=(), opacity=1.0):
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
    shader.inputs["Alpha"].default_value = opacity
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


def load_image(name: str) -> bpy.types.Image:
    image = bpy.data.images.load(str(TEXTURES / f"{name}.png"))
    image.name = name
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
    """Save the .blend. The file of a locked item is never replaced, but a missing one can be rebuilt."""
    path = ROOT / metadata["source"]
    if metadata["locked"] and path.exists():
        raise SystemExit(f"{metadata['id']} is locked. Generated files may not replace it")
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile(compress=True)
