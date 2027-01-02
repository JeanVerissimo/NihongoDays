# Nihongo Days: Sequential 3D Production Plan

**Status:** approved by the project owner on 2027-01-01 (gate G0). Later gates are still open.

**Scope:** 3D production, asset management and integration readiness only. Gameplay, AI, curriculum, save and cloud systems are out of scope.

In this document, "you" means the project owner, who reviews and approves. "The agent" means whoever carries out the production work.

**Changes since approval**

| Date | Change |
|---|---|
| 2027-01-01 | Binary art stays on the owner's computer. Git LFS is not used for now |
| 2027-01-01 | The school uniform is a vest over a white shirt, not a blazer. See [art direction](art-direction.md) |
| 2027-01-01 | The project will become a public portfolio repository that only the owner can edit |
| 2027-01-01 | The public repository starts with a fresh history |
| 2027-01-01 | The project is proprietary, All Rights Reserved. This replaces the MIT License used in the first public commit. Only the Blender scripts in `tools/blender` use the GPL, version 3 or later |
| 2027-01-01 | Japanese text may use an open-licensed (OFL) font |
| 2027-01-01 | The library has one `.blend` per asset, not one per category |
| 2027-01-01 | Characters are built from a shared kit with recipes, and 5 to 10 background students are added. See the [character kit plan](character-kit-plan.md) |
| 2027-01-01 | The character scripts stay on the owner's computer because of the VRoid terms. All other scripts stay public |
| 2027-01-01 | Only characters on the girl body are made for now. Ren and the Teacher are paused |
| 2027-01-01 | The Teacher is no longer paused. Only Ren is |
| 2027-01-01 | The project uses Unity 6.7 LTS |
| 2027-01-01 | Ren is dropped for now. The 3D phase ends without him, and he can be added later from the character kit |

**Decisions applied**
- You work alone. An agent builds through Blender Python and you review.
- Original assets only, except VRoid bases and Mixamo animations.
- Use Unity 6.7 LTS (6000.7.1f1). Production was done with 6000.6.0f1, and the switch came on 2027-01-01, before gameplay.
- Plan all eight environments. Produce the Home Bedroom pilot, then the Classroom, then review before the other six.
- Use a rough test character during the pilot. Final characters come later.
- Characters start in VRoid and are finished in Blender. The school uniform is a vest over a white shirt.
- Shared assets use linked Blender libraries and the Asset Browser. Interactive props meet a higher standard than decorative ones.
- Minimum target PC: GTX 1660, 16 GB RAM, 1080p at 60 FPS.
- Small milestones with frequent review in Blender and Unity. The work is published in a public repository.

**Three points to know first**
1. **You must operate two tools.** VRoid Studio and Mixamo are outside Blender Python, so you do the VRoid sculpting and the Mixamo login and downloads. The agent supplies exact specs and does the rest.
2. **The phase order differs slightly from the original brief:**
   - Single-asset tooling (5A) comes before the library (4), so every asset is validated from the start.
   - Phase 4 builds only what the pilot needs. Later assets are built with the environment that needs them.
   - Final characters can start after the Classroom review instead of waiting for all eight environments.
3. **"Original only" includes fonts.** Posters, books and blackboards with Japanese text need a licensed font or hand-drawn lettering (see Open Questions).

---

## 1. Software Readiness

Inspected on 2027-01-01.

| Tool | State | Remaining check |
|---|---|---|
| Blender 5.2.1 LTS | Headless, Python 3.13, FBX/glTF, baking, Asset Browser operators available | Real export test (Phase 5A) |
| Blender VRM add-on 4.10.2 | Installed, range covers 5.2 | VRM round trip (Phase 6) |
| Unity 6000.6.0f1 / Hub 4.0.4 | Installed, Personal license | First project launch (Phase 1) |
| UniVRM | Not installed, 0.131.5 latest seen | Install after approval (Phase 1) |
| VRoid Studio | Installed (Steam), not launched | You launch it and export a sample |
| Mixamo | Website reachable | You confirm login |
| Git 2.53.0 / LFS 3.7.1 | GitHub access works | None |
| Python 3.12 | Available through uv | Use for standalone validators |
| Image editor | None found | Not needed while textures are procedural and baked |

