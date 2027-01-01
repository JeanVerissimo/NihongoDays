# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks the character recipes and builds them: blender -b -P test_character_kit.py"""
import hashlib
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import build_character as kit  # noqa: E402
import character_hair as hair  # noqa: E402
from nd_paths import ROOT  # noqa: E402

RECIPES = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "metadata/characters/recipes").glob("*.json"))}
LIMITS = {"main": (40000, 8), "background": (18000, 4)}
EXPRESSIONS = set(json.loads((ROOT / "tools/validate/standards.json").read_text(encoding="utf-8"))["expressions"])


def read_vrm(path: Path) -> tuple:
    data = path.read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + size]), data[28 + size:]


def values(model, binary, index) -> np.ndarray:
    """Positions stored by an accessor, full or sparse."""
    entry = model["accessors"][index]
    result = np.zeros((entry["count"], 3), "<f4")
    if "bufferView" in entry:
        view = model["bufferViews"][entry["bufferView"]]
        result = np.frombuffer(binary, "<f4", entry["count"] * 3, view.get("byteOffset", 0) + entry.get("byteOffset", 0)).reshape(-1, 3).copy()
    if "sparse" in entry:
        sparse = entry["sparse"]["values"]
        view = model["bufferViews"][sparse["bufferView"]]
        changed = np.frombuffer(binary, "<f4", entry["sparse"]["count"] * 3, view.get("byteOffset", 0) + sparse.get("byteOffset", 0))
        result[:len(changed) // 3] = changed.reshape(-1, 3)  # Only the size of the change matters here.
    return result


class RecipeTests(unittest.TestCase):
    def test_every_part_exists_and_fits(self):
        for name, recipe in RECIPES.items():
            with self.subTest(name):
                self.assertEqual(recipe["id"].split(".")[-1], name)
                self.assertIn(recipe["level"], LIMITS)
                self.assertIn(recipe["outfit"], kit.BODIES[recipe["body"]]["outfits"])
                self.assertIn(recipe["face"], kit.FACES)
                self.assertIn(recipe["eyes"], kit.EYES)
                self.assertIn(recipe["hair_color"], kit.HAIR_COLORS)
                self.assertLessEqual(set(recipe["hair"]), set(hair.PARTS))
                self.assertLessEqual(set(recipe["accessories"]), {"glasses", "ribbon_black", *kit.BOWS})

    def test_build_never_overwrites_the_vroid_export(self):
        for name, recipe in RECIPES.items():
            self.assertNotEqual(kit.places(recipe)[1] / f"{name}.vrm", ROOT / recipe.get("model", ""))

    def test_recipes_differ(self):
        looks = [json.dumps({k: v for k, v in r.items() if k != "id"}, sort_keys=True) for r in RECIPES.values()]
        self.assertEqual(len(looks), len(set(looks)))


@unittest.skipUnless(all((ROOT / b["file"]).is_file() for b in kit.BODIES.values()), "the base bodies are local files")
class BuildTests(unittest.TestCase):
    def test_build(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, recipe in RECIPES.items():
                with self.subTest(name):
                    if not (ROOT / recipe.get("model", "")).exists():
                        self.skipTest("the face of this character is a local file")
                    report = kit.build(recipe, Path(folder), Path(folder))
                    triangles, materials = LIMITS[recipe["level"]]
                    self.assertLessEqual(report["triangles"], triangles)
                    path = Path(folder) / f"{name}.vrm"
                    model, binary = read_vrm(path)
                    self.assertLessEqual(len(model["materials"]), materials)
                    vrm = model["extensions"]["VRMC_vrm"]
                    self.assertEqual(vrm["meta"]["authors"], ["Nihongo Days"])
                    self.assertEqual(vrm["meta"]["avatarPermission"], "onlySeparatelyLicensedPerson")
                    self.assertFalse(vrm["meta"]["allowRedistribution"])
                    for expression in EXPRESSIONS:
                        moved = 0
                        for bind in vrm["expressions"]["preset"][expression]["morphTargetBinds"]:
                            mesh = model["meshes"][model["nodes"][bind["node"]]["mesh"]]
                            moved = max([moved, *(np.abs(values(model, binary, p["targets"][bind["index"]]["POSITION"])).max()
                                                  for p in mesh["primitives"])])
                        self.assertGreater(moved, .001, expression)
                    self.assertIn("sitting", vrm["expressions"]["custom"])
                    skin = [p for m in model["meshes"] for p in m["primitives"] if model["materials"][p["material"]]["name"] == "M_Char_Skin"]
                    top = max(model["accessors"][p["attributes"]["POSITION"]]["max"][1] for p in skin)
                    self.assertAlmostEqual(top, recipe["height_m"], delta=.012)
                    springs = model["extensions"]["VRMC_springBone"]["springs"]
                    self.assertEqual(sum("Skirt" in model["nodes"][s["joints"][0]["node"]]["name"] for s in springs), 6)
                    if recipe["level"] == "background":  # The same recipe gives the same file again.
                        first = hashlib.sha256(path.read_bytes()).hexdigest()
                        kit.build(recipe, Path(folder), Path(folder))
                        self.assertEqual(first, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
