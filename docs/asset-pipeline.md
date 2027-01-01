# Asset Pipeline

How one asset gets from Blender to Unity. Environments and characters get their own pipelines in Phases 5B and 8. The rules themselves are in the [production standards](production-standards.md).

## Steps for a new asset

1. Create `metadata/assets/<id>.json` from the example in `tools/validate/examples.json`. Set the ID, category, `interactive`, `size_class`, source and export paths.
2. Create the `.blend`, by script with the helpers in `nd_build.py` or by hand. Put the asset in a collection named `SM_<Name>`.
3. Export it. The exporter runs every check first and writes nothing if one fails.
4. Render previews and look at them.
5. Open Unity. It imports the file, applies the import rules and links the shared materials.
6. Run the tests.

`blender` stands for the full path of `blender.exe`. Run everything from the repository root.

```sh
blender --background --python-exit-code 1 --python tools/blender/export_asset.py -- <id>
blender --background --python-exit-code 1 --python tools/blender/preview_asset.py -- <id>
blender --background --python-exit-code 1 --python tools/blender/test_blender_tools.py
python tools/validate/validate.py
```

Previews go to `renders/`, which Git ignores.

## What the exporter does

- Measures size, triangles, materials, textures and colliders, and writes them to the metadata file.
- Writes the FBX without a timestamp, local paths or embedded textures. Exporting an unchanged asset again gives an identical file, so a changed file always means a changed asset.
- Writes each material to `Assets/Art/Materials/<name>.ndmat`. If a shared material already exists with other values, the export stops. Add `--update-materials` to change it on purpose.

## What Unity does

- `ArtImportRules` sets the import options for models and textures in `Assets/Art` and turns `COL_` objects into colliders.
- `NdMaterialImporter` builds a URP Lit material from each `.ndmat` file. These materials are read-only in Unity. Change them in Blender and export again.

Models, textures and `.blend` files stay local and are not in Git. Keep each `.meta` file next to its asset when you copy or back it up, because it holds the links between models and materials.

## Axes

The front of an asset faces -Y in Blender and +Z in Unity. A Blender position `(x, y, z)` becomes `(-x, z, -y)` in Unity.

## The test object

`nd.prop.shared.pipeline_test` is a deliberately asymmetric block with a red marker on its front. The Unity tests compare it with known sizes and positions. It is not game content and will be removed in Phase 10.

## Locked files

Set `locked: true` in the metadata after editing a generated `.blend` by hand. Build scripts that save with `save_source` then refuse to replace it.