## 2. Unity Assessment

- **Use Unity 6.7 LTS, 6000.7.1f1, with URP 17.7.** It replaced 6000.6.0f1 after the [trial](reviews/unity-lts-trial.md).
- **Updates:** stay on 6.7 LTS and test each new 6000.7 version on a copy first.
- **Limiting the impact:** sources stay in Blender and VRoid, and Unity holds only imports, prefabs and validation scenes. Upgrading then means a re-import and a new light bake.
- Addressables is **not installed now**. Independent environment folders and stable IDs are enough preparation.

## 3. Repository and Storage

```
docs/                     standards, art direction, reviews
art/
  library/                shared .blend files and asset catalog
  environments/<env>/     environment .blend
  characters/<char>/      .vroid, .blend, design sheet
metadata/                 one JSON per asset, environment, character
tools/blender/            build, export, render, validation scripts
tools/validate/           standalone Python checks
unity/AssetLab/           import and validation project, no gameplay
  Assets/Art/             exported FBX, VRM, textures (only copy, mostly not in Git)
licenses/                 provenance register
```

- **Single export copy:** Blender exports straight into `AssetLab/Assets/Art`. Commit the `.meta` files of everything that is in Git.
- **Local only:** `.blend .fbx .vrm .vroid .png .tga .exr`. Git ignores them, and also the character scripts. All other scripts, metadata, materials, documents and Unity settings stay in Git.
- **Ignored:** `.blend1`, Unity `Library/Temp/Obj/Logs`, builds, preview renders, raw Mixamo files.
- **Mixamo files** live outside the repo, with a manifest listing clip names and settings. This keeps raw files out of Git history if the repo later becomes public.
- **Consequence:** GitHub holds no copy and no history of the art. A clone contains the tools and documents, but not the models. Git LFS or another store can be added later.
- **Backup:** Git does not protect the art. Review the backup approach before VRoid work starts.

## 4. 3D Production Standards

**Scale and grid**
- 1 unit = 1 m, transforms applied, Blender Z-up converted to Unity Y-up by one tested preset.
- Architecture grid is 0.90 m, with 0.45 m subdivisions. This suits a 0.90 × 1.80 m tatami and a 7.2 × 9.0 m classroom.
- Ceilings: home 2.4 m, school 3.0 m. Review camera height: 1.55 m.

**Names and IDs**

| Item | Pattern | Example |
|---|---|---|
| Permanent ID | `nd.<type>.<area>.<name>` | `nd.prop.school.desk_student_a` |
| Mesh | `SM_<Name>_LOD<n>` | `SM_DeskStudentA_LOD0` |
| Collider | `COL_<Name>_<shape>_<nn>` | `COL_DeskStudentA_box_01` |
| Material | `M_<Surface>_<Variant>` | `M_Wood_Light` |
| Texture | `T_<Name>_<Map>` | `T_TrimSchool_BaseColor` |
| Anchor | `ANC_<TYPE>_<Name>_<nn>` | `ANC_INT_DeskChair_01` |

IDs never change or get reused, even if a file is renamed.

**Geometry and pivots**
- Clean normals, no loose or duplicate geometry, no unintended open edges.
- Pivots: floor center for furniture, hinge for doors, grid corner for modules, grip point for handheld items.
- Interactive props keep moving parts as separate named objects. Decorative props are one mesh.

**Materials, textures and UVs**
- Environments use URP Lit and characters use MToon.
- Shared trim sheets and master materials come first. Unique textures need a reason.
- Target density is 512 px/m, with up to 1024 px/m for objects read up close.
- UV0 is for texture. UV1 is non-overlapping for lightmaps.
- Procedural Blender materials must be baked, because they do not export.

**Collision:** boxes or convex hulls. No mesh colliders without a written reason.

**Metadata per asset:** ID, version, category, interactive flag, source, export, dimensions, triangles per LOD, materials, textures, colliders, dependencies, license/provenance, validation status, approval status.

**Source of truth:** scripts create the first version. Once you edit or approve a `.blend`, it is marked `locked` and scripts may not regenerate it.

