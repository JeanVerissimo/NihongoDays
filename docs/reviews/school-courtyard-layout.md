# Review: Courtyard, layout and new assets

- **Item ID:** `nd.env.school.courtyard`
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `renders/school-courtyard/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolCourtyard/Generated/SchoolCourtyard.unity` (local only) | Unity |
| `art/environments/school_courtyard/school_courtyard.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the courtyard from the entrance | A bright spring day at the same school as the other rooms | |
| Look at the cherry trees from far and near | They look soft and painted, and not too pink | |
| Look at the building from the gate | It fits the rooms inside: off-white, blue-gray, two floors | |
| Look over the fence | The neighborhood stays in the background | |
| Read the signs and the notice board | The Japanese is correct and natural | |
| Compare the characters with the courtyard | Benches, fountain, bicycles and gate have believable sizes | |

## Measurements

| Item | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `canopy_entrance` | 4.16 x 1.73 x 2.97 | 316 of 2,500 | 3 |
| `door_entrance` | 3.00 x 0.18 x 2.62 | 804 of 2,500 | 4 |
| `floor_curb_180` | 1.80 x 0.12 x 0.08 | 12 of 1,000 | 1 |
| `floor_grass_180` | 1.80 x 1.80 x 0.10 | 12 of 1,000 | 1 |
| `floor_paving_180` | 1.80 x 1.80 x 0.10 | 12 of 1,000 | 1 |
| `gate_main` | 3.66 x 0.48 x 2.03 | 576 of 2,500 | 6 |
| `view_town` | 219.87 x 219.87 x 113.84 | 4,584 of 8,000 | 11 |
| `wall_facade_180` | 1.80 x 0.23 x 3.60 | 32 of 1,000 | 3 |
| `wall_facade_entrance_360` | 3.60 x 0.23 x 3.60 | 72 of 1,000 | 3 |
| `wall_facade_window_180` | 1.80 x 0.26 x 3.60 | 420 of 1,000 | 5 |
| `wall_fence_180` | 1.80 x 0.16 x 1.84 | 216 of 1,000 | 2 |
| `wall_parapet_180` | 1.80 x 0.27 x 0.58 | 24 of 1,000 | 2 |
| `bed_tulips` | 1.80 x 0.90 x 0.63 | 3,420 of 8,000 | 4 |
| `bench_garden` | 1.60 x 0.53 x 0.85 | 1,252 of 2,500 | 2 |
| `bench_ring` | 2.39 x 2.08 x 0.42 | 2,400 of 2,500 | 2 |
| `bicycle_blue` | 0.57 x 1.74 x 0.98 | 3,552 of 8,000 | 5 |
| `bicycle_wine` | 0.57 x 1.74 x 0.98 | 3,552 of 8,000 | 5 |
| `board_outdoor` | 2.34 x 0.38 x 1.97 | 524 of 2,500 | 4 |
| `can_watering` | 0.47 x 0.22 x 0.31 | 628 of 2,500 | 2 |
| `clock_yard` | 0.67 x 0.32 x 3.33 | 1,376 of 2,500 | 3 |
| `fountain_drinking` | 1.93 x 0.57 x 1.22 | 1,076 of 2,500 | 6 |
| `grass_tufts` | 1.74 x 1.76 x 0.08 | 2,085 of 2,500 | 1 |
| `hedge_clipped` | 1.83 x 0.58 x 0.97 | 1,908 of 2,500 | 1 |
| `petals_fallen` | 3.07 x 3.06 x 0.01 | 1,680 of 2,500 | 1 |
| `planter_pansies` | 0.60 x 0.60 x 0.50 | 1,998 of 2,500 | 4 |
| `rack_bicycle` | 2.30 x 0.41 x 0.37 | 1,336 of 2,500 | 1 |
| `shrub_azalea` | 1.05 x 0.82 x 0.61 | 1,772 of 2,500 | 1 |
| `sign_bicycles` | 0.62 x 0.04 x 1.32 | 228 of 500 | 2 |
| `sign_flowers` | 0.55 x 0.04 x 0.64 | 228 of 500 | 2 |
| `sign_welcome` | 0.48 x 0.43 x 1.75 | 552 of 2,500 | 2 |
| `tree_cherry_a` | 4.41 x 4.64 x 5.03 | 7,266 of 8,000 | 2 |
| `tree_cherry_b` | 4.03 x 4.40 x 4.56 | 7,266 of 8,000 | 2 |
| `tree_cherry_large` | 6.86 x 6.54 x 6.45 | 7,942 of 8,000 | 2 |

| Courtyard | Result | Budget |
|---|---|---|
| Triangles | 221,148 | 300,000 |
| Draw calls in the environment report | 193 | 300 |
| Texture memory | 61.3 MB | 512 MB |

All 392 meshes match between Blender and Unity within 0.2 mm, and all anchors can be reached through a walkway of 0.8 m. 403 Unity, 97 Blender and 22 Python tests pass.

The builder now supports places in the open air. The Club Room was rebuilt with it: its layout and measurements are the same, and its picture looks the same.

## Known problems

- The school has no name yet, so the plate at the gate only says 正門 (main gate).
- Plants stand still. Wind and falling petals are not part of this step.
- The trees have no simpler version for a distance. The final review measures whether they need one.
- The test characters cannot sit on the benches yet.
- The measurements in a Windows build follow in the final review.

## Decision

Approval freezes the list of props for this place.

**Approved.** The plate at the gate keeps the text 正門

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
