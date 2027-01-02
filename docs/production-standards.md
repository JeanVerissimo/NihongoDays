# 3D Production Standards

Rules for every asset, environment and character. Status: **approved at gate G2 on 2027-01-01.**

Each rule says how it is checked:

- **Script**: checked today by `tools/validate/validate.py` and `environment.py`, by the Blender exporters or by the Unity import rules and tests.
- **Script (8)**: a script built in Phase 8 will check it. Until then, check by hand.
- **Review**: a person checks it at the approval gate.

Limits that scripts use are stored only in [`standards.json`](../tools/validate/standards.json). Change them there first, then update the tables here.

## 1. Scale and grid

| Rule | Check |
|---|---|
| 1 unit is 1 meter. Object scale is 1 and rotation is applied before export | Script |
| Model Z-up in Blender. The shared export preset converts to Unity Y-up | Script |
| The front of an object faces -Y in Blender | Review |
| Architecture snaps to a 0.90 m grid, with 0.45 m subdivisions | Script, for the width and the position of `module` assets |
| Modules for walls, floors and ceilings have an ID name that starts with `wall_`, `floor_` or `ceiling_`, because Unity merges them before baking | Review |

Working sizes, to be confirmed in the first blockout:

| Item | Size |
|---|---|
| Ceiling | Home 2.4 m, school 3.0 m |
| Door opening | 0.90 x 2.0 m |
| Student desk | 0.65 x 0.45 m, 0.70 m high |
| Student chair | Seat 0.42 m high |
| Home study desk | 0.72 m high |
| Kitchen counter | 0.85 m high |
| Clear walkway | At least 0.8 m |
| Review camera | 1.55 m high |

## 2. Names and IDs

An ID looks like `nd.<type>.<area>.<name>`, for example `nd.prop.school.desk_student_a`.

- Types: `arch`, `prop`, `env`, `char`.
- Areas: `home`, `school` or `shared` for assets, `home` or `school` for environments, `student` or `teacher` for characters. Add new areas in `standards.json`.

| Rule | Check |
|---|---|
| IDs use lowercase letters, digits and underscores, and are unique | Script |
| An ID is never changed or reused, even if the file is renamed or deleted | Review |
| The metadata file is named after the ID | Script |

| Item | Pattern | Example | Check |
|---|---|---|---|
| Export file | `SM_<Name>` | `SM_DeskStudentA.fbx` | Script |
| Mesh object | `SM_<Name>_LOD<n>` | `SM_DeskStudentA_LOD0` | Script |
| Moving part | `SM_<Name>_<Part>_LOD<n>` | `SM_DeskStudyA_Drawer_LOD0` | Script |
| Collider | `COL_<Name>_<box or convex>_<nn>` | `COL_DeskStudentA_box_01` | Script |
| Material | `M_<Surface>_<Variant>` | `M_Wood_Light` | Script |
| Texture | `T_<Name>_<BaseColor, Normal, Mask or Emission>` | `T_TrimSchool_BaseColor` | Script |
| Anchor | `ANC_<TYPE>_<Name>_<nn>` | `ANC_INT_DeskChair_01` | Script |

Anchor types: `CAM` camera spawn, `CHR` character spot, `INT` interaction, `DLG` dialogue position, `EXT` exit.

| Rule | Check |
|---|---|
| Every environment has at least one `CAM`, one `CHR` and one `EXT` anchor | Script |
| Every `INT` anchor has an interactive asset as its target | Script |
| A person fits at every `CHR`, `DLG` and `EXT` anchor, and a clear walkway of 0.8 m leads from an exit to every anchor | Script, as a warning |

## 3. Geometry and pivots

| Rule | Check |
|---|---|
| No loose vertices, duplicate faces or flipped normals | Script |
| No unintended open edges | Review |
| Pivot is at the floor center for furniture, the hinge for doors, the grid corner for modules and the grip for handheld items | Review |
| Interactive props keep moving parts as separate objects. Decorative props are one mesh | Script for decorative props, Review for interactive ones |
| The silhouette matches the approved visual direction | Review |

## 4. Materials, textures and UVs

| Rule | Check |
|---|---|
| Environments use URP Lit. Characters use MToon | Script for URP Lit, Script (8) for MToon |
| Use shared materials and trim sheets first. A unique texture needs a written reason | Review |
| Texture sides are powers of two, 2048 px at most | Script |
| Texel density is 512 px/m, or up to 1024 px/m for objects read up close | Script |
| UV0 is for textures. UV1 is for lightmaps and does not overlap | Script |
| Procedural Blender materials are baked before export | Script |
| Text sits on its own texture so it can be replaced for another language | Review |

`Mask` stores metallic in red, occlusion in green and smoothness in alpha.

## 5. Collision

| Rule | Check |
|---|---|
| Use boxes or convex hulls only | Script |
| Anything the player could walk into has a collider | Review |

## 6. Budgets

The Home Bedroom pilot confirmed these values on 2027-01-01. The draw calls are the ones in the environment report, which counts the room without shadows and screen effects. A Windows build is judged by its frame time.