**Budgets** (confirmed in the pilot on 2027-01-01)

| Item | Budget |
|---|---|
| Visible environment, without characters | 300k triangles, 300 draw calls in the environment report, 512 MB textures |
| Small / medium / large prop | 500 / 2,500 / 8,000 triangles |
| Architecture module | 1,000 triangles |
| Character LOD0 | 40k triangles, 8 materials, 2K textures maximum. Background students: 18k triangles |
| LODs | Props above 2,000 triangles that are seen from a distance |

## 5. Visual Direction

Approved on 2027-01-01. The full rules are in [art direction](art-direction.md).

- **Environments:** realistic Japanese layouts, simplified shapes, soft bevels, painted-looking color, low surface noise.
- **Characters:** cel-shaded, 6.5 to 7 heads tall, moderately large eyes, readable silhouettes.
- **Palette:** home uses cream, light wood and muted green. School uses off-white, pale wood and blue-gray. Saturated accents mark important objects.
- **Light:** warm morning at home, neutral daylight at school. Shadows are soft and tinted, never black.
- **Detail density:** concentrated at desks, shelves and boards, with calm walls and floors.
- **Avoid:** photo textures, heavy grime, flat untextured low-poly, strong outlines on environments.

## 6. Modular Asset Library

**Blender setup:** one `.blend` per asset, so each can be locked separately, assets marked for the Asset Browser, environments use linked collection instances with relative paths.

| Group | Contents | First needed by |
|---|---|---|
| Home architecture | Walls, floor, ceiling, door, window, trim | Bedroom |
| Home furniture and props | Bed, desk, chair, shelf, wardrobe, lamp, clock, books, bag | Bedroom |
| School architecture | Walls, corridor windows, sliding doors, floors, columns | Classroom |
| School furniture and props | Student desk and chair, teacher desk, blackboard, lockers, clock, stationery | Classroom |
| Kitchen and food | Counter, sink, fridge, table, tableware, simple foods | Kitchen |
| Public and outdoor | Cafeteria tables, library shelves, benches, trees, fencing | Later environments |

## 7. Environment Pipeline

Exporting each room as one FBX would duplicate every shared desk and shelf. Instead:

1. Each library asset exports once as FBX and becomes a Unity prefab.
2. Each environment exports a **layout JSON** (asset ID, position, rotation, scale, anchors), plus an FBX for geometry unique to that room.
3. An editor-only Unity script rebuilds the environment prefab and scene from that JSON.

**Anchor types:** `CAM` camera spawn, `CHR` character spot, `INT` interaction, `DLG` dialogue position, `EXT` exit. Each has a position, facing direction and unique ID.

**Lighting:** Blender lights are for preview only. Final baking happens in Unity, with light probes for characters.

**Stages and your reviews:** brief → blockout → **review** → modeling → materials → dressing → **review** → export → Unity lighting → **final review**.

## 8. Pilot: Home Bedroom

- **Size:** 3.6 × 4.5 m, one door, one window.
- **Required:** bed, study desk, chair, bookshelf, wardrobe, lamp, clock, curtains, rug, school bag, books, stationery.
- **Interactive-standard props:** door, wardrobe, desk drawer, lamp, clock, book, bag.
- **Anchors:** 1 CAM, 2 CHR, 1 DLG, 1 EXT, and an INT for each interactive prop.
- **Scale check:** a rough VRoid test character, discarded afterward.

## 9. Remaining Environments

| Order | Environment | Approximate size | Why here |
|---|---|---|---|
| 1 | Classroom | 7.2 × 9.0 m | Tests repeated furniture, creates the school kit |
| | **Scale-up review (G6)** | | |
| 2 | Corridor | 2.7 × 18 m | Reuses the classroom kit |
| 3 | Kitchen | 3.6 × 4.5 m | Reuses the home kit |
| 4 | Library | 9 × 10.8 m | Tests dense shelves |
| 5 | Club Room | 5.4 × 7.2 m | Mostly reuse. Calligraphy club, chosen on 2027-01-01 |
| 6 | Cafeteria | 10.8 × 14.4 m | Largest interior, adds food |
| 7 | Courtyard | 19.8 × 25.2 m | Only exterior: vegetation, sky, realtime sun. Spring, with cherry trees in bloom |

