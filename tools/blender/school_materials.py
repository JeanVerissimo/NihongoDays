# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Painted textures and materials for the school. Importing it adds them to the shared list in home_materials.

Run it to paint the textures again:
blender --background --python-exit-code 1 --python tools/blender/school_materials.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402

import home_materials as shared  # noqa: E402

PALE = (0.83, 0.74, 0.62)
BLACKBOARD_SCALE = 1 / 1.8
CEILING_SCALE = 1 / 0.9  # Repeats per meter, to fit the 0.90 m grid. The paneling shares the scale of the wall paint.


def paint_panel(px=512, boards=6):
    """Upright boards 0.15 m wide."""
    rng = np.random.default_rng(31)
    edges = np.round(np.linspace(0, px, boards + 1)).astype(int)
    shade, gap = np.zeros((px, px)), np.zeros((px, px))
    for low, high in zip(edges, edges[1:]):
        shade[:, low:high] = rng.normal() * 0.020
        gap[:, low:low + 2] = 1
    color = shared.tint(PALE, shade + shared.grain(rng, px).T)
    return color * (1 - 0.20 * gap[..., None] * np.array([0.8, 1, 1.1]))


def paint_ceiling(px=512):
    """Sound-absorbing boards of 0.90 x 0.45 m with faint specks."""
    rng = np.random.default_rng(37)
    shade = shared.noise(rng, px, 20, 20) * 0.004
    shade -= 0.045 * (shared.noise(rng, px, 1.3, 1.3) > 1.9)
    shade[:, :2] -= 0.10
    for row in (0, px // 2):
        shade[row:row + 2] -= 0.10
    return shared.tint((0.950, 0.950, 0.935), shade)


def paint_blackboard(px=1024):
    """Dark green with the faint traces of wiped chalk."""
    rng = np.random.default_rng(41)
    wiped = shared.noise(rng, px, 90, 22) * 0.014 + shared.noise(rng, px, 30, 8) * 0.008
    return shared.tint((0.225, 0.345, 0.300), wiped)



def paint_tile(px=512, tiles=10):
    """Square tiles of 0.10 m in pale blue."""
    rng = np.random.default_rng(47)
    edges = np.round(np.linspace(0, px, tiles + 1)).astype(int)
    shade, gap = np.zeros((px, px)), np.zeros((px, px))
    for low, high in zip(edges, edges[1:]):
        for left, right in zip(edges, edges[1:]):
            shade[low:high, left:right] = rng.normal() * 0.018
        gap[low:low + 2] = gap[:, low:low + 2] = 1
    color = shared.tint((0.72, 0.82, 0.85), shade + shared.noise(rng, px, 12, 12) * 0.006)
    return color * (1 - gap[..., None]) + np.array((0.90, 0.90, 0.87)) * gap[..., None]


TEXTURES = {"T_WallSchool_BaseColor": lambda: shared.paint_wall((0.940, 0.935, 0.910)),
            "T_PanelSchool_BaseColor": paint_panel,
            "T_FloorSchool_BaseColor": lambda: shared.paint_floor((0.77, 0.66, 0.53), rows=24),
            "T_CeilingSchool_BaseColor": paint_ceiling,
            "T_TileSchool_BaseColor": paint_tile,
            "T_Blackboard_BaseColor": paint_blackboard,
            "T_WoodPale_BaseColor": lambda: shared.paint_wood(PALE)}

# Flat colors are linear RGB.
shared.MATERIALS.update({
    "M_Wall_School": dict(maps=["T_WallSchool_BaseColor"], roughness=0.92),
    "M_Panel_School": dict(maps=["T_PanelSchool_BaseColor"], roughness=0.72),
    "M_Floor_School": dict(maps=["T_FloorSchool_BaseColor"], roughness=0.60),
    "M_Ceiling_School": dict(maps=["T_CeilingSchool_BaseColor"], roughness=0.95),
    "M_Wood_Pale": dict(maps=["T_WoodPale_BaseColor"], roughness=0.70),
    "M_Blackboard_Green": dict(maps=["T_Blackboard_BaseColor"], roughness=0.85),
    "M_Tile_Pale": dict(maps=["T_TileSchool_BaseColor"], roughness=0.35),
    "M_Paint_Red": dict(color=(0.47, 0.030, 0.028), roughness=0.40),
    "M_Print_School": dict(maps=["T_PrintSchool_BaseColor"], roughness=0.80),
    "M_Chalk_White": dict(color=(0.80, 0.82, 0.76), roughness=0.95),
    "M_Light_Panel": dict(color=(0.90, 0.93, 0.95), emission=(0.55, 0.58, 0.60)),
    # Painted scenery. It shines with its own color, so the light of the room does not change it.
    "M_View_Ground": dict(color=(0, 0, 0), roughness=1, emission=(0.584, 0.462, 0.262)),
    "M_View_Hills": dict(color=(0, 0, 0), roughness=1, emission=(0.212, 0.402, 0.539)),
    "M_View_TreesFar": dict(color=(0, 0, 0), roughness=1, emission=(0.159, 0.366, 0.202)),
    "M_View_TreesNear": dict(color=(0, 0, 0), roughness=1, emission=(0.072, 0.254, 0.102)),
    "M_View_Clouds": dict(color=(0, 0, 0), roughness=1, emission=(1.3, 1.3, 1.3)),
    "M_Trim_BlueGray": dict(color=(0.17, 0.23, 0.30), roughness=0.60),
    "M_Metal_Aluminum": dict(color=(0.58, 0.62, 0.66), metallic=0.3, roughness=0.50),
    # Not see-through: nobody has to draw what is behind it, and sorting problems cannot happen.
    "M_Glass_Frosted": dict(color=(0.74, 0.82, 0.84), roughness=0.35),
})


if __name__ == "__main__":
    shared.paint_textures(TEXTURES)
