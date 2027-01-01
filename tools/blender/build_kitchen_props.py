# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the small things of the kitchen: appliances, pots, dishes, food, calendar, mat and bin.
Paint the textures first with home_materials.py and home_print.py.

blender --background --python-exit-code 1 --python tools/blender/build_kitchen_props.py [-- <id> ...]

Things that stand have their pivot on the surface below them. The calendar and the shopping list have it on the
surface behind them, at their middle. All food uses the printed texture, so a full table needs few draw calls.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mathutils import Matrix  # noqa: E402

import home_materials as shared  # noqa: E402
import nd_build as build  # noqa: E402
from build_home_furniture import mirrored  # noqa: E402
from build_kitchen_furniture import DARK, METAL, WHITE, bowl_profile  # noqa: E402
from build_school_furniture import tube  # noqa: E402
from build_small_props import FRONT, block, printed, turned  # noqa: E402
from home_parts import boards, build_all, colliders, finish, span, surface  # noqa: E402
from home_print import project  # noqa: E402


def food(profile, region, target, origin=(0, 0, 0), direction=(0, 0, 1), sides=16):
    obj = build.lathe("Food", profile, target, origin, direction, sides)
    build.soften(obj, 0)
    project(obj, region)
    return obj


def moved(obj, position, turn=0.0):
    obj.data.transform(Matrix.Translation(position) @ Matrix.Rotation(math.radians(turn), 4, "Z"))
    return obj


def ball(radius, squash=1.0, steps=6):
    """Profile of a ball that stands on z = 0."""
    return [(radius * math.sin(a), radius * squash * (1 - math.cos(a))) for a in
            (math.pi * (0.06 + 0.88 * k / steps) for k in range(steps + 1))]


def bounds_collider(name, target):
    points = [o.matrix_world @ v.co for o in target.objects if o.name.startswith("SM_") for v in o.data.vertices]
    colliders(name, [span(*(tuple(f(p[i] for p in points) for i in range(3)) for f in (min, max)))], target)


def rounded_block(low, high, radius, target):
    """A box with round upright corners and plain edges at the top and bottom."""
    outline = [(x + radius * math.cos(a), y + radius * math.sin(a)) for q, (x, y) in enumerate((
        (high[0] - radius, high[1] - radius), (low[0] + radius, high[1] - radius), (low[0] + radius, low[1] + radius),
        (high[0] - radius, low[1] + radius))) for a in (math.pi / 2 * (q + k / 5) for k in range(6))]
    return build.prism("Block", outline, low[2], high[2], target, "z")


def rice_cooker(name, target):
    half, split, high = 0.125, 0.140, 0.205
    wall = 0.028
    body = surface(rounded_block((-half, -half, 0.006), (half, half + 0.02, split), 0.045, target), WHITE, bevel=0.005)
    foot = boards([span((-half + 0.03, -half + 0.03, 0), (half - 0.03, half - 0.01, 0.008))], target, DARK, 0.002)
    panel = boards([span((-0.055, -half - 0.003, 0.045), (0.055, -half + 0.004, 0.105))], target, DARK, 0.003)
    button = boards([span((-0.020, -half - 0.007, 0.055), (0.020, -half - 0.001, 0.071))], target, "M_Paint_Green", 0.002)
    pot = turned([(half - wall, split - 0.002), (half - wall, split + 0.004), (half - wall - 0.008, split + 0.004),
                  (half - wall - 0.010, split - 0.001)], target, METAL, (0, 0.005, 0), sides=24)
    rice = food([(0.086, split - 0.004), (0.060, split + 0.003), (0.015, split + 0.005)], "rice", target, (0, 0.005, 0), sides=20)
    finish([body, foot, panel, button, pot, rice], f"SM_{name}_LOD0")
    lid = surface(rounded_block((-half, -half, split + 0.005), (half, half + 0.02, high - 0.022), 0.045, target), WHITE, bevel=0.005)
    vent = boards([span((-0.022, 0.050, high - 0.002), (0.022, 0.085, high + 0.006))], target, DARK, 0.003)
    grip = boards([span((-0.030, -half - 0.006, split + 0.014), (0.030, -half + 0.006, split + 0.030))], target, METAL, 0.003)
    crown = surface(rounded_block((-half + 0.014, -half + 0.014, high - 0.030), (half - 0.014, half + 0.006, high), 0.035, target), WHITE,
                    bevel=0.008, segments=3)
    finish([lid, crown, vent, grip], f"SM_{name}_Lid_LOD0", (0, half + 0.01, split + 0.006))
    colliders(name, [span((-half, -half, 0), (half, half + 0.02, high))], target)