## 10. Character Pipeline

Characters are built from a shared kit, described in the [character kit plan](character-kit-plan.md). A kit test comes before the first final character.

1. Agent writes a design sheet. **You approve it.**
2. You make the shared base body, and a face for each main character, in VRoid. Save every `.vroid`.
3. **Design freeze.** Later VRoid changes would discard the Blender work.
4. Export VRM 1.0. Scripts read the character's recipe, then add hair, outfit and accessories from the kit, reduce geometry and merge materials.
5. Check expressions, rig and spring bones, then export VRM 1.0.
6. Import with UniVRM and test animations through Unity Humanoid retargeting.

**Face requirements:** happy, angry, sad, relaxed, surprised, neutral; visemes `aa ih ou ee oh`; blink (both, left, right); eye look direction.

**Animation test set:** idle, walk, sit, talk, wave. Download from Mixamo on its default skeleton, without skin. You don't need to upload our characters.

## 11. Character Sequence

| Order | Character | Height | Purpose |
|---|---|---|---|
| 1 | [Haruka](characters/haruka.md) | 158 cm | Validates skirt, long hair and the vest uniform |
| 2 | One background student | From the recipe | Proves that a recipe alone is enough |
| Dropped for now | Ren | 172 cm | Reuses uniform materials, tests trousers |
| 4 | [Teacher, Fujimura Sayuri](characters/teacher.md) | 168 cm | Tests adult proportions and non-uniform clothing |
| 3 | Other background students, girls only for now | From the recipes | Fill the school |

---

## Phase Details

### Phase 1: Tooling Readiness
- **Objective:** a working, backed-up workspace.
- **Tools:** Git, Unity, Blender, VRoid, Mixamo.
- **Tasks:** create folders; write `.gitignore`; enable long paths for this repo; create AssetLab from the URP template; install UniVRM at a pinned version; you test VRoid export and Mixamo login.
- **Dependencies:** your approval of this plan (G0).
- **Deliverables:** repo skeleton, empty AssetLab, tool version record.
- **Automated tests:** AssetLab opens in batch mode without errors.
- **Manual tests:** open AssetLab; clone the repo to a second folder and confirm it opens.
- **Performance:** record an empty-scene frame-time baseline.
- **Risks:** UniVRM errors.
- **Acceptance:** clean clone works, no console errors.
- **Your approval:** G1, covering installs and repo configuration.

### Phase 2: Production Standards
- **Objective:** make Section 4 enforceable.
- **Tools:** text editor, Python.
- **Tasks:** write standards, metadata schema, license register and review template.
- **Dependencies:** Phase 1.
- **Deliverables:** `docs/` standards, schema, example metadata.
- **Automated tests:** valid example passes, deliberately broken examples fail.
- **Manual tests:** read the standards summary.
- **Performance:** record the budgets as machine-readable limits.
- **Risks:** too many rules. Drop any rule that neither a script nor a reviewer checks.
- **Acceptance:** every rule is marked automatic or manual.
- **Your approval:** G2.

### Phase 3: Visual Identity
- **Objective:** an approved look before production.
- **Tools:** Blender, Unity, VRoid.
- **Tasks:** expand Section 5; link references without downloading them; with your permission, build a disposable sample corner (wall, floor, desk, lamp) and a rough character; show 2 or 3 variations.
- **Dependencies:** Phase 2 and your style references.
- **Deliverables:** art direction document, comparison renders, palette.
- **Automated tests:** none useful, since this is judgment.
- **Manual tests:** compare variations in Blender and Unity, with the character beside the furniture.
- **Performance:** confirm the style works without expensive effects.
- **Risks:** Blender and Unity looks differ. Unity is the one that counts.
- **Acceptance:** one variation chosen, with written do and don't rules.
- **Your approval:** **G3, explicit. No production assets before it.**

