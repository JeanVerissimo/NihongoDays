"""Check project metadata and Git storage against docs/production-standards.md.

Usage: python tools/validate/validate.py [metadata|storage|licenses]
       python tools/validate/validate.py asset         reads one asset record as JSON from standard input
       python tools/validate/validate.py environment   reads {"metadata": ..., "layout": ...} the same way
Needs Python 3.10 or newer and no extra packages. Exit code 1 means errors.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STANDARDS = json.loads(Path(__file__).with_name("standards.json").read_text(encoding="utf-8"))

ID_PATTERN = re.compile(r"nd\.([a-z]+)\.([a-z]+)\.([a-z0-9]+(?:_[a-z0-9]+)*)")
NAME = r"[A-Z][A-Za-z0-9]*"
MESH_PATTERN = re.compile(rf"SM_({NAME})")
MATERIAL_PATTERN = re.compile(rf"M_{NAME}(?:_{NAME})*")
TEXTURE_PATTERN = re.compile(rf"T_{NAME}_(?:BaseColor|Normal|Mask|Emission)")
ANCHOR_PATTERN = re.compile(rf"ANC_([A-Z]{{3}})_{NAME}_\d\d")
FOLDERS = {"assets": ("arch", "prop"), "environments": ("env",), "characters": ("char",)}
STATUSES = ("draft", "validated", "approved")

COMMON = {"id": str, "version": int, "source": str, "export": str, "provenance": dict,
          "status": str, "locked": bool, "approval": (dict, type(None))}
FIELDS = {
    "assets": {**COMMON, "category": str, "interactive": bool, "size_class": str, "dimensions_m": list,
               "triangles": list, "materials": list, "textures": list, "colliders": list, "dependencies": list},
    "environments": {**COMMON, "size_m": list, "dependencies": list, "measured": (dict, type(None))},
    "characters": {**COMMON, "vroid_source": str, "height_m": (int, float), "triangles": int,
                   "materials": list, "max_texture_px": int, "expressions": list, "dependencies": list},
}
LAYOUT = {"format": int, "id": str, "name": str, "size_m": list, "sun": list, "unique": str,
          "assets": list, "anchors": list, "lights": list}
ANCHOR = {"name": str, "target": str, "position": list, "rotation": list}
PLACED = {"name": str, "id": str, "model": str, "light": str, "position": list, "rotation": list, "scale": list,
          "parts": list}
PART = {"name": str, "position": list, "rotation": list}
LIGHT = {"name": str, "target": str, "position": list, "direction": list, "color": list,
         "intensity": (int, float), "range": (int, float), "angle": (int, float)}


def is_type(value, expected) -> bool:
    """isinstance, but true/false never counts as a number."""
    if isinstance(value, bool):
        return expected is bool
    return isinstance(value, expected)


def check_fields(data: dict, expected: dict) -> list[str]:
    errors = [f"missing field '{key}'" for key in expected if key not in data]
    errors += [f"unknown field '{key}'" for key in data if key not in expected]
    errors += [f"field '{key}' has the wrong type" for key, kind in expected.items()
               if key in data and not is_type(data[key], kind)]
    return errors


def check_numbers(name: str, values: list, count: int | None, kind=(int, float)) -> list[str]:
    if (count is not None and len(values) != count) or not values \
            or not all(is_type(v, kind) and v > 0 for v in values):
        return [f"{name} must be {count or 'one or more'} positive numbers"]
    return []


def check_names(label: str, values: list, pattern: re.Pattern) -> list[str]:
    return [f"bad {label} name '{v}'" for v in values if not isinstance(v, str) or not pattern.fullmatch(v)]


def over(label: str, value, limit) -> list[str]:
    return [f"{label} {value} is over the budget of {limit}"] if value > limit else []


def check_asset(data: dict) -> list[str]:
    errors = []
    if data["category"] not in STANDARDS["asset_categories"]:
        errors.append(f"unknown category '{data['category']}'")
    errors += check_numbers("dimensions_m", data["dimensions_m"], 3)

    budget = STANDARDS["triangle_budgets"].get(data["size_class"])
    bad_triangles = check_numbers("triangles", data["triangles"], None, int)
    errors += bad_triangles
    if budget is None:
        errors.append(f"unknown size_class '{data['size_class']}'")
    elif not bad_triangles:
        errors += over("LOD0 triangles", data["triangles"][0], budget)
    if not bad_triangles and any(b >= a for a, b in zip(data["triangles"], data["triangles"][1:])):
        errors.append("each LOD must have fewer triangles than the one before")

    mesh = MESH_PATTERN.fullmatch(Path(data["export"]).stem)
    if not mesh:
        errors.append("export file must be named SM_<Name>.fbx")
    else:
        errors += check_names("collider", data["colliders"],
                              re.compile(rf"COL_{mesh[1]}_(?:box|convex)_\d\d"))
    errors += check_names("material", data["materials"], MATERIAL_PATTERN)
    errors += check_names("texture", data["textures"], TEXTURE_PATTERN)
    return errors


def check_environment(data: dict) -> list[str]:
    errors = check_numbers("size_m", data["size_m"], 3)
    budgets = STANDARDS["environment_budgets"]
    if data["measured"] is None:
        if data["status"] != "draft":
            errors.append("measured performance is required once validated")
    else:
        bad = check_fields(data["measured"], {key: (int, float) for key in budgets})
        errors += [f"measured: {e}" for e in bad]
        if not bad:
            for key, limit in budgets.items():
                errors += over(key, data["measured"][key], limit)
    return errors


def check_layout(layout: dict, environment: dict, assets: dict[str, dict]) -> list[str]:
    """Check a layout against its environment and the asset records. Positions use Unity axes."""
    errors = check_fields(layout, LAYOUT)
    if not errors:
        entries = [(e, kind) for group, kind in (("assets", PLACED), ("anchors", ANCHOR), ("lights", LIGHT))
                   for e in layout[group]]
        entries += [(p, PART) for a in layout["assets"] if isinstance(a.get("parts"), list) for p in a["parts"]]
        for entry, fields in entries:
            errors += [f"layout entry {entry.get('name')}: {e}" for e in check_fields(entry, fields)]
    if errors:
        return errors
    if layout["id"] != environment["id"] or layout["size_m"] != environment["size_m"]:
        errors.append("the layout belongs to another environment or size. Export it again")
    if sorted({a["id"] for a in layout["assets"]}) != sorted(environment["dependencies"]):
        errors.append("dependencies do not match the layout. Export it again")
    names = [e["name"] for e in layout["assets"] + layout["anchors"] + layout["lights"]]
    errors += [f"duplicate name '{n}' in the layout" for n in sorted({n for n in names if names.count(n) > 1})]

    width, depth, height = environment["size_m"]
    for entry in layout["assets"] + layout["anchors"]:
        x, y, z = entry["position"]
        if not (-0.01 <= -x <= width + 0.01 and -0.01 <= y <= height + 0.01 and -0.01 <= -z <= depth + 0.01):
            errors.append(f"{entry['name']} is outside the room")
    for entry in layout["assets"]:
        errors += check_placed(entry, assets.get(entry["id"]))
    placed = {a["name"] for a in layout["assets"]}
    errors += [f"{e['name']}: a light needs a placed asset as its owner" for e in layout["lights"] if e["target"] not in placed]
    return errors + check_anchors(layout, assets)


def check_placed(entry: dict, record: dict | None) -> list[str]:
    name = entry["name"]
    if record is None:
        return [f"{name}: unknown asset ID '{entry['id']}'"]
    errors = []
    if f"unity/AssetLab/{entry['model']}" != record["export"]:
        errors.append(f"{name}: the model path changed. Export the layout again")
    if not re.fullmatch(rf"{Path(record['export']).stem.removeprefix('SM_')}_\d\d", name):
        errors.append(f"{name}: the name must be the asset name plus a two-digit number")
    if min(entry["scale"]) <= 0:
        errors.append(f"{name}: must not be mirrored")
    if entry["parts"] and not record["interactive"]:
        errors.append(f"{name}: only interactive assets have moving parts")
    if record["size_class"] == "module":
        grid, (x, _, z) = STANDARDS["module_grid_m"], entry["position"]
        turn = [abs(v) for v in entry["rotation"]]
        straight = turn[0] == turn[2] == 0 and min(abs(turn[1] - t) for t in (0, 0.5 ** 0.5, 1)) < 1e-5
        if not straight or any(abs(v / grid - round(v / grid)) * grid > 0.001 for v in (x, z)):
            errors.append(f"{name}: modules must sit on the {grid} m grid, in steps of 90 degrees")
    return errors


def check_anchors(layout: dict, assets: dict[str, dict]) -> list[str]:
    errors, found = [], set()
    placed = {a["name"]: a["id"] for a in layout["assets"]}
    for anchor in layout["anchors"]:
        match = ANCHOR_PATTERN.fullmatch(anchor["name"])
        if not match or match[1] not in STANDARDS["anchor_types"]:
            errors.append(f"bad anchor name '{anchor['name']}'")
            continue
        found.add(match[1])
        target = assets.get(placed.get(anchor["target"], ""))
        if match[1] == "INT" and not (target and target["interactive"]):
            errors.append(f"{anchor['name']}: needs an interactive asset as its target")
        elif anchor["target"] and target is None:
            errors.append(f"{anchor['name']}: unknown target '{anchor['target']}'")
    return errors + [f"missing anchor of type {t}" for t in STANDARDS["required_anchors"] if t not in found]


def check_character(data: dict) -> list[str]:
    budgets = STANDARDS["character_budgets"]
    errors = over("triangles", data["triangles"], budgets["triangles"])
    errors += over("material count", len(data["materials"]), budgets["materials"])
    errors += over("texture size", data["max_texture_px"], budgets["texture_px"])
    errors += [f"missing expression '{e}'" for e in STANDARDS["expressions"] if e not in data["expressions"]]
    if not 1.0 <= data["height_m"] <= 2.2:
        errors.append("height_m must be between 1.0 and 2.2")
    errors += [f"characters must not depend on environments ({d})" for d in data["dependencies"]
               if str(d).startswith("nd.env.")]
    return errors


CHECKS = {"assets": check_asset, "environments": check_environment, "characters": check_character}


def check_provenance(data: dict, register: set[str]) -> list[str]:
    provenance = data["provenance"]
    errors = [f"provenance: {e}" for e in check_fields(
        provenance, {"creator": str, "ai_assisted": bool, "third_party": list})]
    if not errors:
        errors = [f"third-party item '{item}' is not in licenses/third-party-register.md"
                  for item in provenance["third_party"] if item not in register]
    return errors


def check_status(data: dict, root: Path) -> list[str]:
    errors = []
    if data["status"] not in STATUSES:
        errors.append(f"unknown status '{data['status']}'")
    elif data["status"] != "draft":
        paths = [data[key] for key in ("source", "export", "vroid_source") if key in data]
        errors += [f"file not found: {p}" for p in paths if not (root / p).is_file()]
    if data["status"] == "approved":
        if not data["locked"]:
            errors.append("approved items must be locked")
        if data["approval"] is None:
            errors.append("approved items need an approval record")
    if data["approval"] is not None:
        errors += [f"approval: {e}" for e in check_fields(data["approval"], {"gate": str, "date": str})]
    return errors


def register_items(root: Path) -> set[str]:
    """First column of the third-party register table."""
    items = set()
    for line in (root / "licenses/third-party-register.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            items.add(line.split("|")[1].strip())
    return items - {"Item", "---", ""}


def check_metadata(root: Path) -> list[str]:
    errors, entries, owners = [], [], {}
    register = register_items(root)
    for folder in FOLDERS:
        for path in sorted((root / "metadata" / folder).glob("*.json")):
            where = path.relative_to(root).as_posix()
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except ValueError as error:
                errors.append(f"{where}: invalid JSON ({error})")
                continue
            if not isinstance(data, dict):
                errors.append(f"{where}: must contain a JSON object")
                continue
            found = check_fields(data, FIELDS[folder])
            if not found:  # Deeper checks need every field present with the right type.
                found += check_id(data["id"], folder, path.stem)
                if data["version"] < 1:
                    found.append("version must be 1 or higher")
                found += CHECKS[folder](data) + check_provenance(data, register) + check_status(data, root)
                entries.append((where, data))
                if data["id"] in owners:
                    found.append(f"duplicate id, also used by {owners[data['id']]}")
                owners.setdefault(data["id"], where)
            errors += [f"{where}: {message}" for message in found]
    records = {data["id"]: data for _, data in entries}
    for where, data in entries:
        errors += [f"{where}: unknown dependency '{d}'" for d in data["dependencies"] if d not in owners]
        if data["id"].startswith("nd.env."):
            errors += [f"{where}: {message}" for message in check_built_environment(data, records, root)]
    return errors


def check_built_environment(data: dict, records: dict[str, dict], root: Path) -> list[str]:
    """A finished room needs finished assets, and its layout must fit the records."""
    rank = {status: number for number, status in enumerate(STATUSES)}
    errors = [f"depends on '{d}', which is only {records[d]['status']}" for d in data["dependencies"]
              if d in records and rank.get(records[d]["status"], 0) < rank.get(data["status"], 0)]
    path = root / data["export"]
    if path.is_file():
        try:
            layout = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            return errors + [f"invalid layout ({error})"]
        errors += check_layout(layout, data, records)
    return errors


def asset_records(root: Path) -> dict[str, dict]:
    records = (json.loads(p.read_text(encoding="utf-8")) for p in (root / "metadata/assets").glob("*.json"))
    return {r["id"]: r for r in records}


def check_one_environment(data: dict, root: Path) -> list[str]:
    metadata = data["metadata"]
    return check_fields(metadata, FIELDS["environments"]) or check_environment(metadata) \
        + check_layout(data["layout"], metadata, asset_records(root))


def check_id(identifier: str, folder: str, stem: str) -> list[str]:
    match = ID_PATTERN.fullmatch(identifier)
    if not match or match[1] not in FOLDERS[folder]:
        return [f"bad id '{identifier}'"]
    errors = []
    if match[2] not in STANDARDS["areas"][match[1]]:
        errors.append(f"unknown area '{match[2]}'")
    if stem != identifier:
        errors.append("file name must be the id plus .json")
    return errors


def storage_errors(tracked: dict[str, int]) -> list[str]:
    """tracked maps each path in Git to its size in bytes."""
    limits = STANDARDS["storage"]
    errors = []
    for path, size in tracked.items():
        if Path(path).suffix.lower() in limits["local_only"]:
            errors.append(f"{path} is binary art and must stay local, outside Git")
        elif size > limits["git_file_max_mb"] * 1e6:
            errors.append(f"{path} is over {limits['git_file_max_mb']} MB")
    return errors


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout


def check_storage(root: Path) -> list[str]:
    listing = git(root, "ls-files", "-z", "--format=%(objectsize)%x09%(path)")
    entries = [line.split("\t", 1) for line in listing.split("\0") if line]
    return storage_errors({path: int(size) for size, path in entries if size != "-"})


def check_licenses(root: Path) -> list[str]:
    """Blender scripts are GPL and live in tools/blender. Everything else is proprietary."""
    errors = []
    private = "|".join(path.stem for path in (root / "tools/validate").glob("*.py"))
    for path in sorted((root / "tools").rglob("*.py")):
        where, text = path.relative_to(root).as_posix(), path.read_text(encoding="utf-8")
        imports = re.findall(r"^\s*(?:import|from)\s+(\w+)", text, re.M)
        if where.startswith("tools/blender/"):
            if "# SPDX-License-Identifier: GPL-3.0-or-later" not in text.splitlines()[:3]:
                errors.append(f"{where}: missing the GPL license header")
            errors += [f"{where}: GPL script must not import proprietary module '{name}'"
                       for name in imports if re.fullmatch(private, name)]
        elif {"bpy", "bmesh", "mathutils"} & set(imports):
            errors.append(f"{where}: scripts that use Blender's Python API belong in tools/blender")
    return errors


def check_one_asset(data: dict, root: Path) -> list[str]:
    return check_fields(data, FIELDS["assets"]) or check_asset(data) + check_provenance(data, register_items(root))


def main(argv: list[str]) -> int:
    which = argv[0] if argv else "all"
    checks = {"metadata": check_metadata, "storage": check_storage, "licenses": check_licenses}
    if which == "asset":
        errors = check_one_asset(json.loads(sys.stdin.buffer.read()), ROOT)
    elif which == "environment":
        errors = check_one_environment(json.loads(sys.stdin.buffer.read()), ROOT)
    elif which == "all":
        errors = [error for check in checks.values() for error in check(ROOT)]
    elif which in checks:
        errors = checks[which](ROOT)
    else:
        print(__doc__)
        return 2
    for message in errors:
        print(f"ERROR {message}")
    print(f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
