# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Hair parts built from tapered locks. Each part may add its own joints, which the build turns into moving hair."""
import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from character_mesh import HAIR_AREAS, HAIR_SIZE, Part, curve, rgb, smoothstep, soft_noise
from character_outfit import bow

HEAD, CENTER, RADIUS = "J_Bip_C_Head", Vector((0, .029, 1.437)), Vector((.090, .104, .105))
TIE = Vector((.098, .050, 1.503))


def scalp(around: float, high: float, grow: float = 1.0) -> Vector:
    """Point over the head. around: 0 front, 90 left. high: 90 is the top. grow: 1 touches the scalp."""
    a, h = math.radians(around), math.radians(high)
    return CENTER + Vector((math.sin(a) * math.cos(h) * RADIUS.x, -math.cos(a) * math.cos(h) * RADIUS.y, math.sin(h) * RADIUS.z)) * grow


def mirror(point, side: int) -> Vector:
    return Vector((point[0] * side, point[1], point[2]))


def still(*_) -> dict:
    return {HEAD: 1}


def lock(part: Part, points, width: float, thick: float, area="lock", weight=still, steps=11, root=.55, tip=2.2, center=None, end=.012, half=0) -> None:
    """One lock of hair: a curved leaf shape, flat inside and round outside, ending in a point.

    half: 1 or -1 cuts the lock at the middle of the head, which leaves a straight parting.
    """
    shape = ((-1, -.25), (-.62, .55), (0, 1), (.62, .55), (1, -.25), (0, -.45))
    if part.simple:
        steps, shape = math.ceil(steps * .6), ((-1, -.2), (0, 1), (1, -.2))
    path, rows = curve(points, steps), []
    for i, point in enumerate(path):
        t = i / (steps - 1)
        along = (path[min(i + 1, steps - 1)] - path[max(i - 1, 0)]).normalized()
        middle = center(t) if center else CENTER + Vector((0, 0, min(0, point.z - CENTER.z) * .9))
        out = point - middle
        out = (out - along * out.dot(along)).normalized()
        side = along.cross(out)
        size = (root + (1 - root) * math.sin(math.pi / 2 * min(1, t / .38))) * max(end, 1 - t ** tip)
        w, d = width / 2 * size, thick * (size * .7 + .3 * min(1, 1.02 - t))
        rows.append([point + side * w * a + out * d * b for a, b in shape])
        if half:
            for place in rows[-1]:
                place.x = max(place.x * half, .0004) * half
    part.grid(rows, area, weight)


def chain_weight(joints, points, start=0.0):
    """Blend from the head through a chain of joints by the nearest place on its line."""
    points = [Vector(p) for p in points]

    def weight(point, *_):
        best = min(((point - (a + (b - a) * t)).length, i + t) for i, (a, b) in enumerate(zip(points, points[1:]))
                   for t in (0, .25, .5, .75, 1))[1]
        place = max(0.0, best + .5 - start)
        names = [HEAD, *joints]
        first = min(int(place), len(names) - 1)
        second = min(first + 1, len(names) - 1)
        share = place - int(place) if second != first else 0
        return {names[first]: 1 - share, names[second]: share} if second != first else {names[first]: 1}
    return weight


def bangs_soft(part, chains) -> None:
    """Layered bangs that end between eyebrows and eyes, and two long strands beside the face."""
    for around, end, low, width, lift in ((-5, -9, 1.412, .046, .0), (12, 9, 1.405, .044, .003), (-21, -25, 1.402, .044, .004),
                                          (28, 27, 1.400, .044, .0), (-37, -41, 1.394, .044, .001), (43, 44, 1.392, .044, .004),
                                          (-52, -57, 1.372, .042, .004), (57, 60, 1.370, .042, .001),
                                          (3, 1, 1.424, .026, .007), (-30, -17, 1.414, .024, .008), (36, 19, 1.412, .024, .008)):
        finish = scalp(end, 0, 1.12 + lift * 3)
        finish.z = low
        lock(part, [scalp(around * .6, 78, 1.035 + lift), scalp(around * .9, 52, 1.085 + lift), scalp((around + end) / 2, 24, 1.125 + lift), finish],
             width, .0095, steps=12, root=.5, tip=3.6)
    loose_strands(part, chains)