### Phase 5A: Single-Asset Tooling (before Phase 4)
- **Objective:** reliable build, export and validation for one asset.
- **Tools:** Blender Python, Python 3.12, Unity.
- **Tasks:** write build helpers, FBX preset, validator, preview renderer and Unity import rules (colliders, materials, LODs).
- **Dependencies:** Phase 2. Can run alongside Phase 3.
- **Deliverables:** scripts and an asymmetric test object.
- **Automated tests:** size, axis, pivot and scale match between Blender and Unity; the validator catches seeded faults.
- **Manual tests:** confirm the test object faces correctly in Unity.
- **Performance:** the validator reports triangles, materials and texture memory.
- **Risks:** axis or scale errors, which is why this precedes real assets.
- **Acceptance:** imported object has scale 1, correct facing, working collider and UV1.
- **Your approval:** not required; you receive the test report.

### Phase 4: Modular Library (pilot set first)
- **Objective:** reusable assets for the Bedroom.
- **Tools:** Blender, AssetLab.
- **Tasks:** build home architecture, then master materials and trim sheets, then furniture, then props; add metadata and catalog entries.
- **Dependencies:** G3 and Phase 5A.
- **Deliverables:** library `.blend` files, exports, prefabs, metadata.
- **Automated tests:** full validator, duplicate ID check, missing texture check, module snap test.
- **Manual tests:** review contact sheets; open about five assets, including the door and drawer.
- **Performance:** per-asset budgets, shared material count.
- **Risks:** scripted models look mechanical. Compare each batch to the approved sample.
- **Acceptance:** all pass validation, modules join without gaps, moving parts rotate at the right pivots.
- **Your approval:** G4, per batch.

### Phase 5B: Environment Pipeline
- **Objective:** repeatable environment assembly.
- **Tools:** Blender, Unity, Python.
- **Tasks:** create the environment template, anchor tools, layout exporter, Unity rebuild script, lighting preset and report generator.
- **Dependencies:** Phase 5A and a few Phase 4 assets.
- **Deliverables:** template, scripts, a test room.
- **Automated tests:** Blender and Unity transforms match within 1 mm and 0.1°; missing IDs fail clearly; re-export produces identical output.
- **Manual tests:** compare the test room side by side.
- **Performance:** confirm shared meshes are not duplicated.
- **Risks:** broken library links. Use relative paths and a link check.
- **Acceptance:** the test room rebuilds in Unity with one command and no manual fixes.
- **Your approval:** not required; demonstrated in the pilot.

### Phase 6: Pilot Bedroom
- **Objective:** prove the whole process.
- **Tools:** all.
- **Tasks:** blockout, dressing, anchors, export, baking, profiling, test character import, budget revision.
- **Dependencies:** G4 and Phase 5B.
- **Deliverables:** source, exports, metadata, validation report, performance report.
- **Automated tests:** validator, anchor check, clean-clone rebuild.
- **Manual tests:** inspect the blockout, then the final `.blend`; view the Unity scene from every anchor at 1.55 m; check light, scale and clutter.
- **Performance:** measure frame time, draw calls, memory and load time in a Windows build.
- **Risks:** hidden pipeline faults. Fix the pipeline, not just this room.
- **Acceptance:** zero validator errors, budgets met, all anchors usable, character scale looks right.
- **Your approval:** G5a blockout, **G5b final pilot**.

### Phase 7: Remaining Environments
- **Objective:** produce seven environments in the Section 9 order.
- **Tools:** same as the pilot.
- **Tasks, for each:** brief, list of reused and new assets, new library assets, then the Section 7 stages.
- **Dependencies:** G5b. Corridor onward also needs G6.
- **Deliverables, for each:** source, exports, metadata, dependency list, validation and performance reports.
- **Automated tests:** pilot tests, plus a rebuild of finished environments when a shared asset changes.
- **Manual tests:** blockout and final review for each room.
- **Performance:** watch desks (Classroom), books (Library), floor area (Cafeteria) and vegetation (Courtyard).
- **Risks:** style drift and scope growth. Compare to the pilot and freeze the prop list after blockout.
- **Acceptance:** same as the pilot. Every new asset has a reason for not reusing an existing one.
- **Your approval:** G6 after the Classroom, then one final approval per room.

