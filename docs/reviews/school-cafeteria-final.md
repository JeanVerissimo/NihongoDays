# Review: Cafeteria, final

- **Item ID:** `nd.env.school.cafeteria`
- **Date:** 2027-01-01

The room has not changed since the approved layout. New are the measurements in a Windows build and the rebuild from a fresh clone.

## What to open

| File | Program |
|---|---|
| `renders/school-cafeteria-final/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolCafeteria/Generated/SchoolCafeteria.unity` (local only) | Unity |
| `art/environments/school_cafeteria/school_cafeteria.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the room from the door | A bright lunch time that matches the Classroom | |
| Look at the light | Soft sunlight on the floor below the windows. No area is too dark or burnt out | |
| Look at the tables, counter and kitchen | Nothing floats, flickers or cuts into something else | |
| Look at the test characters | The colors of skin and clothes look natural | |

## Measurements

| Measure | Result | Budget |
|---|---|---|
| Triangles in the whole room | 125,759 | 300,000 |
| Draw calls in the environment report | 296 | 300 |
| Texture memory | 62.9 MB | 512 MB |
| GPU frame in a Windows build, median while turning | 1.10 ms | 6 ms, provisional |
| Draw calls in a Windows build, highest | 433 | none, builds are judged by frame time |

| Check | Result |
|---|---|
| Validator | 0 errors |
| Blender and Unity positions | All 291 meshes match within 0.2 mm |
| Automated tests | 292 Unity, 79 Blender and 22 Python tests pass |
| Anchors | All can be reached through a walkway of 0.8 m |
| Windows build | 8 measuring runs without a crash |
| Rebuild from a fresh clone plus the local asset library | Same layout and measurements. Compared in 8 pictures, fewer than 400 of 1.4 million pixels per picture differ visibly, all from small differences in the baked light |

The full numbers are in the [performance baseline](../performance-baseline.md).

## Known problems

- The speed on a GTX 1660 is unknown. All measurements come from an RTX 5060.
- The rare crash from the Corridor measurements did not appear here, but its cause is still not proven. See the [performance baseline](../performance-baseline.md#crash-while-measuring).
- The room is only 4 draw calls below its budget, because it has 54 chairs.
- A meal is one piece with its tray, and all chairs have the same color.
- The test characters are only stand-ins with a simple pose. They cannot sit yet.

## Decision

Approval finishes the Cafeteria and locks the room.

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
