# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build one character from its recipe: blender -b -P build_character.py -- <recipe.json>"""
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import addon_utils
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
import character_hair as hair  # noqa: E402
import character_outfit as outfit  # noqa: E402
from character_mesh import HAIR_AREAS, HAIR_SIZE, OUTFIT_AREAS, OUTFIT_SIZE, SITTING, Part, WeightSource, image, read, rgb  # noqa: E402
from nd_paths import ROOT  # noqa: E402

BODIES = {"student_girl": {"file": "art/characters/bases/test/girl_test.vrm", "height": 1.535, "outfits": {"uniform_girl": outfit.uniform_girl}}}
EYES = {"amber": ("#7A3A14", "#D9902F", "#FFD88A"), "green": ("#1D4A3C", "#4FA37C", "#BDEBC8"), "violet": ("#3B2C63", "#8068B8", "#D3C2F2"),
        "brown": ("#3A2018", "#8A5638", "#E0B088")}
HAIR_COLORS = {"coral_red": ("#EE6A5B", "#C94A4B", "#F58F98", "#A9483F"), "ink_blue": ("#3C4668", "#262C47", None, "#2F3650"),
               "chestnut": ("#8A5A44", "#5F3A30", None, "#6B4536")}
BOWS = {"bow_red": "#A52A43"}
FACES = {"standard": {}, "soft": {"eye": 1.05, "tilt": .0006, "chin": -.0008}, "calm": {"eye": .88, "tilt": -.0020, "jaw": -.0035, "chin": -.0025}}
SKIN_SHADE, LINE = (.93, .70, .66), (.050, .016, .020)


class Chains:
    """New joints for moving hair."""

    def __init__(self, armature):
        self.armature, self.chains = armature, []

    def add(self, name, points, stiffness, drag, radius) -> list:
        names = [f"{name}_{i + 1:02d}" for i in range(len(points) - 1)]
        self.chains.append((names, f"{name}_end", [Vector(p) for p in points], stiffness, drag, radius))
        return names

    def create(self) -> None:
        bpy.context.view_layer.objects.active = self.armature
        bpy.ops.object.mode_set(mode="EDIT")
        bones = self.armature.data.edit_bones
        for names, end, points, *_ in self.chains:
            parent = bones[hair.HEAD]
            for name, head, tail in zip([*names, end], points, [*points[1:], points[-1] * 2 - points[-2]]):
                bone = bones.new(name)
                bone.head, bone.tail, bone.parent = head, tail if name != end else head + (tail - head) * .3, parent
                parent = bone
        bpy.ops.object.mode_set(mode="OBJECT")
        ext = self.armature.data.vrm_addon_extension.spring_bone1
        groups = [g.uuid for g in ext.collider_groups]
        for names, end, _, stiffness, drag, radius in self.chains:
            spring = ext.springs.add()
            spring.vrm_name = names[0]
            for name in [*names, end]:
                joint = spring.joints.add()
                joint.node.bone_name = name
                joint.stiffness, joint.drag_force, joint.hit_radius = stiffness, drag, radius
                joint.gravity_power, joint.gravity_dir = .12, (0, 0, -1)
            for uuid in groups:
                spring.collider_groups.add().collider_group_uuid = uuid


def clean_rig(armature) -> None:
    """Remove the joints of the old hair and coat, and place the skirt joints for the new skirt."""
    springs = armature.data.vrm_addon_extension.spring_bone1.springs
    unused = ("J_Sec_Hair", "J_Sec_L_Coat", "J_Sec_R_Coat", "J_Sec_L_Bust", "J_Sec_R_Bust", "J_Sec_L_Tops", "J_Sec_R_Tops")
    for i in reversed(range(len(springs))):
        if any(j.node.bone_name.startswith(unused) for j in springs[i].joints):
            springs.remove(i)
    for spring in springs:  # What is left moves the skirt.
        spring.center.bone_name = ""  # With the hips as center, the skirt would ignore walking and turning.
        for joint in spring.joints:
            joint.stiffness, joint.drag_force, joint.gravity_power = 1.2, .4, .05
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode="EDIT")
    bones = armature.data.edit_bones
    for bone in [b for b in bones if b.name.startswith(unused)]:
        bones.remove(bone)
    for side, sign in (("L", 1), ("R", -1)):
        for place, around in (("Front", 30), ("Side", 90), ("Back", 150)):
            points = []
            for z in (.865, .70, outfit.HEM):
                ring = outfit.ring(outfit.SKIRT, z, 0, 72)
                points.append(Vector(min(ring, key=lambda p: abs((outfit.angle_point(p[0], p[1]) - around * sign + 180) % 360 - 180))))
            for name, head, tail in ((f"{place}_01", points[0], points[1]), (f"{place}_end_01", points[1], points[2]),
                                     (f"{place}_end_01_end", points[2], points[2] + (points[2] - points[1]) * .3)):
                bone = bones[f"J_Sec_{side}_Skirt{name}"]
                bone.use_connect = False
                bone.head, bone.tail = head, tail
    bpy.ops.object.mode_set(mode="OBJECT")


