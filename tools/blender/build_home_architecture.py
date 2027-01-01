# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the home walls, floor, ceiling, door and window. Paint the textures first with home_materials.py.

blender --background --python-exit-code 1 --python tools/blender/build_home_architecture.py [-- <id> ...]

Every wall module starts at a grid corner: x runs along the wall, the room side is at y = 0 and faces -Y.
The door and the window share the pivot of their wall module, so all three use the same position.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import home_materials as shared  # noqa: E402
import nd_build as build  # noqa: E402
from nd_paths import asset_name, load_metadata, script_args  # noqa: E402

HEIGHT, THICKNESS = 2.4, 0.1
DOOR = (0.45, 1.35, 0.0, 2.0)  # Opening: left, right, bottom, top
WINDOW = (0.30, 1.50, 0.95, 2.05)
CASING = 0.06

SKIRTING = [(0, 0), (-0.012, 0), (-0.012, 0.072), (-0.006, 0.08), (0, 0.08)]
CORNICE = [(0, HEIGHT - 0.035), (-0.014, HEIGHT - 0.035), (-0.02, HEIGHT - 0.028), (-0.02, HEIGHT), (0, HEIGHT)]


def surface(obj, material, scale=1.0, grain=False, bevel=None, segments=2):
    """Bevel, material and UV0 for one piece. Pieces are joined afterwards."""
    if bevel is not None:
        build.soften(obj, bevel, segments)
    obj.data.materials.append(shared.get(material))
    build.project_uv(obj, scale, grain)
    return obj


def boards(parts, target, material="M_Trim_White", bevel=0.003, segments=1):
    wood = material == "M_Wood_Light"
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
        build.boxes(f"COL_{name}_box_{number:02}", [part], target)


def wall(name, target, width, opening=None):
    xs, zs, holes, skirting = [0, width], [0, HEIGHT], [], [(0, width)]
    blocks = [((0, 0, 0), (width, THICKNESS, HEIGHT))]
    if opening:
        left, right, bottom, top = opening
        xs = [0, left, right, width]
        zs = [0, bottom, top, HEIGHT] if bottom else [0, top, HEIGHT]
        holes = [(1, 1 if bottom else 0)]
        blocks = [((0, 0, 0), (left, THICKNESS, HEIGHT)), ((right, 0, 0), (width, THICKNESS, HEIGHT)),
                  ((left, 0, top), (right, THICKNESS, HEIGHT))]
        if bottom:
            blocks.append(((left, 0, 0), (right, THICKNESS, bottom)))
        else:  # The skirting ends under the door casing.
            skirting = [(0, left - CASING + 0.01), (right + CASING - 0.01, width)]
    pieces = [surface(build.wall("Wall", xs, zs, holes, THICKNESS, target), "M_Wall_Cream", shared.PAINT_SCALE)]
    pieces += [surface(build.prism("Skirting", SKIRTING, *ends, target), "M_Trim_White") for ends in skirting]
    pieces.append(surface(build.prism("Cornice", CORNICE, 0, width, target), "M_Trim_White"))
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span(*b) for b in blocks], target)


def wall_corner(name, target):
    """Closes the gap behind two walls that meet. The pivot is the inner corner of the room."""
    block = span((-THICKNESS, 0, 0), (0, THICKNESS, HEIGHT))
    finish([surface(build.boxes("Post", [block], target), "M_Wall_Cream", shared.PAINT_SCALE)], f"SM_{name}_LOD0")
    colliders(name, [block], target)


def slab(name, target, depth, material, scale, low):
    """Floor tops and ceiling undersides are at z = 0."""
    block = span((0, 0, low), (1.8, depth, low + THICKNESS))
    finish([surface(build.boxes("Slab", [block], target), material, scale)], f"SM_{name}_LOD0")
    colliders(name, [block], target)


