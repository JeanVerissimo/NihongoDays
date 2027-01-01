# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the school walls, floor, ceiling, door and windows. Paint the textures first with school_materials.py.

blender --background --python-exit-code 1 --python tools/blender/build_school_architecture.py [-- <id> ...]

The modules follow the same rules as the home kit: x runs along the wall, and the room side is at y = 0.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import home_materials as shared  # noqa: E402
import nd_build as build  # noqa: E402
import school_materials as school  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402

WIDTH, HEIGHT, THICKNESS = 1.8, 3.0, 0.1
PANEL = 0.9  # Height of the wood paneling and of the window sills.
DOOR = (0.04, 1.76, 0.0, 2.6)  # Opening: left, right, bottom, top
WINDOW = (0.10, 1.70, PANEL, 2.7)
DOOR_HEAD, WINDOW_HEAD = 2.0, 2.1  # Undersides of the bars below the top lights.
CASING = 0.035
METAL = "M_Metal_Aluminum"

SKIRTING = [(0, 0), (-0.012, 0), (-0.012, 0.072), (-0.006, 0.08), (0, 0.08)]
RAIL = [(0, PANEL - 0.035), (-0.014, PANEL - 0.035), (-0.018, PANEL - 0.030), (-0.018, PANEL - 0.006),
        (-0.012, PANEL), (0, PANEL)]
CORNICE = [(0, HEIGHT - 0.03), (-0.015, HEIGHT - 0.03), (-0.015, HEIGHT), (0, HEIGHT)]


def wall(name, target, opening=None, width=WIDTH):
    """A wall with wood paneling in the same plane as the plaster, so that both get baked light."""
    xs, zs, holes, trims = [0, width], [0, PANEL, HEIGHT], [], [(0, width)]
    blocks = [((0, 0, 0), (width, THICKNESS, HEIGHT))]
    if opening:
        left, right, bottom, top = opening
        xs, zs = [0, left, right, WIDTH], [0, PANEL, top, HEIGHT]
        holes = [(1, 1)] if bottom else [(1, 0), (1, 1)]
        blocks = [((0, 0, 0), (left, THICKNESS, HEIGHT)), ((right, 0, 0), (WIDTH, THICKNESS, HEIGHT)),
                  ((left, 0, top), (right, THICKNESS, HEIGHT))]
        if bottom:
            blocks.append(((left, 0, 0), (right, THICKNESS, bottom)))
        else:  # The door casing covers the rest of the wall.
            trims = [(0, left - CASING + 0.002), (right + CASING - 0.002, WIDTH)]
    body = surface(build.wall("Wall", xs, zs, holes, THICKNESS, target), "M_Wall_School", shared.PAINT_SCALE)
    body.data.materials.append(shared.get("M_Panel_School"))
    for face in body.data.polygons:
        if face.normal.y < -0.9 and face.center.z < PANEL:
            face.material_index = 1
    pieces = [body, surface(build.prism("Cornice", CORNICE, 0, width, target), "M_Trim_BlueGray")]
    for shape in (SKIRTING, RAIL):
        pieces += [surface(build.prism("Trim", shape, *ends, target), "M_Trim_BlueGray") for ends in trims]
    finish(pieces, f"SM_{name}_LOD0")
    colliders(name, [span(*b) for b in blocks], target)


def wall_corner(name, target):
    """Closes the gap behind two walls that meet. The pivot is the inner corner of the room."""
    block = span((-THICKNESS, 0, 0), (0, THICKNESS, HEIGHT))
    finish([surface(build.boxes("Post", [block], target), "M_Wall_School", shared.PAINT_SCALE)], f"SM_{name}_LOD0")
    colliders(name, [block], target)


def slab(name, target, material, scale, low, depth=WIDTH):
    """Floor tops and ceiling undersides are at z = 0."""
    block = span((0, 0, low), (WIDTH, depth, low + THICKNESS))
    finish([surface(build.boxes("Slab", [block], target), material, scale)], f"SM_{name}_LOD0")
    colliders(name, [block], target)


