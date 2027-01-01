"""Geometry, UV and material checks for one asset collection."""
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field

import bmesh
import bpy
import numpy as np

from nd_paths import validate

GRID = 0.45
MAX_TEXTURE_PX = 2048
DENSITY_RANGE = (460, 1130)  # 512 to 1024 px/m with 10% tolerance
LIGHTMAP_CHECK_PX = 512
ALLOWED_NODES = {"BSDF_PRINCIPLED", "OUTPUT_MATERIAL", "TEX_IMAGE", "NORMAL_MAP", "SEPARATE_COLOR", "INVERT"}


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    measured: dict = field(default_factory=dict)


def check_collection(target: bpy.types.Collection, name: str, interactive: bool, size_class: str) -> Report:
    report = Report()
    visible = re.compile(rf"SM_{name}(?:_([A-Z][A-Za-z0-9]*))?_LOD(\d)")
    collider = re.compile(rf"COL_{name}_(box|convex)_\d\d")
    lods, parts, colliders = defaultdict(list), defaultdict(set), []

    for obj in target.all_objects:
        mesh_match, collider_match = visible.fullmatch(obj.name), collider.fullmatch(obj.name)
        if obj.type != "MESH" or not (mesh_match or collider_match):
            report.errors.append(f"{obj.name}: unexpected object type or name")
            continue
        report.errors += check_transform(obj)
        if mesh_match:
            parts[mesh_match[1]].add(int(mesh_match[2]))
            lods[int(mesh_match[2])].append(obj)
            check_geometry(obj, report)
            check_surface(obj, report)
        else:
            colliders.append(obj.name)
            report.errors += check_collider(obj, collider_match[1])

    if 0 not in parts[None]:
        report.errors.append(f"missing main object SM_{name}_LOD0")
        return report
    levels = set(range(len(lods)))
    report.errors += [f"part '{part or 'main'}' must have every LOD from 0 to {len(lods) - 1}"
                      for part, found in parts.items() if found != levels]
    if len(parts) > 1 and not interactive:
        report.errors.append("decorative props must be one mesh")

    low, high = bounds(lods[0])
    size = [round(float(v), 4) for v in high - low]
    if size_class == "module":
        width = max(size[:2])
        if abs(width / GRID - round(width / GRID)) * GRID > 0.001:
            report.errors.append(f"module width {width} m is not a multiple of {GRID} m")

    shown = [o for objects in lods.values() for o in objects]
    materials = sorted({m.name for o in shown for m in o.data.materials if m})
    images = {i.name for m in materials for i in material_images(bpy.data.materials[m])}
    report.measured = {
        "dimensions_m": size,
        "triangles": [sum(triangle_count(o) for o in lods[level]) for level in sorted(lods)],
        "materials": materials,
        "textures": sorted(images),
        "colliders": sorted(colliders),
    }
    for material in materials:
        report.errors += check_material(bpy.data.materials[material])
    return report


def triangle_count(obj) -> int:
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


def bounds(objects) -> tuple[np.ndarray, np.ndarray]:
    points = np.array([o.matrix_world @ v.co for o in objects for v in o.data.vertices])
    return points.min(axis=0), points.max(axis=0)


def check_transform(obj) -> list[str]:
    errors = []
    if obj.parent:
        errors.append(f"{obj.name}: must not have a parent")
    if max(abs(a) for a in obj.rotation_euler) > 1e-6 or max(abs(s - 1) for s in obj.scale) > 1e-6:
        errors.append(f"{obj.name}: rotation and scale must be applied")
    if obj.modifiers:
        errors.append(f"{obj.name}: modifiers must be applied")
    return errors


def check_geometry(obj, report: Report) -> None:
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    if any(not v.link_faces for v in mesh.verts) or any(not e.link_faces for e in mesh.edges):
        report.errors.append(f"{obj.name}: loose vertices or edges")
    if any(f.calc_area() < 1e-9 for f in mesh.faces):
        report.errors.append(f"{obj.name}: faces with no area")
    faces = Counter(tuple(sorted(tuple(round(c, 4) for c in v.co) for v in f.verts)) for f in mesh.faces)
    if any(count > 1 for count in faces.values()):
        report.errors.append(f"{obj.name}: duplicate faces")
    if any(len(e.link_faces) == 2 and not e.is_contiguous for e in mesh.edges) or has_inverted_island(mesh):
        report.errors.append(f"{obj.name}: flipped normals")
    if any(len(e.link_faces) > 2 for e in mesh.edges):
        report.errors.append(f"{obj.name}: more than two faces share an edge")
    if any(e.is_boundary for e in mesh.edges):
        report.warnings.append(f"{obj.name}: has open edges, check that they are intended")
    mesh.free()


