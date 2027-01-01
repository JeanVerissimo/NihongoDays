# Review: Club Room, final

- **Item ID:** `nd.env.school.club`
- **Date:** 2027-01-01

The room has not changed since the approved layout. New are the measurements in a Windows build and the rebuild from a fresh clone.

## What to open

| File | Program |
|---|---|
| `renders/school-club-final/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolClub/Generated/SchoolClub.unity` (local only) | Unity |
| `art/environments/school_club/school_club.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the room from the door | A calm afternoon that matches the Classroom | |
| Look at the light | Low sunlight on the table, the tatami and the front wall. No area is too dark or burnt out | |
| Look at the desks, shelf and drying rack | Nothing floats, flickers or cuts into something else | |
| Look at the test characters | The colors of skin and clothes look natural | |

## Measurements

| Measure | Result | Budget |
|---|---|---|
| Triangles in the whole room | 49,071 | 300,000 |
| Draw calls in the environment report | 172 | 300 |
| Texture memory | 55.6 MB | 512 MB |
| GPU frame in a Windows build, median while turning | 1.14 ms | 6 ms, provisional |
| Draw calls in a Windows build, highest | 535 | none, builds are judged by frame time |

| Check | Result |
|---|---|
| Validator | 0 errors |
| Blender and Unity positions | All 121 meshes match within 0.2 mm |
| Automated tests | 334 Unity, 87 Blender and 22 Python tests pass |
| Anchors | All can be reached through a walkway of 0.8 m |
| Windows build | 8 measuring runs without a crash |
| Rebuild from a fresh clone plus the local asset library | Same layout and measurements. Compared in 8 pictures without characters, fewer than 1,500 of 1.4 million pixels per picture differ visibly, all from small differences in the baked light |

The full numbers are in the [performance baseline](../performance-baseline.md).

## Known problems

- The speed on a GTX 1660 is unknown. All measurements come from an RTX 5060.
- The rare crash from the Corridor measurements did not appear here, but its cause is still not proven. See the [performance baseline](../performance-baseline.md#crash-while-measuring).
- The writing is a font, so the same letter always looks the same.
- The test characters are only stand-ins with a simple pose. They cannot sit on the cushions yet.

## Decision

Approval finishes the Club Room and locks the room.

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
