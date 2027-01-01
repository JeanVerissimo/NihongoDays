# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Building blocks shared by the build scripts of all kits."""
import home_materials as shared
import nd_build as build
from nd_paths import asset_name, load_metadata, script_args


def surface(obj, material, scale=1.0, grain=False, bevel=None, segments=2):
    """Bevel, material and UV0 for one piece. Pieces are joined afterwards."""
    if bevel is not None:
        build.soften(obj, bevel, segments)
    obj.data.materials.append(shared.get(material))
    build.project_uv(obj, scale, grain)
    return obj


def boards(parts, target, material="M_Trim_White", bevel=0.003, segments=1):
    wood = material.startswith("M_Wood_")
    return surface(build.boxes("Boards", parts, target), material, shared.WOOD_SCALE if wood else 1, wood,
                   bevel, segments)


def finish(pieces, name, pivot=(0, 0, 0)):
    obj = build.join(pieces, name, pivot)
    build.lightmap_uv(obj)
    return obj


def span(low, high):
    """Size and center of a box between two corners."""
    return tuple(b - a for a, b in zip(low, high)), tuple((a + b) / 2 for a, b in zip(low, high))


def colliders(name, parts, target):
    for number, part in enumerate(parts, 1):
        box = build.boxes(f"COL_{name}_box_{number:02}", [part], target)
        box.display_type, box.hide_render = "WIRE", True  # Otherwise it hides the asset.


def create(builders: dict, asset_id: str, metadata: dict):
    """Build one asset in a new file. Each builder takes the asset name and its collection."""
    build.new_file()
    name = asset_name(metadata)
    target = build.collection(f"SM_{name}")
    builders[asset_id](name, target)
    target.asset_mark()
    return target


def build_all(builders: dict) -> None:
    """Build and save the assets named on the command line, or all of them."""
    for asset_id in script_args() or builders:
        record = load_metadata(asset_id)
        create(builders, asset_id, record)
        build.save_source(record)
        print("BUILT", record["source"])