| Size class | LOD0 triangles | Typical use |
|---|---|---|
| `small` | 500 | Books, cups, stationery |
| `medium` | 2,500 | Chairs, desks, lamps |
| `large` | 8,000 | Beds, wardrobes, kitchen units |
| `module` | 1,000 | Walls, floors, windows, doors |

| Whole item | Budget |
|---|---|
| Environment, without characters | 300,000 visible triangles, 300 draw calls, 512 MB of textures |
| Character | 40,000 triangles, 8 materials, 2048 px textures |
| Background student | 18,000 triangles, 4 materials, 1024 px textures |

| Rule | Check |
|---|---|
| Stay within the budget | Script |
| Props above 2,000 triangles that are seen from a distance have a second LOD | Review |
| Each LOD has fewer triangles than the one before | Script |

## 7. Characters

| Rule | Check |
|---|---|
| Use VRM 1.0 with a valid humanoid rig | Script (8) |
| Include the 14 expressions listed in `standards.json`: 6 moods, 5 mouth shapes and 3 blinks | Script |
| Eye look direction works | Script (8) |
| A character never depends on an environment | Script |
| Freeze the VRoid design before Blender work starts | Review |
| After a fresh clone, every VRM imports without manual steps | Script (8) |

The last rule exists because a test VRM failed to import the first time a new clone was opened. Reimporting the file fixed it, so Phase 8 must automate that.

Proposed VRM license fields for Haruka, Ren and the Teacher:

| Field | Value |
|---|---|
| Who may use the avatar | Only separately licensed people |
| Commercial use | Corporate use allowed |
| Redistribution | Not allowed |
| Modification | Not allowed |
| Credit | Not required |

These fields describe what other people may do with the files. They do not limit the project owner and do not choose a license for the project.

## 8. Metadata

Every item has one JSON file in `metadata/assets`, `metadata/environments` or `metadata/characters`. Copy the matching example from [`examples.json`](../tools/validate/examples.json).

| Status | Meaning |
|---|---|
| `draft` | Work in progress. Source and export files may be missing |
| `validated` | All scripts pass and the files exist |
| `approved` | The project owner approved it. Needs `locked: true` and an approval record with gate and date |

| Rule | Check |
|---|---|
| Fields are complete and valid, and dependencies exist | Script |
| Generation scripts never overwrite a file whose item has `locked: true` | Script |
| If the owner edits a `.blend` by hand, set `locked: true` in the same commit | Review |
| Increase `version` when an approved item changes, and ask for approval again | Review |

## 9. Provenance and licenses

| Rule | Check |
|---|---|
| Only original work, VRoid bases and Mixamo animations are allowed | Review |
| Every external item is in the [third-party register](../licenses/third-party-register.md) before it is committed | Script, for items named in metadata |
| Raw Mixamo files never enter Git | Review |
| Metadata records whether AI helped to create the item | Script |
| Scripts that use Blender's Python interface live in `tools/blender` and carry the GPL header. All other code is proprietary | Script |
| Scripts in `tools/blender` never import project code from outside that folder. They may run it as a separate program | Script |

## 10. Storage

Binary art stays on the owner's computer. Git LFS is not used for now.

| In Git | Local only |
|---|---|
| Scripts, tests, documents, metadata, `.ndmat` materials, Unity settings | `.blend`, `.fbx`, `.vrm`, `.vroid`, `.png`, `.tga`, `.exr`, `.ttf`, `.otf` and baked lighting, with their `.meta` files |

| Rule | Check |
|---|---|
| Local-only file types are never committed | Script |
| Files in Git are at most 1 MB | Script |
| Keep a dated copy of a `.blend` or `.vroid` before large changes, because Git holds no history of it | Review |
| Store each texture in one place. Do not also embed it in the `.blend` or FBX | Script |
| Never delete ignored files with commands such as `git clean -x` | Review |

A fresh clone has no models. The validator reports missing files there for items marked `validated` or `approved`. The Unity and Blender tests that need models or textures are skipped.

## 11. Privacy

The repository is public, so nothing personal or sensitive may enter a commit.

| Rule | Check |
|---|---|
| No real email addresses, personal folder paths, passwords, tokens, private keys or Unity account IDs in files, file names, commit messages or commit identities | Script |
| No files that usually hold secrets, such as `.env` or `.pem`, and no binary files that cannot be checked | Script |
| Commits use a GitHub noreply address | Script |
| No names, phone numbers, addresses or other personal details written in plain words | Review of the full diff, plus Script for listed private terms |

`tools/validate/privacy.py` runs from Git hooks on every commit and push. The push check covers every new commit, including text that was added and later removed. Turn the hooks on once in each clone:

```sh
git config core.hooksPath tools/githooks
```

To block more words, such as a phone number, store them on your computer only. They never enter the repository:

```sh
git config --global --add privacy.term "<word>"
```

If something private is pushed by mistake, treat it as exposed. Change any password or key first, then clean up.

## Running the checks

From the repository root, with Python 3.10 or newer:

```sh
python tools/validate/validate.py
python tools/validate/content.py
python tools/validate/privacy.py
python -m unittest discover -s tools/validate
```

Run the first three commands before every push. The [asset pipeline](asset-pipeline.md) explains the Blender and Unity checks.