def frame(opening, edge, low_y, high_y):
    """Lining boards inside an opening. A door has none at the bottom."""
    left, right, bottom, top = opening
    parts = [span((left, low_y, bottom), (left + edge, high_y, top)), span((right - edge, low_y, bottom), (right, high_y, top)),
             span((left + edge, low_y, top - edge), (right - edge, high_y, top))]
    if bottom:
        parts.append(span((left + edge, low_y, bottom), (right - edge, high_y, bottom + edge)))
    return parts


def casing(opening, low_y, high_y):
    """Boards on the wall around an opening, without one at the bottom. They overlap the lining to hide the joint."""
    left, right, bottom, top = opening
    lap = 0.006
    return [span((left - CASING, low_y, bottom), (left + lap, high_y, top - lap)),
            span((right - lap, low_y, bottom), (right + CASING, high_y, top - lap)),
            span((left - CASING, low_y, top - lap), (right + CASING, high_y, top + CASING))]


def glazed(x0, x1, z0, z1, y, depth, stile, bottom_rail=None):
    """The frame parts and the pane of one sash."""
    rail = bottom_rail or stile
    parts = [span((x0, y, z0), (x0 + stile, y + depth, z1)), span((x1 - stile, y, z0), (x1, y + depth, z1)),
             span((x0 + stile, y, z0), (x1 - stile, y + depth, z0 + rail)),
             span((x0 + stile, y, z1 - stile), (x1 - stile, y + depth, z1))]
    middle = y + depth / 2
    return parts, span((x0 + stile, middle - 0.002, z0 + rail), (x1 - stile, middle + 0.002, z1 - stile))


def pane(blocks, target, glass):
    return surface(build.boxes("Glass", blocks, target), glass)


def top_lights(opening, head, edge, y, target, glass, material):
    """The bar above the moving parts, and two fixed panes over it."""
    left, right, _, top = opening
    middle = (left + right) / 2
    parts, panes = [span((left + edge, 0.005, head), (right - edge, 0.095, head + 0.05))], []
    for x0, x1 in ((left + edge, middle - 0.001), (middle + 0.001, right - edge)):
        rails, glass_block = glazed(x0, x1, head + 0.05, top - edge, y, 0.024, 0.030)
        parts += rails
        panes.append(glass_block)
    return [boards(parts, target, material, 0.002), pane(panes, target, glass)]


def window(name, target, glass):
    """Two sliding sashes below two fixed top lights."""
    left, right, bottom, top = WINDOW
    edge, middle = 0.03, (left + right) / 2
    guides = [span((left + edge, y, bottom + edge), (right - edge, y + 0.005, bottom + edge + 0.008)) for y in (0.030, 0.062)]
    sill = [span((left - CASING - 0.015, -0.045, bottom - 0.022), (right + CASING + 0.015, 0, bottom + 0.003))]
    pieces = [boards(frame(WINDOW, edge, 0, THICKNESS) + guides, target, METAL, 0.002),
              boards(casing(WINDOW, -0.012, 0), target, METAL), boards(sill, target, "M_Trim_BlueGray", 0.006, 2)]
    finish(pieces + top_lights(WINDOW, WINDOW_HEAD, edge, 0.048, target, glass, METAL), f"SM_{name}_LOD0")

    low, high, overlap = bottom + edge + 0.009, WINDOW_HEAD - 0.002, 0.02
    for part, x0, x1, y in (("SashRight", middle - overlap, right - edge - 0.001, 0.0375),
                            ("SashLeft", left + edge + 0.001, middle + overlap, 0.0675)):
        parts, block = glazed(x0, x1, low, high, y, 0.024, 0.038, 0.050)
        pieces = [boards(parts, target, METAL, 0.002), pane([block], target, glass)]
        if part == "SashRight":  # The crescent lock sits where the sashes meet.
            z = (low + high) / 2
            pieces.append(boards([((0.022, 0.012, 0.060), (x0 + 0.019, y - 0.006, z)),
                                  ((0.012, 0.014, 0.040), (x0 + 0.019, y - 0.018, z + 0.018))], target, "M_Ink_Dark", 0.003))
        finish(pieces, f"SM_{name}_{part}_LOD0", ((x0 + x1) / 2, y, low))
    colliders(name, [span((left, 0.03, bottom), (right, 0.095, top))], target)


