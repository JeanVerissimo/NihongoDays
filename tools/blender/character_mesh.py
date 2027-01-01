# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Mesh, weight and texture helpers for the character kit."""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

OUTFIT_SIZE, HAIR_SIZE, SITTING = 2048, 1024, "Skirt_Sitting"
# Areas of the textures: left, bottom, width, height in pixels.
OUTFIT_AREAS = {"vest_front": (0, 0, 1024, 1024), "vest_back": (1024, 0, 1024, 1024),
                "skirt": (0, 1024, 512, 512), "shirt": (512, 1024, 512, 512)}
SWATCHES = ("navy", "wine", "white", "sock", "shoe", "sole", "gold", "lining", "ribbon", "bow", "frame", "lace")
for _i, _name in enumerate(SWATCHES):
    OUTFIT_AREAS[_name] = (1024 + 128 * (_i % 8), 1024 + 128 * (_i // 8), 128, 128)
HAIR_AREAS = {"lock": (0, 0, 384, 1024), "tail": (384, 0, 384, 1024), "scalp": (768, 0, 256, 512)}


def rgb(code: str) -> np.ndarray:
    return np.array([int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)])


class Part:
    """Collects geometry for one material: points, faces, texture positions and joint weights."""

    def __init__(self, areas: dict, size: int, simple: bool = False):
        self.areas, self.size, self.simple = areas, size, simple  # simple: fewer faces, for background students
        self.face_column = 0
        self.points, self.faces, self.uvs, self.weights = [], [], [], []
        self.sitting = {}  # Point number: place while sitting

    def uv(self, area: str, u: float, v: float) -> tuple:
        left, bottom, width, height = self.areas[area]
        pad = 0 if area.startswith("vest") else 24  # Keeps neighbor colors out when the texture is shown small.
        across = 224 if area == "skirt" else pad  # One pleat covers few pixels, so it uses a narrow strip.
        return ((left + across + min(max(u, 0), 1) * (width - 2 * across)) / self.size,
                (bottom + pad + min(max(v, 0), 1) * (height - 2 * pad)) / self.size)

    def grid(self, rows, area, weight, closed=True, uv=None, keep=None) -> None:
        """Join rows of points into a surface. weight(point, row, column) returns {joint: weight}.

        uv(row, column, point) returns (area, u, v). Closed surfaces turn their faces outwards on their own.
        """
        base, width = len(self.points), len(rows[0])
        for i, row in enumerate(rows):
            for k, point in enumerate(row):
                self.points.append(Vector(point))
                self.weights.append(weight(Vector(point), i, k))
        columns = width if closed else width - 1
        first = len(self.faces)
        for i in range(len(rows) - 1):
            for k in range(columns):
                corners = ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))
                self.face_column = k
                face = [base + a * width + b % width for a, b in corners]
                if keep and not keep(sum((self.points[f] for f in face), Vector()) / 4):
                    continue
                if (self.points[face[0]] - self.points[face[1]]).length < 1e-6:
                    face, corners = face[1:], corners[1:]
                elif (self.points[face[2]] - self.points[face[3]]).length < 1e-6:
                    face, corners = face[:3], corners[:3]
                self.faces.append(face)
                self.uvs.append([self.uv(*uv(a, b, self.points[base + a * width + b % width])) if uv
                                 else self.uv(area, b / columns, 1 - a / (len(rows) - 1)) for a, b in corners])
        if closed:
            self._face_outwards(first, base, width)

    def _face_outwards(self, first: int, base: int, width: int) -> None:
        centers = [sum(self.points[i:i + width], Vector()) / width for i in range(base, len(self.points), width)]
        total = 0
        for face in self.faces[first:]:
            a, b, c = (self.points[i] for i in face[:3])
            middle = sum((self.points[i] for i in face), Vector()) / len(face)
            total += (b - a).cross(c - a).dot(middle - centers[(face[0] - base) // width])
        if total < 0:
            self.faces[first:] = [face[::-1] for face in self.faces[first:]]
            self.uvs[first:] = [corners[::-1] for corners in self.uvs[first:]]

    def solid(self, shapes, area, weight) -> None:
        """Closed shape from rings. The first and last ring should be very small."""
        self.grid(shapes, area, weight)

    def build(self, name: str, material) -> bpy.types.Object:
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces)
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", [c for face in self.uvs for corner in face for c in corner])
        mesh.materials.append(material)
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.validate()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        if self.sitting:
            obj.shape_key_add(name="Basis")
            key = obj.shape_key_add(name=SITTING)
            for i, point in self.sitting.items():
                key.data[i].co = point
        for joint in sorted({j for w in self.weights for j in w}):
            obj.vertex_groups.new(name=joint)
        for i, weights in enumerate(self.weights):
            total = sum(weights.values())
            for joint, value in weights.items():
                if value / total > 0.002:
                    obj.vertex_groups[joint].add([i], value / total, "REPLACE")
        return obj


class WeightSource:
    """Copies joint weights from the nearest points of the base model."""

    def __init__(self, obj, wanted, parents: dict):
        names = {g.index: g.name for g in obj.vertex_groups}
        slots = [i for i, s in enumerate(obj.material_slots) if any(w in s.material.name for w in wanted)]
        used = sorted({v for p in obj.data.polygons if p.material_index in slots for v in p.vertices})
        self.tree, self.data = KDTree(len(used)), []
        for i, index in enumerate(used):
            vertex, weights = obj.data.vertices[index], {}
            self.tree.insert(vertex.co, i)
            for group in vertex.groups:
                joint = names[group.group]
                while not joint.startswith("J_Bip_"):  # Clothing joints of the old outfit are not used.
                    joint = parents[joint]
                weights[joint] = weights.get(joint, 0) + group.weight
            self.data.append(weights)
        self.tree.balance()

    def __call__(self, point, *_) -> dict:
        result = {}
        for _, i, distance in self.tree.find_n(point, 24):  # Many points, so that layers of clothing bend alike.
            for joint, value in self.data[i].items():
                result[joint] = result.get(joint, 0) + value / (distance + 0.015)
        top = dict(sorted(result.items(), key=lambda item: -item[1])[:4])
        total = sum(top.values())
        return {joint: value / total for joint, value in top.items()}


def curve(points, count: int) -> list:
    """Smooth curve through the points, sampled at equal steps of the parameter."""
    points = [Vector(p) for p in points]
    padded = [points[0] * 2 - points[1], *points, points[-1] * 2 - points[-2]]
    result = []
    for i in range(count):
        t = i / (count - 1) * (len(points) - 1)
        k = min(int(t), len(points) - 2)
        t -= k
        a, b, c, d = padded[k:k + 4]
        result.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return result


def interpolate(table, x: float) -> list:
    keys = [row[0] for row in table]
    return [float(np.interp(x, keys, [row[i] for row in table])) for i in range(1, len(table[0]))]


def image(name: str, pixels: np.ndarray) -> bpy.types.Image:
    """Image from rows of RGBA values, bottom row first."""
    height, width = pixels.shape[:2]
    result = bpy.data.images.new(name, width, height, alpha=True)
    result.pixels.foreach_set(np.clip(pixels, 0, 1).astype(np.float32).ravel())
    result.pack()
    return result


def read(source: bpy.types.Image, width: int, height: int) -> np.ndarray:
    data = np.empty(len(source.pixels), np.float32)
    source.pixels.foreach_get(data)
    data = data.reshape(source.size[1], source.size[0], 4)
    while data.shape[1] > width:
        data = (data[:, ::2] + data[:, 1::2]) / 2
    while data.shape[0] > height:
        data = (data[::2] + data[1::2]) / 2
    return data[np.arange(height) * data.shape[0] // height][:, np.arange(width) * data.shape[1] // width]


def soft_noise(shape, scale: int, seed: int) -> np.ndarray:
    """Smooth random values from -1 to 1."""
    rng = np.random.default_rng(seed)
    coarse = rng.uniform(-1, 1, (shape[0] // scale + 2, shape[1] // scale + 2))
    y, x = (np.linspace(0, n - 1.001, s) for n, s in zip(coarse.shape, shape))
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return ((coarse[yi][:, xi] * (1 - fx) + coarse[yi][:, xi + 1] * fx) * (1 - fy)
            + (coarse[yi + 1][:, xi] * (1 - fx) + coarse[yi + 1][:, xi + 1] * fx) * fy)


def smoothstep(low: float, high: float, x):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def angle_point(x: float, y: float) -> float:
    """Direction around the body: 0 is the front, 90 is the left side of the character."""
    return math.degrees(math.atan2(x, -y)) % 360
