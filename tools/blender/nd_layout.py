# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write the layout of an environment for Unity. All numbers in the layout use Unity axes."""
import json
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

import nd_checks
from nd_export import shared_materials, write_fbx
from nd_paths import MATERIALS, ROOT, asset_name, environment_errors, environment_name, metadata_path, write_json

# A Blender position (x, y, z) becomes (-x, z, -y) in Unity.
TO_UNITY = Matrix(((-1, 0, 0), (0, 0, 1), (0, -1, 0)))
SHELL = ("wall_", "floor_", "ceiling_")
LIGHTMAP_SIZE = 0.5  # Meters. Smaller props look better with light probes.


def numbers(values) -> list[float]:
    """Rounded, and without negative zero, so that the same room always gives the same file."""
    return [round(v, 6) + 0.0 for v in values]


def unity_point(point) -> list[float]:
    return numbers(TO_UNITY @ Vector(point))


def unity_rotation(rotation: Matrix) -> list[float]:
    """Quaternion as x, y, z, w. Of the two equal forms, always the same one."""
    w, x, y, z = (TO_UNITY @ rotation @ TO_UNITY.transposed()).to_quaternion()
    values = numbers((x, y, z, w))
    first = next(v for v in reversed(values) if v)
    return values if first > 0 else numbers(-v for v in values)


def library() -> dict[Path, dict]:
    """Asset records by the .blend file that holds them."""
    records = [json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "metadata/assets").glob("*.json")]
    return {(ROOT / r["source"]).resolve(): r for r in records}


def light_mode(record: dict) -> str:
    """shell modules are merged, large still objects get a lightmap, and the rest use light probes.

    A room can mark an object as unbaked. It uses light probes too, but baking ignores it.
    """
    if record["id"].startswith("nd.arch."):
        return "shell" if record["id"].rsplit(".", 1)[1].startswith(SHELL) else "probe"
    return "lightmap" if not record["interactive"] and max(record["dimensions_m"]) >= LIGHTMAP_SIZE else "probe"


def part_name(part) -> str:
    """The name in the library. Copies of posed parts may have a number at the end."""
    return part.name if part.library else part.data.name


def find_record(obj, records: dict) -> tuple[dict | None, str]:
    """The library record of a placed object, or what is wrong with it."""
    source = obj.instance_collection
    # Either the whole collection is linked, or a local one holds the linked meshes.
    linked = {source.library} if source and source.library else \
        {o.library or (o.data and o.data.library) for o in source.all_objects} if source else {None}
    if obj.type != "EMPTY" or len(linked) != 1 or None in linked:
        return None, "is not a linked library asset"
    path = linked.pop().filepath
    file = Path(bpy.path.abspath(path)).resolve()
    if not file.is_file():
        return None, f"linked file not found: {path}"
    if not path.startswith("//"):
        return None, f"link must be relative: {path}"
    record = records.get(file)
    if record is None or f"SM_{asset_name(record)}_LOD0" not in {part_name(o) for o in source.all_objects}:
        return None, f"no asset ID for {source.name} in {path}"
    return record, ""


def read_placed(records: dict) -> tuple[list[dict], list[dict], list[str]]:
    """Layout entries, corner points for the comparison with Unity, and errors."""
    entries, parts, errors = [], [], []
    for obj in sorted(bpy.data.collections["Placed"].all_objects, key=lambda o: o.name):
        record, problem = find_record(obj, records)
        if problem:
            errors.append(f"{obj.name}: {problem}")
            continue
        position, rotation, scale = obj.matrix_world.decompose()
        whole = Matrix.LocRotScale(position, rotation, scale)
        if max(abs(a - b) for r, s in zip(whole, obj.matrix_world) for a, b in zip(r, s)) > 1e-4:
            errors.append(f"{obj.name}: is skewed by the scale of its parent")
        entries.append({
            "name": obj.name, "id": record["id"], "model": record["export"].removeprefix("unity/AssetLab/"),
            "light": obj.get("light") or light_mode(record), "position": unity_point(position),
            "rotation": unity_rotation(rotation.to_matrix()), "scale": numbers((scale.x, scale.z, scale.y)),
            "parts": [{"name": part_name(p), "position": unity_point(p.location),
                       "rotation": unity_rotation(p.matrix_basis.to_3x3())}
                      for p in sorted(obj.instance_collection.all_objects, key=part_name) if p.get("posed")]})
        for part in sorted(obj.instance_collection.all_objects, key=part_name):
            if part_name(part).endswith("_LOD0"):
                # Library objects have no parents, so their own transform is enough.
                matrix = obj.matrix_world @ part.matrix_basis
                corners = [unity_point(matrix @ Vector(c)) for c in part.bound_box]
                parts.append({"name": f"{obj.name}/{part_name(part)}", "corners": [v for c in corners for v in c]})
    return entries, parts, errors


