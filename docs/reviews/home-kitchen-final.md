# Review: Kitchen, final

- **Item ID:** `nd.env.home.kitchen`
- **Date:** 2027-01-01

The room looks the same as in the approved layout. New are the measurements in a Windows build and the rebuild from a fresh clone.

## What to open

| File | Program |
|---|---|
| `renders/home-kitchen-final/` (local only) | Image viewer |
| `Assets/Art/Environments/HomeKitchen/Generated/HomeKitchen.unity` (local only) | Unity |
| `art/environments/home_kitchen/home_kitchen.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the room from the door | A bright morning that matches the Home Bedroom | |
| Look at the light | Soft sunlight on the table and the floor. No area is too dark or burnt out | |
| Look at the units, table and cupboard | Nothing floats, flickers or cuts into something else | |
| Look at the test characters | The colors of skin and clothes look natural | |

## Measurements

| Measure | Result | Budget |
|---|---|---|
| Triangles in the whole room | 50,804 | 300,000 |
| Draw calls in the environment report | 164 | 300 |
| Texture memory | 16.8 MB | 512 MB |
| GPU frame in a Windows build, median while turning | 1.10 ms | 6 ms, provisional |
| Draw calls in a Windows build, highest | 526 | none, builds are judged by frame time |

| Check | Result |
|---|---|
| Validator | 0 errors |
| Blender and Unity positions | All 93 meshes match within 0.2 mm |
| Automated tests | 203 Unity, 61 Blender and 22 Python tests pass |
| Anchors | All can be reached through a walkway of 0.8 m |
| Windows build | 8 measuring runs without a crash |
| Rebuild from a fresh clone plus the local asset library | Same layout and measurements for the Kitchen and the Home Bedroom. The pictures look the same |

The Home Bedroom was rebuilt too, because the Kitchen added prints to a texture that both rooms use.

The full numbers are in the [performance baseline](../performance-baseline.md).

## Known problems

- The speed on a GTX 1660 is unknown. All measurements come from an RTX 5060.
- The rare crash from the Corridor measurements did not appear here, but its cause is still not proven. See the [performance baseline](../performance-baseline.md#crash-while-measuring).
- Outside the windows is only a plain sky, as in the Home Bedroom.
- Bowls and their food are one piece, so food cannot be eaten in parts.
- Water, flames and steam are missing.
- The test characters are only stand-ins with a simple pose.

## Decision

Approval finishes the Kitchen and locks the room.

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
