# Review: Cafeteria, layout and new assets

- **Item ID:** `nd.env.school.cafeteria`
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `renders/school-cafeteria/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolCafeteria/Generated/SchoolCafeteria.unity` (local only) | Unity |
| `art/environments/school_cafeteria/school_cafeteria.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the room from the door | A bright lunch room that belongs to the same school as the Classroom | |
| Follow a visitor: menu, ticket machine, counter, table, return hatch | The way is clear, and nothing blocks it | |
| Look at the meals up close | The set of the day, curry rice and ramen can be recognized and look tasty | |
| Compare the characters with the room | The tables, chairs, counter and machines have believable heights | |
| Read the signs | ごはん, 定食, めん and 返却口 are correct | |
| Read the menu and the ticket machine | The dishes are natural for a school, and both show the same prices | |

## Measurements

| Item | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `worktable_kitchen` | 1.79 x 0.70 x 2.01 | 5,392 of 8,000 | 2 |
| `range_kitchen` | 1.79 x 0.80 x 2.45 | 3,360 of 8,000 | 3 |
| `machine_vending` | 1.00 x 0.72 x 1.83 | 3,212 of 8,000 | 4 |
| `station_return` | 1.80 x 0.78 x 1.95 | 2,868 of 8,000 | 4 |
| `counter_serving` | 1.80 x 0.97 x 1.36 | 1,172 of 8,000 | 4 |
| `fridge_kitchen` | 0.88 x 0.80 x 1.90 | 860 of 8,000 | 2 |
| `pans_serving` | 0.96 x 0.38 x 0.24 | 2,056 of 2,500 | 2 |
| `meal_set` | 0.40 x 0.30 x 0.09 | 1,648 of 2,500 | 1 |
| `dispenser_water` | 0.60 x 0.46 x 1.35 | 1,368 of 2,500 | 5 |
| `jar_rice` | 0.43 x 0.35 x 0.38 | 1,196 of 2,500 | 3 |
| `meal_ramen` | 0.40 x 0.30 x 0.13 | 1,152 of 2,500 | 1 |
| `meal_curry` | 0.40 x 0.30 x 0.09 | 792 of 2,500 | 1 |
| `trays_stack` | 0.41 x 0.30 x 0.19 | 772 of 2,500 | 1 |
| `table_cafeteria` | 1.80 x 0.80 x 0.70 | 768 of 2,500 | 2 |
| `chair_cafeteria` | 0.41 x 0.44 x 0.78 | 488 of 2,500 | 1 |
| `menu_cafeteria` | 1.50 x 0.02 x 0.78 | 444 of 2,500 | 2 |
| `condiments` | 0.25 x 0.10 x 0.18 | 400 of 2,500 | 1 |
| `machine_ticket` | 0.54 x 0.43 x 1.55 | 376 of 2,500 | 3 |
| `sign_set` | 0.82 x 0.02 x 0.57 | 60 of 500 | 1 |
| `sign_rice` | 0.82 x 0.02 x 0.57 | 60 of 500 | 1 |
| `sign_noodles` | 0.82 x 0.02 x 0.57 | 60 of 500 | 1 |
| `sign_return` | 0.82 x 0.02 x 0.57 | 60 of 500 | 1 |
| `poster_meal` | 0.34 x 0.00 x 0.52 | 12 of 500 | 1 |

| Room | Result | Budget |
|---|---|---|
| Triangles | 125,759 | 300,000 |
| Draw calls in the environment report | 296 | 300 |
| Texture memory | 62.9 MB | 512 MB |

All 291 meshes match between Blender and Unity within 0.2 mm, and all anchors can be reached through a walkway of 0.8 m. 292 Unity, 79 Blender and 22 Python tests pass.

## Known problems

- The room is only 4 draw calls below its budget, because it has 54 chairs. New props need another prop to be removed or materials to be shared.
- A meal is one piece with its tray. A single bowl cannot be taken off.
- All chairs have the same color, which keeps the number of draw calls low.
- The measurements in a Windows build follow in the final review.

## Decision

Approval freezes the list of props for this room.

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
