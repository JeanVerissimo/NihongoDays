# Environment Pipeline

How a room gets from Blender to Unity. Single assets have their own [asset pipeline](asset-pipeline.md).

A room is not exported as one big model. Blender writes a small **layout file** that says which library asset stands where, and Unity rebuilds the room from it. All rooms therefore share one copy of each desk, book and wall.

## Rebuild a room

Close the Unity project, then run this from the repository root:

```sh
python tools/validate/environment.py <id>
```

The command does the following, and stops at the first error:

1. Checks the `.blend` and writes the layout file.
2. Rebuilds the prefab and the scene in Unity and bakes the light.
3. Takes a picture from every camera anchor in Blender and in Unity, and draws a floor plan with all anchors.
4. Compares the corners of every placed mesh in both programs. They must match within 0.2 mm.
5. Writes the measured triangles, draw calls and texture memory to the metadata.
6. Runs the validator.

Pictures, reports and logs go to `renders/<id>/`. Add `--no-bake` for a faster test without baked light. It does not update the measurements.

If Unity is open, use **Nihongo Days > Rebuild All Environments** instead. It uses the existing layout files and does not compare them with Blender.

## Make a new room

1. Create `metadata/environments/<id>.json` from the example in `tools/validate/examples.json`. `size_m` is width, depth and height.
2. Write a build script like `build_environment_test.py`. `nd_env.create` starts a file from the template, `nd_env.place` adds library assets and `nd_env.anchor` adds anchors.
3. Run the build script, then the command above.

Later changes can also be made by hand in Blender. Set `locked: true` in the metadata first, so that the build script cannot replace your file.

## The Blender file

| Collection | Contents |
|---|---|
| `Placed` | Linked library assets, one instance per object. Assets dragged in from the Asset Browser as linked collections work too |
| `Anchors` | Arrows that point where the camera, character or player faces |
| `Preview` | The sun. Only its direction is exported |
| `SM_<Name>` | Geometry that only this room has. It may be empty |

- The room starts at the origin and grows along +X and +Y.
- Name placed objects after their asset plus a number, such as `DeskStudy_01`.
- An object can be the parent of another one. Move the desk, and the lamp on it moves too.
- An `INT` anchor has a custom property `target` that points to its asset.

## What Unity creates

Everything goes into the `Generated` folder next to the layout file. Git ignores it, and every rebuild replaces it, so do not edit those files by hand.

| Part | How it is lit |
|---|---|
| Walls, floors and ceilings | Merged into continuous surfaces with a lightmap. The modules keep their colliders |
| Still assets of 0.5 m or more, and the room's own geometry | Lightmap |
| Small, interactive or thin assets | Light probes |

Every anchor becomes an object with an `EnvironmentAnchor` component. It holds the type, the target and an ID that is unique in the project, such as `nd.env.home.pipeline_test/ANC_INT_Lamp_01`.

The light comes from a preset named after the area, such as `Assets/Settings/Lighting/home.asset`. All home rooms share it. The school preset follows with the Classroom.

## Measurements

The report counts everything in the room at full detail, without culling or batching and without shadows. Real draw calls also depend on the camera and the shadows, so Phase 6 measures them in a build.

## The test room

`nd.env.home.pipeline_test` is a small lopsided room. The Blender and Unity tests compare it with known positions. It is not game content and will be removed in Phase 10.

```sh
blender --background --python-exit-code 1 --python tools/blender/build_environment_test.py
blender --background --python-exit-code 1 --python tools/blender/test_environment.py
```