def microwave(name, target):
    half, front, back, high, wall = 0.23, -0.150, 0.155, 0.27, 0.014
    door = 0.105  # The door ends here, and the controls start.
    shell = mirrored((half - wall, front, 0.012), (half, back, high))
    shell += [span((-half + wall, front, 0.012), (half - wall, back, 0.012 + wall)), span((-half + wall, front, high - wall), (half - wall, back, high)),
              span((-half + wall, back - wall, 0.012 + wall), (half - wall, back, high - wall)),
              span((door + 0.006, front - 0.022, 0.012 + wall), (half - wall, back - wall, high - wall))]
    plate = turned([(0.105, 0.030), (0.118, 0.034), (0.118, 0.037), (0.100, 0.034)], target, "M_Glass_Frosted", (-0.055, 0, 0), sides=24)
    feet = boards([span((x - 0.015, y - 0.015, 0), (x + 0.015, y + 0.015, 0.014)) for x in (-0.19, 0.19) for y in (-0.11, 0.11)],
                  target, DARK, 0)
    clock = boards([span((0.125, front - 0.0245, 0.195), (0.203, front - 0.020, 0.228))], target, DARK, 0.001)
    dials = [turned([(0.021, 0), (0.020, 0.012), (0.017, 0.015)], target, METAL, (0.164, front - 0.021, z), FRONT, 18) for z in (0.145, 0.082)]
    finish([boards(shell, target, WHITE, 0.004, 2), plate, feet, clock, *dials], f"SM_{name}_LOD0")
    low, top, y = 0.016, high - 0.004, front - 0.022
    frame = boards([span((-half, y, low), (door, front - 0.002, top))], target, WHITE, 0.005, 2)
    pane = boards([span((-half + 0.035, y - 0.003, low + 0.040), (door - 0.045, y + 0.004, top - 0.040))], target, DARK, 0.002)
    grip = boards([span((door - 0.026, y - 0.026, low + 0.035), (door - 0.014, y - 0.016, top - 0.035)),
                   *(span((door - 0.024, y - 0.020, z), (door - 0.016, y + 0.002, z + 0.012)) for z in (low + 0.045, top - 0.057))],
                  target, METAL, 0.002)
    finish([frame, pane, grip], f"SM_{name}_Door_LOD0", (-half, front, low))
    colliders(name, [span((-half, front - 0.022, 0), (half, back, high))], target)


