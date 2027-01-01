# Review: home architecture, batch 1 (G4)

- **Items:** 11 modules, `nd.arch.home.*`
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `Assets/_Samples/Kit_HomeArchitecture.unity` (local only) | Unity |
| `art/library/home/door_interior.blend` and `window_sliding.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look around the room in the Unity scene | A 3.6 x 4.5 m bedroom shell. No lines between modules and no dark smudges in corners | |
| Compare the colors with style sample A | Cream walls, light oak floor, white trim | |
| In Blender, rotate `SM_DoorInterior_Leaf_LOD0` around Z | It turns on its hinge and opens into the room | |
| In Blender, move a `Sash` object along X | It slides past the other sash | |

## Measurements

| Module | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `ceiling_plain_090` | 1.80 x 0.90 x 0.10 | 12 of 1,000 | 1 |
| `ceiling_plain_180` | 1.80 x 1.80 x 0.10 | 12 of 1,000 | 1 |
| `door_interior` | 1.02 x 0.17 x 2.08 | 2,056 of 2,500 | 3 |
| `floor_wood_090` | 1.80 x 0.90 x 0.10 | 12 of 1,000 | 1 |
| `floor_wood_180` | 1.80 x 1.80 x 0.10 | 12 of 1,000 | 1 |
| `wall_corner` | 0.10 x 0.10 x 2.40 | 12 of 500 | 1 |
| `wall_door_180` | 1.80 x 0.12 x 2.40 | 92 of 1,000 | 2 |
| `wall_solid_090` | 0.90 x 0.12 x 2.40 | 44 of 1,000 | 2 |
| `wall_solid_180` | 1.80 x 0.12 x 2.40 | 44 of 1,000 | 2 |
| `wall_window_180` | 1.80 x 0.12 x 2.40 | 96 of 1,000 | 2 |
| `window_sliding` | 1.36 x 0.15 x 1.19 | 968 of 2,500 | 3 |

## Known problems

- The room is lit for review only. The final light is set in Phase 6.
- The door and window do not move by themselves yet. Their parts are separate and have the right pivots.
- There is nothing outside the window except a plain sky color.

## Decision

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