def door(name, target):
    """Two sliding leaves with frosted panes, below two fixed top lights. Either leaf can open."""
    left, right, _, top = DOOR
    edge, overlap, middle = 0.03, 0.015, (left + right) / 2
    tracks = [span((left + edge, y, 0), (right - edge, y + 0.006, 0.006)) for y in (0.032, 0.068)]
    threshold = [span((left, 0, -0.02), (right, THICKNESS, 0.002))]
    pieces = [boards(frame(DOOR, edge, 0, THICKNESS), target, "M_Trim_BlueGray"),
              boards(casing(DOOR, -0.012, 0) + casing(DOOR, THICKNESS, THICKNESS + 0.012), target, "M_Trim_BlueGray"),
              boards(threshold, target, "M_Wood_Pale", 0.001), boards(tracks, target, METAL, 0.001)]
    finish(pieces + top_lights(DOOR, DOOR_HEAD, edge, 0.038, target, "M_Glass_Frosted", "M_Trim_BlueGray"), f"SM_{name}_LOD0")

    thick, low, high = 0.030, 0.009, DOOR_HEAD - 0.003
    blocks = [span((left, 0, 0), (left + edge, THICKNESS, top)), span((right - edge, 0, 0), (right, THICKNESS, top)),
              span((left, 0, DOOR_HEAD), (right, THICKNESS, top))]
    for part, x0, x1, y, pull in (("LeafRight", middle - overlap, right - edge - 0.001, 0.020, 1),
                                  ("LeafLeft", left + edge + 0.001, middle + overlap, 0.056, -1)):
        stile, pane_low, pane_high = 0.10, 1.02, 1.80
        parts = [span((x0, y, low), (x0 + stile, y + thick, high)), span((x1 - stile, y, low), (x1, y + thick, high))]
        parts += [span((x0 + stile, y, a), (x1 - stile, y + thick, b))
                  for a, b in ((low, 0.14), (pane_low - 0.09, pane_low), (pane_high, high))]
        parts.append(span((x0 + stile - 0.005, y + 0.008, 0.135), (x1 - stile + 0.005, y + thick - 0.008, pane_low - 0.085)))
        glass = span((x0 + stile, y + 0.013, pane_low), (x1 - stile, y + 0.017, pane_high))
        # Finger pulls on the closing edge, almost level with the wood, so the leaves can pass.
        pull_x = x1 - stile / 2 if pull > 0 else x0 + stile / 2
        pulls = [((0.040, 0.003, 0.150), (pull_x, face, 1.0)) for face in (y - 0.0005, y + thick + 0.0005)]
        cups = [((0.026, 0.002, 0.130), (pull_x, face, 1.0)) for face in (y - 0.0015, y + thick + 0.0015)]
        finish([boards(parts, target, "M_Wood_Pale", 0.004, 2), pane([glass], target, "M_Glass_Frosted"),
                boards(pulls, target, METAL, 0.001), boards(cups, target, "M_Ink_Dark", 0)],
               f"SM_{name}_{part}_LOD0", ((x0 + x1) / 2, y, low))
        blocks.append(span((x0, y, low), (x1, y + thick, high)))
    colliders(name, blocks, target)