def material(name, texture, shade, alpha="OPAQUE", outline=.0006, double=False, toony=.90, shift=-.05):
    result = bpy.data.materials.new(name)
    tool = result.vrm_addon_extension.mtoon1
    tool.enabled = True
    look = tool.extensions.vrmc_materials_mtoon
    tool.pbr_metallic_roughness.base_color_texture.index.source = texture
    look.shade_multiply_texture.index.source = texture
    look.shade_color_factor = shade
    look.shading_toony_factor, look.shading_shift_factor, look.gi_equalization_factor = toony, shift, .9
    tool.alpha_mode, tool.double_sided = alpha, double
    if outline:
        look.outline_width_mode, look.outline_width_factor = "worldCoordinates", outline
        look.outline_color_factor, look.outline_lighting_mix_factor = LINE, 1
    return result


def find(obj, key):
    return next(i for i, s in enumerate(obj.material_slots) if key in s.material.name)


def base_image(obj, key):
    slot = obj.material_slots[find(obj, key)].material
    return slot.vrm_addon_extension.mtoon1.pbr_metallic_roughness.base_color_texture.index.source


def tint(pixels, dark, middle, light):
    """Recolor by brightness."""
    value = pixels[..., :3].mean(-1)
    seen = pixels[..., 3] > .5
    low, high = np.percentile(value[seen], (3, 97))
    value = np.clip((value - low) / (high - low), 0, 1)
    result = pixels.copy()
    for c in range(3):
        result[..., c] = np.interp(value, (0, .5, 1), (rgb(dark)[c], rgb(middle)[c], rgb(light)[c]))
    return result


def move_uv(obj, slots, area, size) -> None:
    layer, left, bottom, width, height = obj.data.uv_layers[0].data, *area
    for face in obj.data.polygons:
        if face.material_index in slots:
            for i in face.loop_indices:
                u, v = layer[i].uv
                layer[i].uv = ((left + u * width) / size[0], (bottom + v * height) / size[1])


def merge_face(face, body, recipe):
    """Put the eight face materials and the body skin into two textures."""
    skin = np.ones((2048, 2048, 4))
    for obj, key, area in ((face, "Face_00_SKIN", (0, 0, 1024, 1024)), (body, "Body_00_SKIN", (1024, 0, 1024, 1024)),
                           (face, "FaceMouth", (0, 1024, 512, 512)), (face, "EyeWhite", (1024, 1024, 1024, 512))):
        left, bottom, width, height = area
        pixels = read(base_image(obj, key), width, height)
        pixels[..., 3] = 1
        skin[bottom:bottom + height, left:left + width] = pixels
        move_uv(obj, {find(obj, key)}, area, (2048, 2048))
    detail = np.zeros((1024, 2048, 4))
    brow = HAIR_COLORS[recipe["hair_color"]][3]
    for key, area in (("EyeIris", (0, 512, 1024, 512)), ("EyeHighlight", (0, 0, 1024, 512)), ("FaceBrow", (1024, 0, 1024, 256)),
                      ("FaceEyelash", (1024, 256, 1024, 256)), ("FaceEyeline", (1024, 512, 1024, 256))):
        left, bottom, width, height = area
        pixels = read(base_image(face, key), width, height)
        if key == "EyeIris":
            pixels = tint(pixels, *EYES[recipe["eyes"]])
        elif key == "FaceBrow":
            pixels[..., :3] = rgb(brow)
        elif key == "EyeHighlight":
            pixels[..., :3] = pixels[..., :3].max(-1, keepdims=True)
        detail[bottom:bottom + height, left:left + width] = pixels
        move_uv(face, {find(face, key)}, area, (2048, 1024))
    skin_material = material("M_Char_Skin", image("T_CharSkin_BaseColor", skin), SKIN_SHADE)
    detail_material = material("M_Char_FaceDetail", image("T_CharFaceDetail_BaseColor", detail), (1, 1, 1), "BLEND", 0)
    solid = {find(face, k) for k in ("Face_00_SKIN", "FaceMouth", "EyeWhite")}
    index = [0 if p.material_index in solid else 1 for p in face.data.polygons]
    face.data.materials.clear()
    face.data.materials.append(skin_material)
    face.data.materials.append(detail_material)
    face.data.polygons.foreach_set("material_index", index)
    return skin_material


