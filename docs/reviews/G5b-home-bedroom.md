# Review: Home Bedroom, final pilot (G5b)

- **Item ID:** `nd.env.home.bedroom`
- **Date:** 2027-01-01

New since the blockout: books and stationery on the desk and shelves, a clock that shows 7:10, a warm lamp light, and natural colors on the test character.

## What to open

| File | Program |
|---|---|
| `renders/home-bedroom-final/` (local only) | Image viewer |
| `Assets/Art/Environments/HomeBedroom/Generated/HomeBedroom.unity` (local only) | Unity |
| `art/environments/home_bedroom/home_bedroom.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the room from the entrance | It feels like the room of a student, neither empty nor messy | |
| Look at the desk and the shelves | The books and stationery stand on the surfaces and have believable sizes | |
| Look at the light | Soft morning light, with a little warmth under the lamp | |
| Compare the test character with the furniture | The sizes fit a person of 1.56 m, and the colors of skin and clothes look natural | |
| Look at the clock | It shows 7:10 | |

## Measurements

| Measure | Result | Budget |
|---|---|---|
| Triangles in the whole room | 31,220 | 300,000 |
| Draw calls in the environment report | 72 | 300 |
| Texture memory | 16.4 MB | 512 MB |
| GPU frame in a Windows build, median | 1.09 ms | 6 ms, provisional |
| Draw calls in a Windows build, highest | 308 | see below |

| Check | Result |
|---|---|
| Validator | 0 errors |
| Blender and Unity positions | All 63 meshes match within 0.2 mm |
| Automated tests | 89 Unity, 29 Blender and 22 Python tests pass |
| Rebuild from a fresh clone plus the local asset library | Same layout and measurements. The entrance picture looks the same |

The full numbers are in the [performance baseline](../performance-baseline.md).

## Budget decision

The build counts 308 draw calls in the worst view, because it also counts shadows, the depth pass and screen effects. The environment report counts only the room.

Proposal: keep all budgets, and state that the 300 draw calls apply to the environment report. Judge a build by its frame time. The Classroom has far more furniture, so check this again there.

## Known problems

- The speed on a GTX 1660 is unknown. All measurements come from an RTX 5060.
- The measured room has no characters. Their cost is measured in Phase 8.
- The test character is only a stand-in with a simple pose.
- There is nothing to see outside the window except the sky color.

## Decision

**Approved**

- **Changes requested:** none. All budgets stay as they are, and the 300 draw calls apply to the environment report
- **Decided by, and date:** project owner, 2027-01-01
