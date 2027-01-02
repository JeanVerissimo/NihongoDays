# Asset Pipeline

How one asset gets from Blender to Unity. Rooms have their own [environment pipeline](environment-pipeline.md), and characters get one in Phase 8. The rules themselves are in the [production standards](production-standards.md).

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
blender --background --python-exit-code 1 --python tools/blender/test_home_kit.py
blender --background --python-exit-code 1 --python tools/blender/test_school_kit.py
blender --background --python-exit-code 1 --python tools/blender/test_kitchen_kit.py
blender --background --python-exit-code 1 --python tools/blender/test_library_kit.py
blender --background --python-exit-code 1 --python tools/blender/test_cafeteria_kit.py
blender --background --python-exit-code 1 --python tools/blender/test_calligraphy_kit.py
blender --background --python-exit-code 1 --python tools/blender/test_courtyard_kit.py
python tools/validate/validate.py
```

Previews go to `renders/`, which Git ignores.

## Home kit

`home_materials.py` paints the shared textures, and `build_home_architecture.py` builds the walls, floor, ceiling, door and window. `build_home_furniture.py` builds the furniture, which stands around its floor center. Each asset has its own `.blend` in `art/library/home`, so one asset can be edited and locked without blocking the others.

- Modules start at a grid corner. Walls run along x, and their room side faces -Y at y = 0.
- The door and the window use the same position as their wall module.
- Place ceiling modules at the ceiling height. Their pivot is on the underside.
- Put `wall_corner` behind every outer corner, so that no light leaks in.
- The curtains use the same position as the window.

### Small props and printed text

`build_small_props.py` builds the lamp, clock, curtains, rug, school bag, books and stationery. Props that other rooms can use are in `art/library/shared`.

All text sits in one texture, `T_PrintHome_BaseColor`, which `home_print.py` paints. To change a title or a language, edit the text there, build and export again. The models stay the same.

The text uses the open font Zen Maru Gothic. Font files stay local, so a new clone needs `ZenMaruGothic-Medium.ttf` in `art/fonts` before it can paint this texture. The game uses a copy in `unity/AssetLab/Assets/Game/Resources/Fonts`. The source and license are in the [third-party register](../licenses/third-party-register.md).

### Kitchen

`build_kitchen_furniture.py` builds the sink and stove units, hood, fridge, dish cupboard, table and lamp. `build_kitchen_props.py` builds the appliances, pots, dishes, food, calendar and other small things. `test_kitchen_kit.py` checks that doors and lids open freely, that everything fits, and that no dishes overlap on the table.

- Units against a wall have their back at y = 0. The hood uses the same position as the stove.
- All food takes its color from the printed texture of the home, so a full table needs few draw calls. An area of that texture must be at least as large as the piece that uses it, or the neighboring color shows at the ends. The names that end in `_long` are for long pieces.
- The calendar shows April with the 7th marked, the same day as on the blackboard in the Classroom.

## School kit

`school_materials.py` paints the textures, and `build_school_architecture.py` builds the walls, floor, ceiling, door and windows. The modules follow the same rules as the home kit, but the ceiling is at 3.0 m. `test_school_kit.py` checks that the parts fit.

The wood paneling lies in the same plane as the plaster. Unity bakes light only on the surface in the plane of the pivot, so raised paneling would look flat.

`build_school_furniture.py` builds the desks, chair, blackboard, lockers and notice board. The blackboard and the notice board hang on a wall: their back is at y = 0 and their pivot is in the middle. The student desk and chair use only two materials, because a classroom has 30 of each.

`school_print.py` paints the printed texture, and `build_school_props.py` builds the ceiling light, curtains, notices, chalk, eraser and the writing on the blackboard. Curtains share the position of the window wall, notices that of the notice board, and the writing that of the blackboard. The writing is made of flat letter shapes, so another text needs no new texture.

The Corridor added a 0.45 m wall, floor and ceiling modules that are 0.90 m deep, a swing door to the stairs, a tiled sink, a fire extinguisher, two class signs and its own notices.

`build_school_view.py` builds the scenery outside the windows. Its materials shine with their own color, so the light in the room does not change them. It stays below the path of the sun, and a test checks this.

### Library

`library_print.py` paints two textures, and `build_library_kit.py` builds the shelves, books, furniture, signs and notices. `test_library_kit.py` checks that the books fit their shelves, that the printed words agree with each other, and that nothing in the room overlaps.

- `T_PrintBooks_BaseColor` has one strip of spines for each subject. To change a title, edit `SUBJECTS`, then paint, build and export again. The book models take their sizes from the same list, so they always match.
- All books of a shelf are one mesh with one material, so a full shelf costs one draw call for its books. The sides that nobody can see are left out, which is why the exporter reports open edges.
- Place these books with `baked=False`. Light baking cannot handle models without backs and would leave dark spots behind them.
- Books use the same position as their shelf. Signs stand on top of a shelf and can be read from both sides.
- The numbers on the signs and spines follow the order that Japanese libraries use: 2 history, 4 science, 8 language and 9 literature.

### Cafeteria

`cafeteria_print.py` paints two textures, and `build_cafeteria_kit.py` builds the furniture, kitchen line, machines, signs and meals. `test_cafeteria_kit.py` checks that the printed words and prices agree, that nothing overlaps, and that the chairs face their tables.

- `PRICES` is the only list of dishes and prices. The menu board and the ticket machine both use it.
- Signs are read from far away, so their texture has 560 pixels per meter instead of 1024. The `project` function there makes a print smaller when the piece is larger than its area, so no neighboring color shows.
- A whole meal with its tray is one mesh with one material. The chair also has only one material, because the room has 54 of them.
- Hanging signs have their pivot on the ceiling and can be read from both sides.

### Calligraphy club

`calligraphy_print.py` paints the works, the tools and the tatami, and `build_calligraphy_kit.py` builds the furniture, tools and works. `test_calligraphy_kit.py` checks that both fonts have every letter, that nothing overlaps, and that every writing place has room for a person.

- The brush writing uses the open font Yuji Boku. A new clone needs `YujiBoku-Regular.ttf` in `art/fonts` before it can paint these textures. The source and license are in the [third-party register](../licenses/third-party-register.md).
- Tatami mats and floor cushions have nearly flat colliders, so people walk onto them without a step.
- Whoever writes sits toward -Y of a low desk. Paper, inkstone and brush are separate assets, so each can be used on its own.

### Courtyard

`courtyard_print.py` paints the ground, facade, plants, sky and signs. Three scripts build the models: `build_courtyard_architecture.py`, `build_courtyard_plants.py` and `build_courtyard_props.py`. `test_courtyard_kit.py` checks that the ground has no gaps, that nothing overlaps, and that the trees stay clear of the building and of people.

- One floor of the facade is 3.60 m high, and the same modules are used for both floors. The windows are painted, so nothing has to be built behind them.
- Names of facade, fence, ground and edge stones start with `wall_` or `floor_`, so Unity merges them. The whole building needs only a few draw calls.
- A tree crown is a few lumps covered with small flat pieces. No see-through textures are needed, which keeps the trees cheap to draw.
- Place plants with `baked=False`. They take light from the sun and from probes.
- `view_town` is the sky and the neighborhood in all directions. Only its inner side is drawn, so it throws no shadow. Its pivot is in the middle of the courtyard.
- The clock has hands on both sides. The ones on the back need the opposite angles.

## What the exporter does

- Measures size, triangles, materials, textures and colliders, and writes them to the metadata file.
- Writes the FBX without a timestamp, local paths or embedded textures. Exporting an unchanged asset again gives an identical file, so a changed file always means a changed asset.
- Writes each material to `Assets/Art/Materials/<name>.ndmat`. If a shared material already exists with other values, the export stops. Add `--update-materials` to change it on purpose.

## What Unity does

- `ArtImportRules` sets the import options for models and textures in `Assets/Art` and turns `COL_` objects into colliders.
- `NdMaterialImporter` builds a URP Lit material from each `.ndmat` file. These materials are read-only in Unity. Change them in Blender and export again.

Models, textures and `.blend` files stay local and are not in Git. Keep each `.meta` file next to its asset when you copy or back it up, because it holds the links between models and materials.

- `RoomShell.Merge` joins placed wall, floor and ceiling modules into continuous surfaces before light baking. Without it, every joint shows up as a line. White trim, doors, windows and other thin parts use light probes instead of lightmaps.

## Axes

The front of an asset faces -Y in Blender and +Z in Unity. A Blender position `(x, y, z)` becomes `(-x, z, -y)` in Unity.

## The test object

`nd.prop.shared.pipeline_test` is a deliberately asymmetric block with a red marker on its front. The Unity tests compare it with known sizes and positions. It is not game content and will be removed in Phase 10.

## Locked files

Set `locked: true` in the metadata after editing a generated `.blend` by hand. Build scripts that save with `save_source` then refuse to replace it. If the file does not exist, as in a fresh clone, they do build it. That gives the scripted version, so changes made by hand must come from your own copy.