def kettle(name, target):
    body = turned([(0.078, 0), (0.092, 0.010), (0.096, 0.045), (0.086, 0.085), (0.058, 0.112), (0.046, 0.116)], target, "M_Paint_Red", sides=28)
    lid = turned([(0.048, 0.114), (0.046, 0.120), (0.020, 0.128), (0.010, 0.129)], target, "M_Paint_Red", sides=24)
    knob = turned([(0.007, 0.127), (0.007, 0.134), (0.013, 0.139), (0.012, 0.149), (0.006, 0.152)], target, DARK, sides=14)
    spout = tube([(-0.070, 0, 0.052), (-0.125, 0, 0.082), (-0.150, 0, 0.120)], target, 0.013, 0.02, 10, "M_Paint_Red")
    handle = tube([(-0.062, 0, 0.100), (-0.062, 0, 0.205), (0.062, 0, 0.205), (0.062, 0, 0.100)], target, 0.005, 0.05, 8)
    grip = tube([(-0.034, 0, 0.205), (0.034, 0, 0.205)], target, 0.010, 0.01, 10, DARK)
    finish([body, lid, knob, spout, handle, grip], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def pot(name, target):
    radius, high = 0.092, 0.085
    body = turned([(radius - 0.008, 0), (radius, 0.008), (radius, high), (radius + 0.004, high + 0.002), (radius - 0.003, high + 0.002),
                   (radius - 0.004, 0.012), (radius - 0.014, 0.005)], target, METAL, sides=28)
    soup = food([(radius - 0.002, 0.050), (radius - 0.002, 0.056)], "miso", target, sides=20)
    handle = boards([span((-0.011, -0.245, high - 0.020), (0.011, -radius + 0.004, high - 0.006))], target, DARK, 0.005, 2)
    finish([body, soup, handle], f"SM_{name}_LOD0")
    lid = turned([(radius + 0.002, high + 0.003), (radius + 0.002, high + 0.006), (0.060, high + 0.018), (0.012, high + 0.023)], target, METAL, sides=28)
    knob = turned([(0.007, high + 0.021), (0.007, high + 0.030), (0.015, high + 0.035), (0.014, high + 0.044), (0.007, high + 0.047)], target,
                  DARK, sides=14)
    finish([lid, knob], f"SM_{name}_Lid_LOD0", (0, 0, high + 0.003))
    bounds_collider(name, target)


def dish_rack(name, target):
    half_x, half_y = 0.20, 0.15
    tray = boards([span((-half_x - 0.012, -half_y - 0.012, 0), (half_x + 0.012, half_y + 0.012, 0.008))], target, WHITE, 0.003)
    wires = []
    for z, radius in ((0.030, 0.003), (0.105, 0.004)):
        corners = [(-half_x, 0), (-half_x, -half_y), (half_x, -half_y), (half_x, half_y), (-half_x, half_y), (-half_x, 0.0005)]
        wires.append(tube([(x, y, z) for x, y in corners], target, radius, 0.03, 6))
    for x in (-half_x + 0.035, half_x - 0.035):
        for y in (-half_y, half_y):
            wires.append(tube([(x, y, 0.006), (x, y, 0.105)], target, 0.003, 0.01, 5))
    wires += [tube([(-half_x + 0.045 + 0.035 * k, -half_y, 0.030), (-half_x + 0.045 + 0.035 * k, half_y, 0.030)], target, 0.0022, 0.01, 5)
              for k in range(9)]
    dishes = []
    for k, radius in enumerate((0.105, 0.105, 0.085)):  # Plates stand upright and lean a little.
        plate = turned([(radius * 0.60, 0), (radius, 0.010), (radius, 0.013), (radius * 0.60, 0.004)], target, WHITE, sides=24)
        plate.data.transform(Matrix.Translation((-0.145 + k * 0.045, 0, 0.031 + radius)) @ Matrix.Rotation(math.radians(80), 4, "Y"))
        dishes.append(plate)
    cup = turned([(0.033, 0), (0.033, 0.070), (0.026, 0.078)], target, WHITE, (0.10, -0.06, 0.033), sides=18)
    bowl = turned([(0.056, 0), (0.053, 0.020), (0.040, 0.042), (0.024, 0.048), (0.024, 0.054)], target, "M_Accent_Wine", (0.10, 0.065, 0.033), sides=20)
    finish([tray, *wires, *dishes, cup, bowl], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def bowl_rice(name, target):
    bowl = turned(bowl_profile(0.058, 0.055, 0.024), target, WHITE, sides=18)
    rice = food([(0.050, 0.036), (0.052, 0.048), (0.042, 0.062), (0.022, 0.071), (0.006, 0.073)], "rice", target, sides=14)
    finish([bowl, rice], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def bowl_soup(name, target):
    bowl = turned(bowl_profile(0.056, 0.058, 0.026), target, "M_Accent_Wine", sides=16)
    pieces = [bowl, food([(0.049, 0.040), (0.051, 0.045)], "miso", target, sides=14)]
    for x, y, turn in ((-0.016, 0.010, 20), (0.014, 0.016, -15), (0.004, -0.018, 40)):
        pieces.append(moved(printed(block((-0.007, -0.007, 0.040), (0.007, 0.007, 0.049), target), "rice", bevel=0), (x, y, 0), turn))
    for x, y, turn in ((-0.026, -0.014, 0), (0.028, -0.006, 50), (-0.006, 0.030, 10)):
        pieces.append(moved(printed(block((-0.005, -0.003, 0.040), (0.005, 0.003, 0.0475), target), "leaf", bevel=0), (x, y, 0), turn))
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def plate(radius, target, sides=20):
    return turned([(radius * 0.55, 0), (radius * 0.60, 0.004), (radius, 0.016), (radius, 0.019), (radius * 0.66, 0.008), (radius * 0.20, 0.007)],
                  target, WHITE, sides=sides)


def plate_fish(name, target):
    """A piece of grilled salmon with its silver skin on one long side."""
    outline = [(-0.068, -0.014), (-0.040, -0.026), (0.010, -0.026), (0.056, -0.012), (0.066, 0.004), (0.040, 0.016), (-0.010, 0.016), (-0.056, 0.008)]
    fish = build.prism("Fish", outline, 0.0065, 0.027, target, "z")
    skin = build.prism("Skin", [(-0.057, 0.0085), (-0.010, 0.0165), (0.040, 0.0165), (0.066, 0.0045), (0.068, 0.0090), (0.041, 0.0215), (-0.011, 0.0215),
                                (-0.060, 0.0130)], 0.0070, 0.0265, target, "z")
    pieces = [plate(0.100, target), printed(fish, "salmon_long", bevel=0.004), printed(skin, "stone_long", bevel=0)]
    pieces.append(food([(0.016, 0.006), (0.014, 0.018), (0.005, 0.026)], "rice", target, (0.052, -0.042, 0), sides=10))
    pieces.append(moved(printed(build.prism("Leaf", [(-0.022, 0), (0, -0.015), (0.022, 0), (0, 0.015)], 0.0080, 0.0100, target, "z"), "leaf", bevel=0),
                        (-0.045, 0.044, 0.002), 25))
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def plate_egg(name, target):
    """Slices of rolled omelet."""
    pieces = [plate(0.085, target)]
    for k in range(4):
        part = printed(block((-0.011, -0.021, 0.0065), (0.011, 0.021, 0.0345), target), "egg", bevel=0.005)
        pieces.append(moved(part, (-0.038 + 0.0245 * k, 0.002 * (k % 2), 0.0005), 4 - 3 * k))
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def cup_tea(name, target):
    cup = turned([(0.022, 0), (0.024, 0.004), (0.033, 0.014), (0.036, 0.075), (0.0325, 0.075), (0.029, 0.018), (0.012, 0.012)], target, "M_Paint_Sage",
                 sides=20)
    tea = food([(0.0315, 0.060), (0.0325, 0.064)], "tea", target, sides=16)
    finish([cup, tea], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def chopsticks(name, target):
    """A pair on its rest. The tips point to the left, as on a Japanese table."""
    pieces = [surface(block((-0.108, -0.016, 0), (-0.094, 0.016, 0.009), target), WHITE, bevel=0.003, segments=2)]
    for y in (-0.005, 0.005):
        pieces.append(food([(0.0013, 0), (0.0038, 0.145), (0.0038, 0.215)], "brown_long", target, (-0.118, y * 0.8, 0.0110),
                           (1, 0.02 * (1 if y > 0 else -1), -0.0335), 6))
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def bowl_fruit(name, target):
    """Mandarins and apples."""
    wood = turned([(0.060, 0), (0.062, 0.008), (0.105, 0.030), (0.130, 0.068), (0.124, 0.070), (0.098, 0.036), (0.050, 0.014)], target, "M_Wood_Light",
                  sides=28, scale=shared.WOOD_SCALE)
    pieces = [wood]
    for x, y, z, region, radius in ((-0.052, -0.040, 0.024, "orange", 0.034), (0.030, -0.058, 0.026, "orange", 0.033), (0.064, 0.014, 0.027, "tomato", 0.038),
                                    (-0.012, 0.054, 0.025, "orange", 0.034), (-0.072, 0.030, 0.034, "tomato", 0.036), (0.002, -0.004, 0.066, "orange", 0.034)):
        squash = 0.84 if region == "orange" else 0.94
        pieces.append(food(ball(radius, squash), region, target, (x, y, z), sides=14))
        tip = z + radius * squash * 1.97
        pieces.append(food([(0.0045, -0.002), (0.0030, 0.003)], "leaf", target, (x, y, tip), sides=6) if region == "orange"
                      else food([(0.0018, -0.004), (0.0018, 0.011)], "brown", target, (x, y, tip), (0.25, 0.1, 1), 5))
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def milk(name, target):
    half, shoulder, roof = 0.035, 0.145, 0.178
    body = printed(block((-half, -half, 0), (half, half, shoulder), target), "milk", FRONT, "white_long", bevel=0)
    top = printed(build.prism("Roof", [(-half + 0.0004, shoulder - 0.001), (half - 0.0004, shoulder - 0.001), (0.002, roof), (-0.002, roof)],
                              -half + 0.0004, half - 0.0004, target), "navy", bevel=0)
    fin = printed(block((-half, -0.0022, roof - 0.003), (half, 0.0022, roof + 0.018), target), "navy", bevel=0.0005)
    finish([body, top, fin], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def board_cutting(name, target):
    """A board with a knife and a cut tomato."""
    wood = boards([span((-0.17, -0.11, 0), (0.17, 0.11, 0.018))], target, "M_Wood_Light", 0.005)
    blade = surface(build.prism("Blade", [(-0.085, 0.0), (0.075, 0.0), (0.075, 0.040), (-0.050, 0.040)], 0.0185, 0.0205, target, "z"), METAL, bevel=0)
    handle = surface(block((0.072, 0.014, 0.0180), (0.180, 0.038, 0.0300), target), DARK, bevel=0.004, segments=1)
    pieces = [wood, moved(blade, (-0.02, 0.035, 0), 4), moved(handle, (-0.02, 0.035, 0), 4)]
    for x, y, height in ((-0.095, -0.045, 0.026), (-0.030, -0.052, 0.008), (0.028, -0.046, 0.008)):
        slice_ = [(0.022, 0.018), (0.029, 0.018 + height * 0.35), (0.027, 0.018 + height * 0.8), (0.022, 0.018 + height)]
        pieces.append(food(slice_, "tomato", target, (x, y, 0), sides=12))
    finish(pieces, f"SM_{name}_LOD0")
    bounds_collider(name, target)


def calendar(name, target):
    back = boards([span((-0.106, -0.0030, -0.151), (0.106, 0, 0.145))], target, "M_Paint_Sage", 0.001)
    page = printed(block((-0.100, -0.0060, -0.145), (0.100, 0, 0.145), target), "calendar", FRONT, "white", bevel=0)
    strip = boards([span((-0.108, -0.009, 0.132), (0.108, 0, 0.148))], target, "M_Metal_Satin", 0.002)
    hook = turned([(0.006, 0), (0.006, 0.010), (0.010, 0.013), (0.008, 0.016)], target, "M_Metal_Satin", (0, 0, 0.155), FRONT, 12)
    finish([back, page, strip, hook], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def shopping_list(name, target):
    sheet = printed(block((-0.048, -0.0012, -0.066), (0.048, 0, 0.066), target), "shopping", FRONT, "white", bevel=0)
    magnets = [food([(0.011, 0), (0.011, 0.006), (0.008, 0.008)], color, target, (x, -0.001, 0.054), FRONT, 14)
               for x, color in ((-0.032, "tomato"), (0.032, "orange"))]
    finish([sheet, *magnets], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def mat(name, target):
    def layer(inset, height, material):
        half_x, half_y, radius = 0.60 - inset, 0.225 - inset, 0.05 - inset * 0.5
        corners = [(half_x - radius, half_y - radius), (radius - half_x, half_y - radius), (radius - half_x, radius - half_y), (half_x - radius, radius - half_y)]
        outline = [(x + radius * math.cos(a), y + radius * math.sin(a)) for q, (x, y) in enumerate(corners)
                   for a in (math.pi / 2 * (q + k / 4) for k in range(5))]
        return surface(build.prism("Layer", outline, 0, height, target, "z"), material, shared.PAINT_SCALE, bevel=0.002, segments=2)

    finish([layer(0, 0.008, "M_Cloth_Green"), layer(0.035, 0.0100, "M_Cloth_Cream")], f"SM_{name}_LOD0")
    bounds_collider(name, target)


def waste_bin(name, target):
    half_x, half_y, high = 0.13, 0.17, 0.44
    body = surface(block((-half_x, -half_y, 0.012), (half_x, half_y, high), target), WHITE, bevel=0.022, segments=3)
    foot = boards([span((-half_x + 0.012, -half_y + 0.012, 0), (half_x - 0.012, half_y - 0.012, 0.016))], target, DARK, 0.002)
    pedal = boards([span((-0.035, -half_y - 0.035, 0.010), (0.035, -half_y + 0.020, 0.020))], target, METAL, 0.004, 2)
    finish([body, foot, pedal], f"SM_{name}_LOD0")
    lid = surface(block((-half_x - 0.004, -half_y - 0.004, high + 0.001), (half_x + 0.004, half_y + 0.004, high + 0.034), target), "M_Paint_Sage",
                  bevel=0.013, segments=3)
    finish([lid], f"SM_{name}_Lid_LOD0", (0, half_y + 0.004, high + 0.001))
    colliders(name, [span((-half_x, -half_y, 0), (half_x, half_y, high + 0.034))], target)


PREFIX = "nd.prop.home."
BUILDERS = {
    f"{PREFIX}rice_cooker": rice_cooker,
    f"{PREFIX}microwave": microwave,
    f"{PREFIX}kettle": kettle,
    f"{PREFIX}pot_cooking": pot,
    f"{PREFIX}dish_rack": dish_rack,
    f"{PREFIX}bowl_rice": bowl_rice,
    f"{PREFIX}bowl_soup": bowl_soup,
    f"{PREFIX}plate_fish": plate_fish,
    f"{PREFIX}plate_egg": plate_egg,
    f"{PREFIX}cup_tea": cup_tea,
    f"{PREFIX}chopsticks": chopsticks,
    f"{PREFIX}bowl_fruit": bowl_fruit,
    f"{PREFIX}milk_carton": milk,
    f"{PREFIX}board_cutting": board_cutting,
    f"{PREFIX}calendar_wall": calendar,
    f"{PREFIX}shopping_list": shopping_list,
    f"{PREFIX}mat_kitchen": mat,
    f"{PREFIX}bin_waste": waste_bin,
}

if __name__ == "__main__":
    build_all(BUILDERS)
