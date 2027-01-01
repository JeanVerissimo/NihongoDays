# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Painted textures and shared materials for the home.

Run it to paint the textures again:
blender --background --python-exit-code 1 --python tools/blender/home_materials.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import nd_build as build  # noqa: E402

# Repeats per meter. Floor and paint repeat with the 0.90 m grid, so modules join without a visible step.
FLOOR_SCALE, PAINT_SCALE, WOOD_SCALE = 1 / 1.8, 1 / 0.9, 1 / 2


def noise(rng, px, blur_x, blur_y):
    """Seamless noise with mean 0 and deviation 1. The blur is in pixels."""
    wave = np.fft.fftfreq(px)
    smooth = np.exp(-2 * np.pi ** 2 * ((wave[None] * blur_x) ** 2 + (wave[:, None] * blur_y) ** 2))
    values = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(px, px))) * smooth))
    return (values - values.mean()) / values.std()


def tint(color, shade, strength=(1, 1, 1)):
    return np.array(color) * (1 + shade[..., None] * np.array(strength))


def grain(rng, px):
    """Faint lines along u."""
    return noise(rng, px, 60, 1.2) * 0.018 + noise(rng, px, 140, 3) * 0.018 + noise(rng, px, 45, 22) * 0.028


def paint_wall(color=(0.955, 0.925, 0.855), px=512):
    rng = np.random.default_rng(11)
    shade = noise(rng, px, 46, 34) * 0.006 + noise(rng, px, 14, 10) * 0.003
    return tint(color, shade, (0.8, 1, 1.25))


def paint_cloth(color=(0.66, 0.76, 0.64), px=512):
    rng = np.random.default_rng(23)
    return tint(color, noise(rng, px, 30, 18) * 0.020 + noise(rng, px, 9, 6) * 0.008, (0.8, 1, 1.25))


def paint_wood(color=(0.84, 0.68, 0.49), px=1024):
    return tint(color, grain(np.random.default_rng(5), px))


def paint_floor(color=(0.80, 0.64, 0.46), px=1024, rows=18):
    """Boards 0.90 m long with staggered ends. 18 rows make them 0.10 m wide."""
    rng = np.random.default_rng(7)
    edges = np.round(np.linspace(0, px, rows + 1)).astype(int)
    shade, warmth, gap = np.zeros((px, px)), np.zeros((px, px)), np.zeros((px, px))
    for low, high in zip(edges, edges[1:]):
        start = rng.integers(0, px)
        for half in range(2):
            columns = (start + half * px // 2 + np.arange(px // 2)) % px
            shade[low:high, columns] = rng.normal() * 0.030
            warmth[low:high, columns] = rng.normal() * 0.008
            gap[low:high, columns[:3]] = 1
        gap[low:low + 3] = 1
    color = tint(color, shade + grain(rng, px))
    color *= 1 + warmth[..., None] * np.array([1, 0, -1])
    return color * (1 - 0.26 * gap[..., None] * np.array([0.8, 1, 1.1]))


def paint_tile(color, joint, seed, px=512, tiles=10):
    """Square tiles of 0.10 m."""
    rng = np.random.default_rng(seed)
    edges = np.round(np.linspace(0, px, tiles + 1)).astype(int)
    shade, gap = np.zeros((px, px)), np.zeros((px, px))
    for low, high in zip(edges, edges[1:]):
        for left, right in zip(edges, edges[1:]):
            shade[low:high, left:right] = rng.normal() * 0.018
        gap[low:low + 2] = gap[:, low:low + 2] = 1
    color = tint(color, shade + noise(rng, px, 12, 12) * 0.006)
    return color * (1 - gap[..., None]) + np.array(joint) * gap[..., None]


TEXTURES = {"T_WallHome_BaseColor": paint_wall, "T_WoodLight_BaseColor": paint_wood,
            "T_FloorHome_BaseColor": paint_floor, "T_ClothGreen_BaseColor": paint_cloth,
            "T_TileHome_BaseColor": lambda: paint_tile((0.93, 0.90, 0.82), (0.80, 0.76, 0.68), 53),
            "T_ClothCream_BaseColor": lambda: paint_cloth((0.92, 0.87, 0.77))}

# Flat colors are linear RGB.
MATERIALS = {
    "M_Wall_Cream": dict(maps=["T_WallHome_BaseColor"], roughness=0.92),
    "M_Floor_Oak": dict(maps=["T_FloorHome_BaseColor"], roughness=0.66),
    "M_Wood_Light": dict(maps=["T_WoodLight_BaseColor"], roughness=0.72),
    "M_Trim_White": dict(color=(0.93, 0.89, 0.79), roughness=0.65),
    "M_Metal_Satin": dict(color=(0.48, 0.40, 0.28), metallic=0.6, roughness=0.45),
    "M_Cloth_Green": dict(maps=["T_ClothGreen_BaseColor"], roughness=0.95),
    "M_Cloth_Cream": dict(maps=["T_ClothCream_BaseColor"], roughness=0.95),
    "M_Fabric_Navy": dict(color=(0.030, 0.043, 0.095), roughness=0.80),
    "M_Paint_Green": dict(color=(0.18, 0.34, 0.26), roughness=0.50),
    "M_Paint_Sage": dict(color=(0.42, 0.53, 0.38), roughness=0.55),
    "M_Tile_Cream": dict(maps=["T_TileHome_BaseColor"], roughness=0.35),
    "M_Ceramic_White": dict(color=(0.86, 0.83, 0.75), roughness=0.35),
    "M_Accent_Wine": dict(color=(0.30, 0.035, 0.050), roughness=0.60),
    "M_Ink_Dark": dict(color=(0.045, 0.040, 0.048), roughness=0.60),
    "M_Bulb_Warm": dict(color=(1.0, 0.85, 0.62), emission=(1.0, 0.66, 0.30)),
    "M_Print_Home": dict(maps=["T_PrintHome_BaseColor"], roughness=0.75),
    "M_Cloth_White": dict(color=(0.90, 0.87, 0.80), roughness=0.95),
    "M_Glass_Clear": dict(color=(0.80, 0.90, 0.95), roughness=0.08, opacity=0.14),
}


def get(name: str) -> bpy.types.Material:
    """A shared material, created on first use in the open file."""
    if name not in bpy.data.materials:
        values = dict(MATERIALS[name])
        values["maps"] = [bpy.data.images.get(m) or build.load_image(m) for m in values.pop("maps", [])]
        build.material(name, **values)
    return bpy.data.materials[name]


def paint_textures(textures=TEXTURES) -> None:
    for name, paint in textures.items():
        color = np.clip(paint(), 0, 1)
        image = bpy.data.images.new(name, color.shape[1], color.shape[0])
        image.pixels.foreach_set(np.dstack([color, np.ones(color.shape[:2])]).astype(np.float32).ravel())
        build.save_image(image)
        print("PAINTED", name)


if __name__ == "__main__":
    paint_textures()
