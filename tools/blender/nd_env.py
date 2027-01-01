# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""The environment template, and helpers that place library assets and anchors.

An environment file has these collections:
  Placed       linked library assets, one instance per object. Assets dragged in from the Asset Browser work too
  Anchors      arrows that point where a camera, character or player faces
  Lights       spotlights that belong to a placed asset, such as a lamp
  Preview      the sun and other helpers. Only the direction of the sun is exported
  SM_<Name>    optional geometry that exists only in this room
The room starts at the origin and grows along +X and +Y.
"""
import math

import bpy
from mathutils import Euler, Vector

import nd_build as build
from nd_paths import ROOT, asset_name, environment_name, load_metadata

EYE_HEIGHT = 1.55
ANCHOR_COLORS = {"CAM": (0.2, 0.5, 1, 1), "CHR": (1, 0.5, 0.1, 1), "INT": (0.2, 0.8, 0.3, 1),
                 "DLG": (0.9, 0.3, 0.8, 1), "EXT": (0.9, 0.1, 0.1, 1)}


def create(metadata: dict) -> bpy.types.Collection:
    """Start an environment file. Returns the collection for geometry that only this room has."""
    build.new_file()
    for name in ("Placed", "Anchors", "Lights", "Preview"):
        build.collection(name)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    bpy.data.collections["Preview"].objects.link(sun)
    sun.location = (*(s / 2 for s in metadata["size_m"][:2]), metadata["size_m"][2] + 1)
    shine((0.3, 0.3, -1))
    return build.collection(f"SM_{environment_name(metadata)}")


def shine(direction) -> None:
    """Point the sun along a direction."""
    sun = bpy.data.objects["Sun"]
    sun.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()


def linked(record: dict) -> bpy.types.Collection:
    """A collection with the linked meshes of a library asset, made once per file.

    It leaves out the colliders, which would hide the asset behind plain boxes.
    """
    path, name = ROOT / record["source"], f"SM_{asset_name(record)}"
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    with bpy.data.libraries.load(str(path), link=True) as (available, wanted):
        wanted.objects = [o for o in available.objects if o.startswith(f"{name}_") and o.endswith("_LOD0")]
    if not wanted.objects:
        raise SystemExit(f"{record['source']} has no mesh {name}_LOD0")
    result = bpy.data.collections.new(name)
    for obj in wanted.objects:
        result.objects.link(obj)
    return result


def posed(source: bpy.types.Collection, pose: dict) -> bpy.types.Collection:
    """A copy of an asset with other rotations for some moving parts. The meshes stay linked."""
    stem = source.name
    result = bpy.data.collections.new(f"{stem}_Posed")
    for part in source.objects:
        copy = bpy.data.objects.new(part.name, part.data)
        copy.location = part.location
        label = part.name.removeprefix(f"{stem}_").removesuffix("_LOD0")
        if label in pose:
            copy.rotation_euler = [math.radians(a) for a in pose[label]]
            copy["posed"] = True
        result.objects.link(copy)
    missing = pose.keys() - {o.name.removeprefix(f"{stem}_").removesuffix("_LOD0") for o in source.objects}
    if missing:
        raise SystemExit(f"{stem} has no moving part {sorted(missing)}")
    return result


def place(asset_id: str, position, turn: float = 0, tilt=(0, 0), on=None, pose=None, baked=True) -> bpy.types.Object:
    """Place an asset. turn and tilt are degrees around Z, and around X and Y.

    With on, the position and rotation are relative to another placed asset, which then carries this one.
    pose sets the rotation of moving parts in degrees, for example {"Door": (0, 0, 30)}.
    baked=False keeps the asset out of light baking. Models without backs need it, or they leave dark spots behind them.
    """
    source = linked(load_metadata(asset_id))
    stem = source.name.removeprefix("SM_")
    group = bpy.data.collections["Placed"]
    number = 1 + sum(o.name.rpartition("_")[0] == stem for o in group.objects)
    if pose:
        source = posed(source, pose)
    obj = bpy.data.objects.new(f"{stem}_{number:02}", None)
    obj.instance_type, obj.instance_collection = "COLLECTION", source
    obj.empty_display_size = 0.1
    if not baked:
        obj["light"] = "unbaked"
    obj.parent = on
    obj.location = position
    obj.rotation_euler = Euler([math.radians(a) for a in (*tilt, turn)])
    group.objects.link(obj)
    return obj


def anchor(kind: str, name: str, position, turn: float = 0, look_at=None, target=None) -> bpy.types.Object:
    """Add an anchor. It faces -Y at turn 0, like every asset, or toward the point look_at.

    target is the placed asset that an interaction belongs to.
    """
    group = bpy.data.collections["Anchors"]
    prefix = f"ANC_{kind}_{name}_"
    obj = bpy.data.objects.new(f"{prefix}{1 + sum(o.name.startswith(prefix) for o in group.objects):02}", arrow(kind))
    obj.location = position
    obj.rotation_euler = (Vector(look_at) - Vector(position)).to_track_quat("-Y", "Z").to_euler() if look_at \
        else (0, 0, math.radians(turn))
    obj.show_name = obj.show_in_front = True
    obj.color = ANCHOR_COLORS[kind]
    if target:
        obj["target"] = target
    group.objects.link(obj)
    return obj


def spotlight(name: str, position, direction, owner, color, watts: float, reach: float, angle: float) -> bpy.types.Object:
    """A light that belongs to a placed asset. Position and direction are relative to that asset."""
    light = bpy.data.lights.new(name, "SPOT")
    light.color, light.energy, light.spot_size = color, watts, math.radians(angle)
    light.use_custom_distance, light.cutoff_distance, light.use_shadow = True, reach, False
    obj = bpy.data.objects.new(name, light)
    obj.parent = owner
    obj.location = position
    obj.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    bpy.data.collections["Lights"].objects.link(obj)
    return obj


def arrow(kind: str) -> bpy.types.Mesh:
    """A flat arrow toward -Y, shared by all anchors of one type."""
    name = f"Anchor_{kind}"
    if name not in bpy.data.meshes:
        outline = [(-0.03, 0.1, 0), (-0.03, -0.1, 0), (-0.08, -0.1, 0), (0, -0.2, 0), (0.08, -0.1, 0), (0.03, -0.1, 0),
                   (0.03, 0.1, 0)]
        bpy.data.meshes.new(name).from_pydata(outline, [], [range(len(outline))])
    return bpy.data.meshes[name]