def shape_face(face, settings) -> None:
    """Move the eyes, jaw and chin. Every expression gets the same change, so they keep working."""
    eye, tilt, jaw, chin = (settings.get(k, d) for k, d in (("eye", 1), ("tilt", 0), ("jaw", 0), ("chin", 0)))
    keys = face.data.shape_keys.key_blocks
    count = len(face.data.vertices)
    for key in keys:
        points = np.empty(count * 3)
        key.data.foreach_get("co", points)
        points = points.reshape(-1, 3)
        x, y, z = points.T.copy()
        side = np.sign(x)
        dx, dz = np.abs(x) - .037, z - 1.400
        near = np.exp(-(dx ** 2 + dz ** 2) / (2 * .024 ** 2)) * (y < .0)
        points[:, 0] += side * dx * (eye - 1) * near
        points[:, 2] += dz * (eye - 1) * near + tilt * near * np.clip(dx / .02, -1, 1)
        low = np.clip((1.385 - z) / .05, 0, 1) * (y < .02)
        points[:, 0] += side * jaw * low * np.clip(np.abs(x) / .05, 0, 1)
        points[:, 2] += chin * np.clip((1.345 - z) / .03, 0, 1) * (y < .0)
        key.data.foreach_set("co", points.ravel())
    face.data.vertices.foreach_set("co", [c for p in keys[0].data for c in p.co])
    face.data.update()


def trim_body(body, skin_material) -> None:
    """Keep visible skin. Turn the skin of the lower legs into socks and that of the hips into shorts. Keep the scalp."""
    skin, scalp = find(body, "Body_00_SKIN"), find(body, "HairBack")
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    uv = mesh.loops.layers.uv.active
    for height in (.055, .430, .600, .860):
        bmesh.ops.bisect_plane(mesh, geom=[*mesh.verts, *mesh.edges, *mesh.faces], plane_co=(0, 0, height), plane_no=(0, 0, 1))
    part = Part(OUTFIT_AREAS, OUTFIT_SIZE)
    remove = []
    for face in mesh.faces:
        c = face.calc_center_median()
        arm = abs(c.x) > .24
        if face.material_index == scalp:
            for loop in face.loops:
                u, v = loop[uv].uv
                left, bottom, width, height = HAIR_AREAS["scalp"]
                loop[uv].uv = ((left + u * width) / HAIR_SIZE, (bottom + v * height) / HAIR_SIZE)
            face.material_index = 1
        elif face.material_index != skin:
            remove.append(face)
        elif (abs(c.x) > .515) or (c.z > 1.245 and abs(c.x) < .075) or (not arm and .430 < c.z < .60):
            face.material_index = 0
        elif not arm and (.055 < c.z <= .430 or .60 <= c.z < .860):
            name = "sock" if c.z < .5 else "lining"
            face.material_index = 2
            for loop in face.loops:
                loop[uv].uv = part.uv(name, .5, .5)
        else:
            remove.append(face)
    bmesh.ops.delete(mesh, geom=remove, context="FACES")
    mesh.normal_update()
    split = [e for e in mesh.edges if len({f.material_index for f in e.link_faces}) > 1]
    bmesh.ops.split_edges(mesh, edges=split)
    for vert in mesh.verts:
        if vert.link_faces and vert.link_faces[0].material_index == 2:
            vert.co += vert.normal * (.0016 if vert.co.z < .5 else .003)
    index = [f.material_index for f in mesh.faces]
    mesh.to_mesh(body.data)
    mesh.free()
    body.data.materials.clear()
    for m in (skin_material, bpy.data.materials["M_Char_Hair"], bpy.data.materials["M_Char_Outfit"]):
        body.data.materials.append(m)
    body.data.polygons.foreach_set("material_index", index)  # Clearing the materials resets it.


def resize(armature, meshes, factor: float) -> None:
    matrix = Matrix.Scale(factor, 4)
    armature.data.transform(matrix)
    for obj in meshes:
        obj.data.transform(matrix, shape_keys=True)
    for collider in armature.data.vrm_addon_extension.spring_bone1.colliders:
        shape = collider.shape
        for form in (shape.sphere, shape.capsule):
            form.offset = [v * factor for v in form.offset]
            form.radius *= factor
        shape.capsule.tail = [v * factor for v in shape.capsule.tail]