def read_anchors() -> list[dict]:
    result = []
    for obj in sorted(bpy.data.collections["Anchors"].all_objects, key=lambda o: o.name):
        position, rotation, _ = obj.matrix_world.decompose()
        target = obj.get("target")
        result.append({"name": obj.name, "target": target.name if target else "", "position": unity_point(position),
                       "rotation": unity_rotation(rotation.to_matrix())})
    return result


def read_lights() -> list[dict]:
    result = []
    for obj in sorted(bpy.data.collections["Lights"].all_objects, key=lambda o: o.name):
        light, matrix = obj.data, obj.matrix_world
        result.append({
            "name": obj.name, "target": obj.parent.name if obj.parent else "", "position": unity_point(matrix.translation),
            "direction": unity_point((matrix.to_3x3() @ Vector((0, 0, -1))).normalized()), "color": numbers(light.color),
            # Blender uses watts in all directions, Unity the brightness of a white surface at 1 m.
            "intensity": round(light.energy / (4 * math.pi ** 2), 4), "range": round(light.cutoff_distance, 4),
            "angle": round(math.degrees(light.spot_size), 2)})
    return result


def layout_text(layout: dict) -> str:
    """JSON with one line per object, which keeps changes easy to read in Git."""
    lines = []
    for key, value in layout.items():
        if value and isinstance(value, list) and isinstance(value[0], dict):
            rows = ",\n".join("    " + json.dumps(row) for row in value)
            lines.append(f'  "{key}": [\n{rows}\n  ]')
        else:
            lines.append(f'  "{key}": {json.dumps(value)}')
    return "{\n" + ",\n".join(lines) + "\n}\n"


def export_environment(metadata: dict, update_materials: bool = False) -> list[str]:
    """Check and export the open environment. Returns warnings and writes nothing if a check fails."""
    missing = [c for c in ("Placed", "Anchors", "Lights", "Preview") if c not in bpy.data.collections]
    if missing or "Sun" not in bpy.data.objects:
        raise SystemExit("ERROR this file does not follow the environment template")
    bpy.context.view_layer.update()
    name, export = environment_name(metadata), Path(metadata["export"])
    entries, parts, errors = read_placed(library())
    unique, descriptions, warnings = bpy.data.collections.get(f"SM_{name}"), {}, []
    if unique and unique.all_objects:
        report = nd_checks.check_collection(unique, name, True, "large")
        descriptions, different = shared_materials(report.measured.get("materials", []), update_materials)
        errors += report.errors + different
        warnings = report.warnings
    layout = {
        "format": 2, "id": metadata["id"], "name": name, "size_m": metadata["size_m"],
        "sun": unity_point(bpy.data.objects["Sun"].matrix_world.to_3x3() @ Vector((0, 0, -1))),
        "unique": (export.parent / f"SM_{name}.fbx").as_posix().removeprefix("unity/AssetLab/") if descriptions else "",
        "assets": entries, "anchors": read_anchors(), "lights": read_lights()}
    updated = {**metadata, "dependencies": sorted({e["id"] for e in entries})}
    if not errors:
        errors = environment_errors(updated, layout)
    if errors:
        raise SystemExit("\n".join(f"ERROR {e}" for e in errors))

    path, text = ROOT / export, layout_text(layout)
    if not path.is_file() or path.read_text(encoding="utf-8") != text:
        updated["measured"] = None  # Old measurements belong to the old layout.
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    if descriptions:
        write_fbx(unique, path.parent / f"SM_{name}.fbx")
        for material, description in descriptions.items():
            write_json(MATERIALS / f"{material}.ndmat", description)
    write_json(metadata_path(metadata["id"]), updated)
    write_json(ROOT / "renders" / metadata["id"] / "blender.json", {"parts": parts})
    return warnings