def casing(opening, y_low, y_high, target, floor=False, **options):
    """Boards around an opening, flush with its edges."""
    left, right, bottom, top = opening
    parts = [span((left - CASING, y_low, bottom), (left, y_high, top)),
             span((right, y_low, bottom), (right + CASING, y_high, top)),
             span((left - CASING, y_low, top), (right + CASING, y_high, top + CASING))]
    if not floor:
        parts.append(span((left - CASING, y_low, bottom - CASING), (right + CASING, y_high, bottom)))
    return boards(parts, target, **options)


def door(name, target):
    left, right, _, top = DOOR
    jamb, gap, thick = 0.035, 0.003, 0.036
    lining = [span((left, 0, 0), (left + jamb, THICKNESS, top - jamb)),
              span((right - jamb, 0, 0), (right, THICKNESS, top - jamb)),
              span((left, 0, top - jamb), (right, THICKNESS, top))]
    stop = (thick + 0.004, thick + 0.016)
    stops = [span((left + jamb, stop[0], 0), (left + jamb + 0.01, stop[1], top - jamb)),
             span((right - jamb - 0.01, stop[0], 0), (right - jamb, stop[1], top - jamb)),
             span((left + jamb + 0.01, stop[0], top - jamb - 0.01), (right - jamb - 0.01, stop[1], top - jamb))]
    hinge = (left + jamb + gap, 0, 0)
    knuckles = [surface(build.lathe("Hinge", [(0.006, 0), (0.006, 0.08)], target, (hinge[0], -0.006, z)),
                        "M_Metal_Satin", bevel=0) for z in (0.2, 1.66)]
    # The floor modules stop at the wall, so a board covers the doorway.
    threshold = boards([span((left + jamb, 0, -0.02), (right - jamb, THICKNESS, 0.004))], target, "M_Wood_Light")
    frame = [boards(lining + stops, target), threshold, casing(DOOR, -0.015, 0, target, floor=True),
             casing(DOOR, THICKNESS, THICKNESS + 0.015, target, floor=True), *knuckles]
    finish(frame, f"SM_{name}_LOD0")

    x0, x1, z0, z1 = hinge[0], right - jamb - gap, 0.008, top - jamb - gap
    stile, recess = 0.105, 0.009
    rails = [(z0, 0.17), (0.90, 1.02), (z1 - stile, z1)]
    wood = [span((x0, 0, z0), (x0 + stile, thick, z1)), span((x1 - stile, 0, z0), (x1, thick, z1))]
    wood += [span((x0 + stile, 0, a), (x1 - stile, thick, b)) for a, b in rails]
    wood += [span((x0 + stile - 0.005, recess, a - 0.005), (x1 - stile + 0.005, thick - recess, b + 0.005))
             for (_, a), (b, _) in zip(rails, rails[1:])]
    spindle = (x1 - 0.055, 0.96)
    handles = []
    for side, face in ((-1, 0.0), (1, thick)):
        middle = face + side * 0.045
        handles.append(surface(build.lathe("Rose", [(0.026, 0), (0.026, 0.006), (0.022, 0.009), (0.009, 0.010),
                                                    (0.009, 0.045)], target, (spindle[0], face, spindle[1]),
                                           (0, side, 0), 20), "M_Metal_Satin", bevel=0))
        handles.append(boards([((0.125, 0.014, 0.020), (spindle[0] - 0.050, middle, spindle[1]))], target,
                              "M_Metal_Satin", 0.006, 2))
    finish([boards(wood, target, "M_Wood_Light", 0.004, 2), *handles], f"SM_{name}_Leaf_LOD0", hinge)
    colliders(name, [span((x0, 0, z0), (x1, thick, z1)), span((left, 0, 0), (left + jamb, THICKNESS, top)),
                     span((right - jamb, 0, 0), (right, THICKNESS, top))], target)


