# Review: Corridor, final

- **Item ID:** `nd.env.school.corridor`
- **Date:** 2027-01-01

The room looks the same as in the approved layout. New are the measurements in a Windows build and the rebuild from a fresh clone.

## What to open

| File | Program |
|---|---|
| `renders/school-corridor-final/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolCorridor/Generated/SchoolCorridor.unity` (local only) | Unity |
| `art/environments/school_corridor/school_corridor.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look down the corridor from both ends | A bright morning that matches the Classroom | |
| Look at the light | Sunlight falls through the windows onto the floor and the classroom wall. No area is too dark or burnt out | |
| Look at the sink, board, signs and doors | Nothing floats, flickers or cuts into something else | |
| Look at the test characters | The colors of skin and clothes look natural | |

## Measurements

| Measure | Result | Budget |
|---|---|---|
| Triangles in the whole room | 42,375 | 300,000 |
| Draw calls in the environment report | 221 | 300 |
| Texture memory | 50.7 MB | 512 MB |
| GPU frame in a Windows build, median while turning | 1.10 ms | 6 ms, provisional |
| Draw calls in a Windows build, highest | 449 | none, builds are judged by frame time |

| Check | Result |
|---|---|
| Validator | 0 errors |
| Blender and Unity positions | All 145 meshes match within 0.2 mm |
| Automated tests | 153 Unity, 51 Blender and 22 Python tests pass |
| Anchors | All can be reached through a walkway of 0.8 m |
| Rebuild from a fresh clone plus the local asset library | Same layout and measurements for the Home Bedroom, Classroom and Corridor. The pictures look the same |

The full numbers are in the [performance baseline](../performance-baseline.md).

## Fixed in this step

Approved rooms could not be rebuilt in a fresh clone, because the build scripts refused every locked item. They now refuse only when the file already exists, so an approved file is still never replaced.

## Known problems

- The Windows build crashed in 2 of 38 measuring runs, inside Unity's own code. The cause is not proven, and it could not be repeated on purpose. See the [performance baseline](../performance-baseline.md#crash-while-measuring).
- The speed on a GTX 1660 is unknown. All measurements come from an RTX 5060.
- The view outside is the same as in the Classroom, although these windows are on the other side of the building.
- The window at the far end is frosted, because there is no scenery on that side.
- All doors are closed, and nothing is modeled behind them.
- The test characters are only stand-ins with a simple pose.

## Decision

Approval finishes the Corridor and locks the room.

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