### Phase 8: Character Pipeline
- **Objective:** one validated route from VRoid to Unity, using Haruka.
- **Tools:** VRoid, Blender VRM add-on, UniVRM, Mixamo.
- **Tasks:** the kit test; the six steps in Section 10; write the character template and checklist; automate the VRM import after a fresh clone.
- **Dependencies:** G6 and your character details.
- **Deliverables:** character standard, expression test scene, animation test scene, Haruka candidate, first background student.
- **Automated tests:** required bones, expressions and VRM license fields exist; budgets met; height within 1 cm.
- **Manual tests:** view front, side and back; try every expression; watch all five animations for clipping.
- **Performance:** triangles, materials, spring bones, cost of three characters together.
- **Risks:** VRoid hair and materials over budget; Blender round trip loses data.
- **Acceptance:** all expressions work, no major clipping, character looks right in the Bedroom.
- **Your approval:** G7a design sheet, **G7b finished Haruka and character standard**.

### Phase 9: Character Production
- **Objective:** finish Ren, the Teacher and the background students.
- **Tools:** same as Phase 8.
- **Tasks:** repeat the pipeline, reuse uniform parts, record any exceptions.
- **Dependencies:** G7b. Can run alongside Phase 7.
- **Deliverables:** three main characters and the background students, with sources, recipes, VRMs and metadata.
- **Automated tests:** Phase 8 set for each, plus a check that characters have no environment dependencies.
- **Manual tests:** line-up of all three, then placement in the Bedroom and Classroom.
- **Performance:** all three visible at the frame target.
- **Risks:** characters look alike. Compare silhouettes at design stage.
- **Acceptance:** distinct silhouettes, and a new character can follow the checklist without script changes.
- **Your approval:** G8, per main character and once for the background students.

### Phase 10: Final Validation
- **Objective:** a clean, documented library ready for gameplay work.
- **Tools:** all.
- **Tasks:** validate everything; remove unused assets after showing you the list; audit licenses; finish documentation; trial the chosen LTS on a copy.
- **Dependencies:** Phases 7 and 9.
- **Deliverables:** approved library, all environments, 3 main characters, the background students, final report.
- **Automated tests:** full validation and rebuild from a clean clone.
- **Manual tests:** walk through every environment using camera anchors; sample ten random assets.
- **Performance:** full measurement in a build, and on GTX 1660-class hardware if available.
- **Risks:** late license problems, LTS import differences.
- **Acceptance:** zero errors, every external item has a license record, all gates signed.
- **Your approval:** **G9, final.**

---

## 12. Performance Strategy

- Measure in a Windows build, not only the editor. Target 16.6 ms per frame at 1080p.
- Your RTX 5060 is faster than the GTX 1660 target, so 60 FPS on your PC proves little. Use **6 ms GPU time or less** as a provisional limit. It is an estimate, not proof.
- Fix in this order: shared materials, mesh reuse, texture size, LODs, occlusion culling. Record before and after numbers.

## 13. Testing Strategy

| Level | When | Checks |
|---|---|---|
| Asset | Every export | Geometry, names, UVs, pivots, budgets, metadata |
| Environment | Every export | IDs, anchors, links, transform match |
| Unity Edit Mode | Before review | Import settings, prefabs, missing references |
| Character | Every export | Bones, expressions, budgets |
| Regression | Shared asset change | Rebuild every dependent environment |
| Manual | Every gate | Style, composition, scale, deformation |

Passing automated tests never counts as your approval.

## 14. Approval Gates

| Gate | You approve |
|---|---|
| G0 / G1 | This plan / installs and repo setup |
| G2 | Production standards |
| **G3** | **Visual direction** |
| G4 | Each library batch |
| G5a / **G5b** | Pilot blockout / **final pilot** |
| G6 | Classroom and move to large-scale production |
| G7a / **G7b** | Haruka design / **finished model and character standard** |
| G8 | Each remaining main character, and the background students as a group |
| **G9** | **Final library** |

For every gate the agent gives you files to open, steps, expected result and known issues. You reply **approved**, **approved with changes** or **rejected**. Silence means waiting.

## 15. Version Control and Licensing

