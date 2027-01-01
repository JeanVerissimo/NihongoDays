# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Paint text into an image array without extra Python packages."""
import bpy
import numpy as np

SAMPLES = 4  # Per pixel side, for smooth edges.


def outline(font, text: str, detail: int = 4) -> np.ndarray:
    """Triangles of a text with a letter height of about 1, as an array of shape (n, 3, 2)."""
    curve = bpy.data.curves.new("Text", "FONT")
    curve.body, curve.font, curve.resolution_u = text, font, detail
    obj = bpy.data.objects.new("Text", curve)
    bpy.context.scene.collection.objects.link(obj)
    mesh = obj.to_mesh()
    mesh.calc_loop_triangles()
    points = np.array([v.co[:2] for v in mesh.vertices])
    triangles = points[np.array([t.vertices for t in mesh.loop_triangles])]
    obj.to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.curves.remove(curve)
    return triangles


def draw(canvas, font, text: str, center, size: float, color, vertical: bool = False) -> None:
    """Center a text on a pixel. Row 0 of the canvas is the bottom, as in Blender images."""
    if vertical:
        middle = (len(text) - 1) / 2
        for k, letter in enumerate(text):
            draw(canvas, font, letter, (center[0], center[1] + (middle - k) * size * 1.02), size, color)
        return
    triangles = outline(font, text) * size
    low, high = triangles.min(axis=(0, 1)), triangles.max(axis=(0, 1))
    triangles += np.array(center) - (low + high) / 2
    fill(canvas, triangles, color)


def fill(canvas, triangles, color) -> None:
    """Paint triangles given in pixels."""
    start = np.floor(triangles.min(axis=(0, 1))).astype(int)
    stop = np.ceil(triangles.max(axis=(0, 1))).astype(int)
    width, height = (stop - start) * SAMPLES
    mask = np.zeros((height, width), bool)
    for a, b, c in (triangles - start) * SAMPLES:
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9:
            continue
        x0, y0 = np.floor(np.min([a, b, c], axis=0)).astype(int)
        x1, y1 = np.ceil(np.max([a, b, c], axis=0)).astype(int)
        x, y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        v = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / area
        w = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / area
        mask[y0:y1, x0:x1] |= (v >= 0) & (w >= 0) & (v + w <= 1)
    cover = mask.reshape(height // SAMPLES, SAMPLES, width // SAMPLES, SAMPLES).mean(axis=(1, 3))[..., None]
    part = canvas[start[1]:stop[1], start[0]:stop[0]]
    part[:] = part * (1 - cover) + np.array(color) * cover