def bangs_layered(part, chains) -> None:
    """Round fringe in two layers with long, soft points, and two loose strands beside the face."""
    for i in range(13):
        around = -66 + 11 * i
        finish = scalp(around * 1.06 + (3 if i % 2 else -2), 0, 1.10)
        finish.z = 1.409 - .030 * (abs(around) / 55) ** 2 - .006 * (i % 2)
        lock(part, [scalp(around * .6, 78, 1.03), scalp(around * .9, 52, 1.075), scalp(around, 24, 1.105), finish], .043, .008, steps=12, root=.5, tip=2.6)
    for around, turn, low, width in ((-44, -9, 1.386, .032), (-29, -7, 1.398, .030), (-13, -6, 1.403, .028), (4, 5, 1.410, .026), (19, 7, 1.399, .030),
                                     (34, 8, 1.394, .030), (49, 8, 1.382, .032)):
        finish = scalp(around + turn, 0, 1.15)
        finish.z = low
        lock(part, [scalp(around * .6, 77, 1.045), scalp(around * .88, 52, 1.10), scalp(around - turn * .3, 24, 1.145), scalp(around, 6, 1.155), finish],
             width, .0085, steps=13, root=.5, tip=2.2)
    loose_strands(part, chains)


def loose_strands(part, chains) -> None:
    for side in (1, -1):
        line = [mirror(p, side) for p in ((.060, -.030, 1.512), (.098, -.030, 1.455), (.108, -.040, 1.395), (.100, -.052, 1.335), (.104, -.050, 1.272))]
        name = "L" if side > 0 else "R"
        joints = chains.add(f"J_Sec_{name}_Strand", line[1:], stiffness=.9, drag=.45, radius=.012)
        weight = chain_weight(joints, line[1:])
        lock(part, line, .034, .010, weight=weight, steps=14)
        lock(part, [p + Vector((side * .006, .014, 0)) for p in line[:-1]] + [mirror((.110, -.026, 1.312), side)], .026, .008, weight=weight, steps=12)


def bangs_side(part, chains) -> None:
    """Long bangs brushed to one side from a parting."""
    parting = 24
    for i in range(9):
        t = i / 8
        end = 14 - 78 * t ** .9
        finish = scalp(end, 0, 1.13)
        finish.z = 1.424 - .052 * t + .004 * (i % 2)
        lock(part, [scalp(parting, 74 - 6 * t, 1.04 + .012 * t), scalp(parting - (parting - end) * .42, 50, 1.10), scalp(parting - (parting - end) * .82, 24, 1.14), finish],
             .046, .0095, steps=12, tip=3.6)
    for i in range(4):
        end = 34 + 13 * i
        finish = scalp(end, 0, 1.12)
        finish.z = 1.408 - .014 * i
        lock(part, [scalp(parting, 72, 1.04), scalp(parting + 9 * i, 50, 1.095), scalp(end, 24, 1.13), finish], .044, .0095, steps=12, tip=3.6)


