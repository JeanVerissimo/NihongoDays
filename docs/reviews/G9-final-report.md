# Review G9: Final Report of the 3D Production

**Status: approved by the project owner on 2027-01-01.** Checked on the same day.

- **Pictures:** `renders/phase-10/` (local only)

**Question:** is the 3D library finished and ready for the gameplay phase?

## What exists

| Part | Result |
|---|---|
| Places | 8: Bedroom, Kitchen, Classroom, Corridor, Library, Cafeteria, Calligraphy Club and Courtyard |
| Models | 184 approved |
| Characters | 7 approved: Haruka with her own animations, and six classmates |
| Added last | The Teacher, approved, see her [review](teacher.md). The checks and measurements below were made before her and do not include her |
| **Missing from the plan** | **Ren.** Paused by the owner. The plan asked for three main characters |

## Checks

| Check | Result |
|---|---|
| Records and files | 200 records and 409 files. No file is missing |
| Fresh copy from GitHub, without art | First run failed: several tests stopped with an error instead of being skipped. This is fixed. Now nothing fails, and tests that need art are skipped |
| Fresh copy with the local art | All 448 Unity tests and all Blender and Python tests pass |
| Rebuild from the scripts alone | All 36 textures are identical, and all 186 model files have the same geometry |
| Rebuild of the eight places | All eight built without errors. Every mesh matches Blender within 0.2 mm, and the records did not change |
| Walk through the places | No broken material. Pictures from every camera and character position looked at |
| Ten models chosen at random | All look clean |
| Automatic tests after the last change | 448 Unity tests and all Blender and Python tests pass |

The characters were not rebuilt from the scripts, because their base files come from VRoid Studio by hand.

## Speed

With all seven characters in view, the slowest place is the Library: 1.94 ms of GPU time per frame on an RTX 5060. The provisional limit is 6 ms.

The details are in the [performance baseline](../performance-baseline.md#all-places-with-seven-characters). The speed on a GTX 1660 is still **unknown**, because no such computer was available.

## Licenses

Every external item has a row in the [register](../../licenses/third-party-register.md). The Unity packages were missing there and have been added. No font, model, texture or other binary file is in the repository.

The finished game must include:

- the license notice of UniVRM (MIT)
- the licenses of the two fonts (SIL OFL 1.1)
- the third-party notices of the Unity packages it uses

Two limits apply to the game:

- It must not contain a character creator that uses the VRoid models
- The raw Mixamo files must not be given to other people

This is a check against the published terms, not legal advice.

## Unused files

Only one model is not used in any place: `nd.prop.shared.pipeline_test`. It is the simple test object from the start of the project, together with its test room `home_pipeline_test`. Several automatic tests use them, so the recommendation is to **keep both**. Nothing was removed.

## Unity version

The LTS trial had **not been done** when this report was approved, because it needs a second Unity installation. [Unity 6.7 LTS](https://unity.com/releases/unity-6) came out on 2026-12-09 and has two years of support. Some users [report import problems](https://discussions.unity.com/t/what-the-hell-happened-to-unity-6-7-lts-import-workers-crash-textures-import-wrong-the-cache-is-broken-and-6000-7-1f1-fixes-nothing/1745216) with it. A trial on a copy would show whether this project is affected, and the project itself would stay on 6000.6.0f1. It was done afterwards, see the [result](unity-lts-trial.md).

## Known flaws

- The Windows build crashed in 2 of 38 measuring runs in the Corridor, inside Unity's own code. The cause is not proven. It did not happen in the 48 runs for this report
- The Classroom and the Cafeteria have almost no draw calls left in their budgets
- At a desk, the chair must be pulled back a few centimeters
- Braids can pass through a raised arm
- Doors, drawers, water, wind and the change between two animations are not built. They belong to the gameplay phase
- The art and its backup are on the same computer, so a broken drive could destroy both

Smaller flaws are listed in the review of each place and character.

## Decisions of the owner

1. The library is approved as final. Ren comes later. On the same day the owner dropped Ren for now.
2. The test object and its test room stay.
3. Unity 6.7 LTS may be installed next to the current version for a trial on a copy.
