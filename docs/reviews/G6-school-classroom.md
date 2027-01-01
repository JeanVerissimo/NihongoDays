# Review: Classroom, final (G6)

- **Item ID:** `nd.env.school.classroom`
- **Date:** 2027-01-01

New since the props review: a view outside the windows with a schoolyard, trees, hills and clouds, and the final morning light. The lamps now look switched on, but most of the light comes from the windows.

## What to open

| File | Program |
|---|---|
| `renders/school-classroom-final/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolClassroom/Generated/SchoolClassroom.unity` (local only) | Unity |
| `art/environments/school_classroom/school_classroom.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the whole room | A bright, calm morning before class | |
| Look at the light | Warm sunlight on the desks, the floor and the wall next to the blackboard. No area is too dark or burnt out | |
| Look out of the windows | Simple painted scenery that fits the anime style and does not distract | |
| Look at the test character | The colors of skin and clothes look natural, and the sizes fit a person of 1.56 m | |

## Measurements

| Measure | Result | Budget |
|---|---|---|
| Triangles in the whole room | 106,640 | 300,000 |
| Draw calls in the environment report | 288 | 300 |
| Texture memory | 54.9 MB | 512 MB |
| GPU frame in a Windows build, median while turning | 1.16 ms | 6 ms, provisional |
| Draw calls in a Windows build, highest | 350 | none, builds are judged by frame time |

| Check | Result |
|---|---|
| Validator | 0 errors |
| Blender and Unity positions | All 191 meshes match within 0.2 mm |
| Automated tests | 135 Unity, 46 Blender and 22 Python tests pass |
| Anchors | All can be reached through a walkway of 0.8 m |
| Rebuild from a fresh clone plus the local asset library | Same layout and measurements. The entrance picture looks the same |

The full numbers are in the [performance baseline](../performance-baseline.md).

## Budget check

The bedroom review asked to check the budgets again here. The Classroom is the room with the most repeated furniture, and it stays within all of them. Proposal: keep the budgets for the other rooms.

## Known problems

- Only 12 draw calls are left in this room.
- The speed on a GTX 1660 is unknown. All measurements come from an RTX 5060.
- The measured room has no characters. Their cost is measured in Phase 8.
- The test character is only a stand-in with a simple pose.
- The scenery does not move.

## Decision

Approval also opens large-scale production: the Corridor, Kitchen and Library, and the first character.

**Approved**

- **Changes requested:** none. All budgets stay as they are for the other rooms
- **Decided by, and date:** project owner, 2027-01-01