def door_hall(name, target):
    """The double swing door between a corridor and the stairs. It fits the same wall as the classroom door."""
    left, right, _, top = DOOR
    edge, middle, low, high, y, thick = 0.03, (left + right) / 2, 0.008, DOOR_HEAD - 0.004, 0.030, 0.040
    pieces = [boards(frame(DOOR, edge, 0, THICKNESS), target, "M_Trim_BlueGray"),
              boards(casing(DOOR, -0.012, 0) + casing(DOOR, THICKNESS, THICKNESS + 0.012), target, "M_Trim_BlueGray"),
              boards([span((left, 0, -0.02), (right, THICKNESS, 0.002))], target, "M_Trim_BlueGray", 0.001)]
    finish(pieces + top_lights(DOOR, DOOR_HEAD, edge, 0.038, target, "M_Glass_Frosted", "M_Trim_BlueGray"), f"SM_{name}_LOD0")
    blocks = [span((left, 0, 0), (left + edge, THICKNESS, top)), span((right - edge, 0, 0), (right, THICKNESS, top)),
              span((left, 0, DOOR_HEAD), (right, THICKNESS, top))]
    for part, x0, x1, grip, hinge in (("LeafLeft", left + edge + 0.002, middle - 0.002, middle - 0.065, left + edge),
                                      ("LeafRight", middle + 0.002, right - edge - 0.002, middle + 0.065, right - edge)):
        parts, glass = glazed(x0, x1, low, high, y, thick, 0.13, 0.95)
        handles = []
        for face, out in ((y, -1), (y + thick, 1)):  # An upright bar on both sides
            handles.append(span((grip - 0.012, min(face, face + out * 0.045), 0.90), (grip + 0.012, max(face, face + out * 0.045), 0.93)))
            handles.append(span((grip - 0.012, min(face, face + out * 0.045), 1.27), (grip + 0.012, max(face, face + out * 0.045), 1.30)))
            handles.append(span((grip - 0.014, min(face + out * 0.040, face + out * 0.060), 0.87),
                                (grip + 0.014, max(face + out * 0.040, face + out * 0.060), 1.33)))
        if part == "LeafLeft":  # Covers the gap between the leaves.
            parts.append(span((middle - 0.020, y - 0.004, low), (middle + 0.014, y, high)))
        # Flush plates without a bevel, so no seam shows.
        finish([boards(parts, target, METAL, 0), pane([glass], target, "M_Glass_Frosted"),
                boards(handles, target, "M_Ink_Dark", 0.003)], f"SM_{name}_{part}_LOD0", (hinge, y + thick / 2, low))
        blocks.append(span((x0, y, low), (x1, y + thick, high)))
    colliders(name, blocks, target)


PREFIX = "nd.arch.school."
BUILDERS = {
    f"{PREFIX}wall_panel_180": wall,
    f"{PREFIX}wall_panel_door_180": lambda n, t: wall(n, t, DOOR),
    f"{PREFIX}wall_panel_window_180": lambda n, t: wall(n, t, WINDOW),
    f"{PREFIX}wall_panel_045": lambda n, t: wall(n, t, width=0.45),
    f"{PREFIX}wall_corner_300": wall_corner,
    f"{PREFIX}floor_board_180": lambda n, t: slab(n, t, "M_Floor_School", shared.FLOOR_SCALE, -THICKNESS),
    f"{PREFIX}ceiling_tile_180": lambda n, t: slab(n, t, "M_Ceiling_School", school.CEILING_SCALE, 0),
    # Half as deep. The boards run along the long side.
    f"{PREFIX}floor_board_090": lambda n, t: slab(n, t, "M_Floor_School", shared.FLOOR_SCALE, -THICKNESS, WIDTH / 2),
    f"{PREFIX}ceiling_tile_090": lambda n, t: slab(n, t, "M_Ceiling_School", school.CEILING_SCALE, 0, WIDTH / 2),
    f"{PREFIX}door_classroom": door,
    f"{PREFIX}door_hall": door_hall,
    f"{PREFIX}window_classroom": lambda n, t: window(n, t, "M_Glass_Clear"),
    f"{PREFIX}window_corridor": lambda n, t: window(n, t, "M_Glass_Frosted"),
}


if __name__ == "__main__":
    build_all(BUILDERS)