- `main` stays valid. Use short branches such as `env/home-bedroom` or `asset/student-desk`, with one pull request per reviewable batch. No `develop` branch is needed.
- Conventional commits, for example `feat(3d): add bedroom blockout`. Never force-push or commit secrets.
- The register records tool, source, author, date, license and redistribution rights for every item.
- **Mixamo:** commercial game use is allowed, raw file redistribution is not ([Adobe FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html)).
- **VRoid:** [guidelines](https://vroid.com/en/studio/guidelines) allow commercial use unless an item has special clauses. Check each preset used. The owner supplied the full guidelines on 2027-01-01. They restrict tools that output characters made from VRoid meshes, see the [character kit plan](character-kit-plan.md#open-points).
- **Agent-built assets:** record that they were AI-assisted. Copyright protection and store disclosure rules may depend on it, so check before commercial release.

**Public release checklist.** The repository will become public as a portfolio project. Visitors can read it, and GitHub's terms let them fork it on GitHub. Any other use needs the owner's written permission. Only the owner can change it, because nobody else gets write access. Before publishing:

1. Add the license: proprietary, All Rights Reserved, for code, documents and assets. The scripts in `tools/blender` are the only exception and use the GPL, version 3 or later.
2. Start the public repository with a fresh history, and commit with a GitHub noreply address, so no personal email is published.
3. Check the full Git history for personal data, secrets, raw third-party files and copyrighted reference images.
4. Protect `main` against force pushes and deletion.

## 16. Future Compatibility

| Future need | Prepared now |
|---|---|
| First-person play | Real scale, simple colliders, clear walkways of at least 0.8 m |
| Interactions | Anchors, IDs, separate moving parts |
| Dialogue and lip sync | DLG anchors, expressions, visemes |
| New languages | Text on separate replaceable textures, never baked into shared ones |
| Educational objects | Stable IDs, with no lesson data inside art files |
| Independent loading | One folder, layout and dependency list per environment |
| More content | Same templates and validators |

## 17. Risks and Open Questions

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Scripted assets look generic | High | High | G3 sample, small batches, your edits are locked in |
| Your review time becomes the bottleneck | High | Medium | Contact sheets, one or two gates at a time |
| A new Unity version changes the art | Medium | Medium | Test it on a copy and compare pictures of every place, as in the [LTS trial](reviews/unity-lts-trial.md) |
| VRoid to Blender to Unity data loss | Medium | High | Rough test character in the pilot |
| VRoid models exceed budget | Medium | Medium | Hair and material limits in the design sheet |
| Single-drive failure or accidental overwrite destroys art | Medium | High | Review the backup approach before VRoid work starts |
| Public release exposes personal data or unlicensed files | Medium | High | Privacy check on every commit and push, see section 11 of the [standards](production-standards.md) |

**Open questions**

| Question | Needed by |
|---|---|
| Hair and personality ideas for Ren | Only if he is added later |
| Personality of the Teacher | Gameplay phase |

## 18. Execution Checklist

1. [x] **G0:** approve this plan (2027-01-01)
2. [x] Phase 1 setup, VRoid and Mixamo checks → **G1** (2027-01-01)
3. [x] Phase 2 standards → **G2** (2027-01-01)
4. [x] *In parallel:* Phase 3 style samples and Phase 5A tooling
5. [x] **G3:** visual direction (2027-01-01)
6. [x] Phase 4 home kit in batches → **G4** (2027-01-01), then Phase 5B
7. [x] Bedroom blockout → **G5a** (2027-01-01)
8. [x] Bedroom final, test character, profiling, revised budgets → **G5b** (2027-01-01)
9. [x] School kit and Classroom → **G6** (2027-01-01)
10. [x] *In parallel:* Corridor, Kitchen and Library / Haruka: design → **G7a** (2027-01-01), kit test (approved 2027-01-01), finished model → **G7b** (2027-01-01)
11. [x] *In parallel:* Club Room, Cafeteria and Courtyard / Ren, Teacher and background students → **G8**. All three places and the six classmates are approved (2027-01-01). The Teacher is approved too. Ren is dropped for now
12. [x] Phase 10 validation and license audit → **G9** (2027-01-01). See the [final report](reviews/G9-final-report.md) and the [LTS trial](reviews/unity-lts-trial.md)