def has_inverted_island(mesh) -> bool:
    """True if any closed piece of the mesh is inside out."""
    remaining = set(mesh.faces)
    while remaining:
        stack, island = [remaining.pop()], []
        while stack:
            face = stack.pop()
            island.append(face)
            linked = {f for e in face.edges for f in e.link_faces} & remaining
            remaining -= linked
            stack += linked
        if any(e.is_boundary for f in island for e in f.edges):
            continue
        volume = 0.0
        for face in island:
            first, *rest = [v.co for v in face.verts]
            volume += sum(first.dot(a.cross(b)) for a, b in zip(rest, rest[1:]))
        if volume < 0:
            return True
    return False


def check_collider(obj, kind: str) -> list[str]:
    points = np.array([v.co for v in obj.data.vertices])
    low, high = points.min(axis=0), points.max(axis=0)
    if kind == "box":
        on_corner = np.all((np.abs(points - low) < 1e-4) | (np.abs(points - high) < 1e-4), axis=1)
        if len(points) != 8 or not on_corner.all():
            return [f"{obj.name}: is not an axis-aligned box"]
        return []
    if len(points) > 255:
        return [f"{obj.name}: convex colliders may have at most 255 vertices"]
    for face in obj.data.polygons:
        if ((points - np.array(face.center)) @ np.array(face.normal)).max() > 0.001:
            return [f"{obj.name}: is not convex, or its normals are flipped"]
    return []


def check_surface(obj, report: Report) -> None:
    data = obj.data
    if not data.materials or any(m is None for m in data.materials):
        report.errors.append(f"{obj.name}: every slot needs a material")
        return
    if [layer.name for layer in data.uv_layers] != ["UV0", "UV1"]:
        report.errors.append(f"{obj.name}: needs exactly two UV layers, UV0 then UV1")
        return
    data.calc_loop_triangles()
    loops = np.array([t.loops for t in data.loop_triangles])
    slots = np.array([t.material_index for t in data.loop_triangles])
    areas = np.array([t.area for t in data.loop_triangles])
    uv0, uv1 = (np.array([d.uv for d in layer.data])[loops] for layer in data.uv_layers)

    for slot, material in enumerate(data.materials):
        image = next((i for i in material_images(material) if i.name.endswith("_BaseColor")), None)
        used = slots == slot
        if image is None or not used.any():
            continue
        density = (triangle_areas(uv0[used]).sum() * image.size[0] * image.size[1] / areas[used].sum()) ** 0.5
        if not DENSITY_RANGE[0] <= density <= DENSITY_RANGE[1]:
            report.errors.append(f"{obj.name}: {material.name} has {density:.0f} px/m, expected 512 to 1024")

    if uv1.min() < -1e-4 or uv1.max() > 1.0001:
        report.errors.append(f"{obj.name}: UV1 leaves the 0 to 1 range")
    elif triangle_areas(uv1).min() < 1e-10:
        report.errors.append(f"{obj.name}: UV1 has faces with no area")
    elif overlap_ratio(uv1) > 0.001:
        report.errors.append(f"{obj.name}: UV1 faces overlap")


def triangle_areas(uv: np.ndarray) -> np.ndarray:
    a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    return np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2


def overlap_ratio(uv: np.ndarray, size: int = LIGHTMAP_CHECK_PX) -> float:
    """Share of covered pixels that more than one triangle covers."""
    hits = np.zeros((size, size), dtype=np.int32)
    for triangle in uv * size:
        low = np.clip(np.floor(triangle.min(axis=0)).astype(int), 0, size)
        high = np.clip(np.ceil(triangle.max(axis=0)).astype(int), 0, size)
        x, y = np.meshgrid(np.arange(low[0], high[0]) + 0.5, np.arange(low[1], high[1]) + 0.5)
        a, b, c = triangle
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        v = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / area
        w = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / area
        inside = (v > 1e-4) & (w > 1e-4) & (v + w < 1 - 1e-4)  # Shared edges do not count.
        hits[low[1]:high[1], low[0]:high[0]] += inside
    covered = (hits > 0).sum()
    return float((hits > 1).sum() / covered) if covered else 0.0


def material_images(material) -> list[bpy.types.Image]:
    return [n.image for n in material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]


def check_material(material) -> list[str]:
    errors = validate.check_names("material", [material.name], validate.MATERIAL_PATTERN)
    extra = {n.type for n in material.node_tree.nodes} - ALLOWED_NODES
    if extra:
        errors.append(f"{material.name}: bake these procedural nodes first: {', '.join(sorted(extra))}")
    for image in material_images(material):
        errors += validate.check_names("texture", [image.name], validate.TEXTURE_PATTERN)
        if any(side < 1 or side & (side - 1) or side > MAX_TEXTURE_PX for side in image.size):
            errors.append(f"{image.name}: sides must be powers of two, {MAX_TEXTURE_PX} px at most")
        if image.packed_files:
            errors.append(f"{image.name}: must not be packed into the .blend")
    return errors