def build(recipe: dict, out: Path) -> dict:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("bl_ext.blender_org.vrm", default_set=True)
    base = BODIES[recipe["body"]]
    bpy.ops.import_scene.vrm(filepath=str(ROOT / base["file"]))
    armature = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    body, face, old_hair = (bpy.data.objects[n] for n in ("Body", "Face", "Hair"))
    parents = {b.name: b.parent.name if b.parent else "" for b in armature.data.bones}
    source = SimpleNamespace(top=WeightSource(body, ["Tops_01_CLOTH_01"], parents), skin=WeightSource(body, ["Body_00_SKIN"], parents),
                             shoe=WeightSource(body, ["Shoes"], parents))
    bpy.data.objects.remove(old_hair)

    chains, simple = Chains(armature), recipe["level"] == "background"
    hair_part, outfit_part = Part(HAIR_AREAS, HAIR_SIZE, simple), Part(OUTFIT_AREAS, OUTFIT_SIZE, simple)
    base["outfits"][recipe["outfit"]](outfit_part, source)
    for name in recipe["hair"]:
        hair.PARTS[name](hair_part, chains)
    for name in recipe["accessories"]:
        hair.glasses(outfit_part) if name == "glasses" else hair.ties(outfit_part, name)
    bow_color = next((BOWS[a] for a in recipe["accessories"] if a in BOWS), outfit.COLORS["bow"])
    colors = HAIR_COLORS[recipe["hair_color"]]
    scalp_alpha = read(base_image(body, "HairBack"), *HAIR_AREAS["scalp"][2:])[..., 3]
    hair_material = material("M_Char_Hair", image("T_CharHair_BaseColor", hair.hair_texture(*colors[:3], scalp_alpha)), (.72, .55, .64), "MASK", outline=.0008, double=True)
    outfit_material = material("M_Char_Outfit", image("T_CharOutfit_BaseColor", outfit.outfit_texture(bow_color)), (.72, .70, .82), "MASK", double=True)

    clean_rig(armature)
    skin_material = merge_face(face, body, recipe)
    shape_face(face, FACES[recipe["face"]])
    trim_body(body, skin_material)
    if simple:
        bpy.context.view_layer.objects.active = body
        modifier = body.modifiers.new("Simplify", "DECIMATE")
        modifier.ratio, modifier.use_symmetry = .45, True
        bpy.ops.object.modifier_move_to_index(modifier="Simplify", index=0)
        bpy.ops.object.modifier_apply(modifier="Simplify")
    chains.create()
    meshes = [face, body, hair_part.build("HairParts", hair_material), outfit_part.build("OutfitParts", outfit_material)]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes[1:]:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    extra = armature.data.vrm_addon_extension.vrm1.expressions.custom.add()
    extra.custom_name = "sitting"
    bind = extra.morph_target_binds.add()
    bind.node.mesh_object_name, bind.index, bind.weight = body.name, SITTING, 1
    factor = recipe["height_m"] / base["height"]
    resize(armature, [face, body], factor)

    meta = armature.data.vrm_addon_extension.vrm1.meta
    meta.vrm_name = recipe["id"]
    meta.authors.clear()
    meta.authors.add().value = "Nihongo Days"
    meta.avatar_permission, meta.commercial_usage = "onlySeparatelyLicensedPerson", "corporation"
    meta.allow_redistribution, meta.modification, meta.credit_notation = False, "prohibited", "unnecessary"
    meta.thumbnail_image = None
    out.mkdir(parents=True, exist_ok=True)
    name = recipe["id"].split(".")[-1]
    for block in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for item in [i for i in block if i.users == 0]:
            block.remove(item)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{name}.blend"))
    assert bpy.ops.export_scene.vrm(filepath=str(out / f"{name}.vrm")) == {"FINISHED"}
    triangles = {o.name: {m.name: 0 for m in o.data.materials} for o in (face, body)}
    for obj in (face, body):
        for p in obj.data.polygons:
            triangles[obj.name][obj.data.materials[p.material_index].name] += len(p.vertices) - 2
    return {"triangles": sum(sum(t.values()) for t in triangles.values()), "parts": triangles}


if __name__ == "__main__":
    path = Path(sys.argv[sys.argv.index("--") + 1])
    print("BUILT", path.stem, json.dumps(build(json.loads(path.read_text(encoding="utf-8")), ROOT / "art/characters/test")))