def twin_tails_long(part, chains) -> None:
    """Hair pulled up to two high side ponytails that fall to the lower back."""
    for side in (1, -1):
        tie = mirror(TIE, side)
        starts = [scalp(side * -6, h, 1.02) for h in (86, 64)] + [scalp(side * 8 + 180 * (side > 0) - 180 * (side < 0), h, 1.02) for h in (78, 55, 33, 12, -9, -28)]
        starts += [scalp(side * a, h, 1.02) for a, h in ((38, 58), (60, 36), (78, 12), (98, -14), (128, -30), (154, -34), (168, -44), (150, -46))]
        for i, start in enumerate(starts):
            flat = (start - CENTER).lerp(tie - CENTER, .5)
            unit = Vector((flat.x / RADIUS.x, flat.y / RADIUS.y, flat.z / RADIUS.z)).normalized()
            middle = CENTER + Vector((unit.x * RADIUS.x, unit.y * RADIUS.y, unit.z * RADIUS.z)) * (1.055 + .012 * (i % 2))
            lock(part, [start, middle, tie], .044, .007, steps=10, root=.8 if start.z > 1.385 else .12, tip=9, half=side)
        line = [mirror(p, side) for p in ((.098, .050, 1.503), (.142, .070, 1.508), (.178, .092, 1.440), (.186, .112, 1.330), (.180, .122, 1.215),
                                          (.184, .124, 1.100), (.186, .118, .985), (.172, .108, .880))]
        name = "L" if side > 0 else "R"
        joints = chains.add(f"J_Sec_{name}_Tail", line[1:], stiffness=1.0, drag=.4, radius=.030)
        weight = chain_weight(joints, line[1:])
        center = curve(line, 41)
        for i in range(13):
            a, inner = 2 * math.pi * i / 10 + .3, i >= 10
            if inner:
                a = 2 * math.pi * i / 3
            points, length = [], (.985, .88, 1, .93, .82, .97, .90, 1, .86, .94, .80, .76, .84)[i]
            for k in range(8):
                t = k / 7 * length
                p = center[round(t * 40)]
                spread = .052 * math.sin(math.pi * min(1, t * 1.05 + .02)) ** .55 * (1 - .42 * t) * (.45 if inner else 1)
                twist = a + .75 * t * side
                points.append(p + Vector((math.cos(twist) * spread, math.sin(twist) * spread * .78, spread * .25 * math.cos(twist) * (t < .3))))
            lock(part, points, .050, .013, "tail", weight, steps=17, root=.45, tip=2.6,
                 center=lambda t, size=length: center[round(t * size * 40)])


def bob_short(part, chains) -> None:
    """Chin-length hair that falls straight from the top of the head."""
    joints = {}
    for side in (1, -1):
        for place, around in (("Side", 92), ("Back", 150)):
            line = [scalp(side * around, 0, 1.12), *(scalp(side * around, 0, g) - Vector((0, 0, d)) for g, d in ((1.14, .07), (1.02, .145)))]
            names = chains.add(f"J_Sec_{'L' if side > 0 else 'R'}_Bob{place}", line, stiffness=1.3, drag=.5, radius=.015)
            joints[side * around % 360] = chain_weight(names, line)
    for layer, count, low, grow in ((0, 15, 1.300, 1.10), (1, 14, 1.322, 1.135)):
        for i in range(count):
            around = 62 + (236 * (i + .5 * (layer == 0)) / (count - (layer == 1)))
            back = max(0, -math.cos(math.radians(around)))
            finish = scalp(around, 0, grow - .07 - .12 * back)
            finish.z = low + .006 * ((i * 7) % 3) + .010 * back
            near = min(joints, key=lambda j: abs((j - around + 180) % 360 - 180))
            lock(part, [scalp(around, 82, 1.03 + .01 * layer), scalp(around, 50, grow - .03), scalp(around, 12, grow), scalp(around, -16, grow + .02), finish],
                 .062, .011, weight=joints[near], steps=13, root=.5, tip=5, end=.16)


def scalp_layer(part: Part, surfaces) -> None:
    """Thin colored layer on the head, so that no skin shows between the locks."""
    points, faces = [], []
    for obj in surfaces:
        start = len(points)
        points += [v.co.copy() for v in obj.data.vertices]
        faces += [[start + v for v in p.vertices] for p in obj.data.polygons]
    tree = BVHTree.FromPolygons(points, faces)
    rows = 6 if part.simple else 9
    hairline = ((0, 47), (35, 42), (62, 26), (80, 8), (100, 2), (122, -34), (150, -54), (180, -64))
    grid = []
    for i in range(rows):
        row = []
        for k in range(36):
            around = 10 * k
            low = float(np.interp(min(around, 360 - around), *zip(*hairline)))
            aim = scalp(around, low + (89.5 - low) * i / (rows - 1)) - CENTER
            hit = tree.ray_cast(CENTER + aim * 2, -aim)[0]
            reach = min((hit - CENTER).length, aim.length * 1.05) if hit else aim.length
            row.append(CENTER + aim.normalized() * (reach + .0022))
        grid.append(row)
    part.grid(grid, "scalp", still)


