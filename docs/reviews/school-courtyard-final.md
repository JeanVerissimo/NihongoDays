# Review: Courtyard, final

- **Item ID:** `nd.env.school.courtyard`
- **Date:** 2027-01-01

The place has not changed since the approved layout. New are the measurements in a Windows build and the rebuild from a fresh clone.

## What to open

| File | Program |
|---|---|
| `renders/school-courtyard-final/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolCourtyard/Generated/SchoolCourtyard.unity` (local only) | Unity |
| `art/environments/school_courtyard/school_courtyard.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the courtyard from the entrance and from the gate | A bright spring day that belongs to the same school as the rooms | |
| Look at the light | Clear sun with soft shadows. No area is too dark or burnt out | |
| Look at the plants, benches and bicycles | Nothing floats, flickers or cuts into something else | |
| Look at the test characters | The colors of skin and clothes look natural in the sun and in the shade | |

## Measurements

| Measure | Result | Budget |
|---|---|---|
| Triangles in the whole place | 221,148 | 300,000 |
| Draw calls in the environment report | 193 | 300 |
| Texture memory | 61.3 MB | 512 MB |
| GPU frame in a Windows build, highest median | 1.19 ms | 6 ms, provisional |
| Draw calls in a Windows build, highest | 396 | none, builds are judged by frame time |

| Check | Result |
|---|---|
| Validator | 0 errors |
| Blender and Unity positions | All 392 meshes match within 0.2 mm |
| Automated tests | 403 Unity, 97 Blender and 22 Python tests pass |
| Anchors | All can be reached through a walkway of 0.8 m |
| Windows build | 8 measuring runs without a crash |
| Rebuild from a fresh clone plus the local asset library | Same layout and measurements. No visible difference in 8 pictures without characters |

The full numbers are in the [performance baseline](../performance-baseline.md).

## Known problems

- The speed on a GTX 1660 is unknown. All measurements come from an RTX 5060.
- The trees have no simpler version for a distance, although the production standards ask for one above 2,000 triangles. The measured frame time does not need it. Approval accepts this exception for the Courtyard.
- Seen from below, some branches end bluntly where they enter the blossoms.
- Plants stand still. Wind and falling petals are not part of this phase.
- The school has no name yet, so the plate at the gate says 正門 (main gate).
- The rare crash from the Corridor measurements did not appear here, but its cause is still not proven. See the [performance baseline](../performance-baseline.md#crash-while-measuring).
- The test characters are only stand-ins with a simple pose. They cannot sit on the benches yet.

## Decision

Approval finishes the Courtyard, the last environment, and locks it.

**Approved**, including the trees without a simpler version for a distance

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