def window(name, target):
    left, right, bottom, top = WINDOW
    edge, middle = 0.03, (left + right) / 2
    lining = [span((left, 0, bottom), (left + edge, THICKNESS, top)),
              span((right - edge, 0, bottom), (right, THICKNESS, top)),
              span((left + edge, 0, bottom), (right - edge, THICKNESS, bottom + edge)),
              span((left + edge, 0, top - edge), (right - edge, THICKNESS, top))]
    # Raised rails that guide the two sashes.
    guides = [span((left + edge, y, bottom + edge), (right - edge, y + 0.005, bottom + edge + 0.008))
              for y in (0.030, 0.062)]
    sill = [span((left - CASING - 0.02, -0.055, bottom - 0.025), (right + CASING + 0.02, 0, bottom))]
    sides = casing((left, right, bottom, top), -0.015, 0, target, floor=True)
    finish([boards(lining, target), boards(guides, target, bevel=0.001), sides, boards(sill, target, bevel=0.006, segments=2)], f"SM_{name}_LOD0")

    stile, depth, overlap = 0.042, 0.024, 0.021
    low, high = bottom + edge + 0.009, top - edge - 0.002
    sashes = {"SashRight": (middle - overlap, right - edge - 0.001, 0.0375),
              "SashLeft": (left + edge + 0.001, middle + overlap, 0.0675)}
    for part, (x0, x1, y) in sashes.items():
        frame = [span((x0, y, low), (x0 + stile, y + depth, high)), span((x1 - stile, y, low), (x1, y + depth, high)),
                 span((x0 + stile, y, low), (x1 - stile, y + depth, low + 0.055)),
                 span((x0 + stile, y, high - stile), (x1 - stile, y + depth, high))]
        glass = surface(build.boxes("Glass", [span((x0 + stile, y + 0.010, low + 0.055),
                                                   (x1 - stile, y + 0.014, high - stile))], target), "M_Glass_Clear")
        pieces = [boards(frame, target), glass]
        if part == "SashRight":  # The crescent lock sits where the sashes meet.
            pieces.append(boards([((0.022, 0.012, 0.060), (x0 + stile / 2, y - 0.006, (low + high) / 2)),
                                  ((0.012, 0.014, 0.040), (x0 + stile / 2, y - 0.018, (low + high) / 2 + 0.018))],
                                 target, "M_Metal_Satin", 0.003))
        finish(pieces, f"SM_{name}_{part}_LOD0", ((x0 + x1) / 2, y, low))
    colliders(name, [span((left, 0.03, bottom), (right, 0.095, top))], target)


BUILDERS = {
    "nd.arch.home.wall_solid_090": lambda n, t: wall(n, t, 0.9),
    "nd.arch.home.wall_solid_180": lambda n, t: wall(n, t, 1.8),
    "nd.arch.home.wall_door_180": lambda n, t: wall(n, t, 1.8, DOOR),
    "nd.arch.home.wall_window_180": lambda n, t: wall(n, t, 1.8, WINDOW),
    "nd.arch.home.wall_corner": wall_corner,
    "nd.arch.home.floor_wood_180": lambda n, t: slab(n, t, 1.8, "M_Floor_Oak", shared.FLOOR_SCALE, -THICKNESS),
    "nd.arch.home.floor_wood_090": lambda n, t: slab(n, t, 0.9, "M_Floor_Oak", shared.FLOOR_SCALE, -THICKNESS),
    "nd.arch.home.ceiling_plain_180": lambda n, t: slab(n, t, 1.8, "M_Wall_Cream", shared.PAINT_SCALE, 0),
    "nd.arch.home.ceiling_plain_090": lambda n, t: slab(n, t, 0.9, "M_Wall_Cream", shared.PAINT_SCALE, 0),
    "nd.arch.home.door_interior": door,
    "nd.arch.home.window_sliding": window,
}


def create(asset_id: str, metadata: dict):
    build.new_file()
    name = asset_name(metadata)
    target = build.collection(f"SM_{name}")
    BUILDERS[asset_id](name, target)
    target.asset_mark()
    return target


if __name__ == "__main__":
    for asset_id in script_args() or BUILDERS:
        record = load_metadata(asset_id)
        create(asset_id, record)
        build.save_source(record)
        print("BUILT", record["source"])