def ties(part: Part, kind: str) -> None:
    """Ribbon or bow at both ponytails."""
    for side in (1, -1):
        tie = mirror(TIE + Vector((.008, -.022, .002)), side)
        right, up = Vector((1, side * .55, -side * .18)), Vector((side * .18, -.12, 1))
        if kind == "ribbon_black":
            path = [mirror(TIE + Vector(p), side) for p in ((-.012, 0, -.006), (.014, .004, .004))]
            rows = [[p + Vector((0, math.cos(a) * .024, math.sin(a) * .024)) for a in (2 * math.pi * k / 12 for k in range(12))]
                    for p in (path[0], (path[0] + path[1]) / 2, path[1])]
            part.grid(rows, "ribbon", still)
            bow(part, tie, right, up, .085, "ribbon", still, tails=.085)
        else:
            out = right.normalized().cross(up.normalized()).normalized()
            bow(part, tie + out * .014, right, up, .056, "bow", still)


def glasses(part: Part) -> None:
    for side in (1, -1):
        center = Vector((side * .039, -.085, 1.394))
        rows = []
        for k in range(25):
            a = 2 * math.pi * k / 24
            at = center + Vector((math.copysign(abs(math.cos(a)) ** .75, math.cos(a)) * .0285, .010 * (side * math.cos(a)) ** 2 + .006 * side * math.cos(a), math.copysign(abs(math.sin(a)) ** .75, math.sin(a)) * .0205))
            away = (at - center).normalized()
            rows.append([at + away * .0013 * math.cos(b) + Vector((0, -1, 0)) * .0013 * math.sin(b) for b in (2 * math.pi * j / 5 for j in range(5))])
        part.grid(rows, "frame", still)
        for path in ([(side * .0108, -.0805, 1.398), (0, -.0845, 1.401)], [(side * .0655, -.0745, 1.400), (side * .0775, -.042, 1.401), (side * .087, .010, 1.400)]):
            path = [Vector(p) for p in path]
            part.grid([[p + Vector((.0011 * math.cos(b), 0, .0013 * math.sin(b))) for b in (2 * math.pi * j / 5 for j in range(5))] for p in path], "frame", still)


PARTS = {"bangs_soft": bangs_soft, "bangs_layered": bangs_layered, "bangs_side": bangs_side, "twin_tails_long": twin_tails_long, "bob_short": bob_short}


def hair_texture(base: str, shade: str, tips: str | None) -> np.ndarray:
    sheet = np.ones((HAIR_SIZE, HAIR_SIZE, 4))
    for name in ("lock", "tail"):
        left, bottom, width, height = HAIR_AREAS[name]
        u, v = np.meshgrid(np.linspace(0, 1, width), np.linspace(0, 1, height))
        rng = np.random.default_rng(5)
        fine = np.repeat(rng.uniform(-1, 1, (1, width // 8)), 8, axis=1)
        wide = np.repeat(rng.uniform(-1, 1, (1, width // 32)), 32, axis=1)
        kernel = np.ones(9) / 9
        streak = np.convolve((fine * .5 + wide * .5)[0], kernel, "same")[None] * (.6 + .4 * soft_noise(u.shape, 128, 2))
        dark = .55 * smoothstep(.72, 1.0, v) + .30 * smoothstep(.10, -.25, v) + .26 * np.clip(streak, 0, 1) + .50 * np.maximum(smoothstep(.07, 0, u), smoothstep(.60, .67, u))
        color = rgb(base) * (1 - dark[..., None]) + rgb(shade) * dark[..., None]
        color = color + np.clip(-streak, 0, 1)[..., None] * .07
        if tips and name == "tail":
            mix = smoothstep(.56, .14, v + streak * .10)[..., None]
            color = color * (1 - mix) + (rgb(tips) + np.clip(-streak, 0, 1)[..., None] * .05) * mix
        gloss = np.exp(-((v - (.63 if name == "lock" else .80) - .03 * streak) / .035) ** 2) * (.35 + .65 * np.clip(.5 - streak, 0, 1))
        color = color + (1 - color) * (gloss * .38)[..., None]
        sheet[bottom:bottom + height, left:left + width, :3] = color
    left, bottom, width, height = HAIR_AREAS["scalp"]
    sheet[bottom:bottom + height, left:left + width, :3] = rgb(base) * .6 + rgb(shade) * .4
    return sheet
