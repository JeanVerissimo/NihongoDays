# Review: Kitchen, layout and new assets

- **Item ID:** `nd.env.home.kitchen`
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `renders/home-kitchen/` (local only) | Image viewer |
| `Assets/Art/Environments/HomeKitchen/Generated/HomeKitchen.unity` (local only) | Unity |
| `art/environments/home_kitchen/home_kitchen.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the room from the door | A bright, friendly kitchen that belongs to the same home as the bedroom | |
| Look at the breakfast | Rice on the left, miso soup on the right, fish behind them, and chopsticks in front with their tips to the left | |
| Look at the kitchen units | Muted green fronts, a white worktop and cream tiles | |
| Compare the characters with the room | The worktop, table and cupboard have believable heights | |
| Read the calendar, milk and shopping list | 四月 with the 7th on a Wednesday, 牛乳, and 買い物 with たまご, 牛乳, パン and りんご are correct | |

## Measurements

| Item | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `counter_sink` | 1.80 x 0.65 x 1.12 | 5,768 of 8,000 | 6 |
| `counter_stove` | 0.90 x 0.65 x 1.60 | 3,952 of 8,000 | 6 |
| `fridge` | 0.60 x 0.64 x 1.70 | 1,892 of 8,000 | 3 |
| `cupboard_dish` | 0.90 x 0.46 x 1.85 | 7,380 of 8,000 | 4 |
| `hood_range` | 0.90 x 0.61 x 0.81 | 428 of 2,500 | 3 |
| `table_dining` | 1.20 x 0.80 x 0.70 | 1,052 of 2,500 | 1 |
| `lamp_pendant` | 0.39 x 0.39 x 0.72 | 896 of 2,500 | 4 |
| `rice_cooker` | 0.25 x 0.28 x 0.21 | 1,472 of 2,500 | 5 |
| `microwave` | 0.46 x 0.35 x 0.27 | 1,420 of 2,500 | 4 |
| `kettle` | 0.26 x 0.19 x 0.21 | 964 of 2,500 | 3 |
| `pot_cooking` | 0.19 x 0.34 x 0.13 | 928 of 2,500 | 3 |
| `dish_rack` | 0.42 x 0.32 x 0.24 | 1,540 of 2,500 | 3 |
| `bowl_fruit` | 0.26 x 0.26 x 0.13 | 1,652 of 2,500 | 2 |
| `mat_kitchen` | 1.20 x 0.45 x 0.01 | 472 of 2,500 | 2 |
| `bin_waste` | 0.27 x 0.38 x 0.47 | 528 of 2,500 | 4 |
| `bowl_rice` | 0.12 x 0.11 x 0.07 | 456 of 500 | 2 |
| `bowl_soup` | 0.11 x 0.11 x 0.06 | 408 of 500 | 2 |
| `plate_fish` | 0.20 x 0.20 x 0.03 | 408 of 500 | 2 |
| `plate_egg` | 0.17 x 0.17 x 0.04 | 412 of 500 | 2 |
| `cup_tea` | 0.07 x 0.07 x 0.07 | 336 of 500 | 2 |
| `chopsticks` | 0.21 x 0.03 x 0.01 | 172 of 500 | 2 |
| `milk_carton` | 0.07 x 0.07 x 0.20 | 68 of 500 | 1 |
| `board_cutting` | 0.34 x 0.22 x 0.04 | 376 of 500 | 4 |
| `calendar_wall` | 0.22 x 0.02 x 0.32 | 192 of 500 | 3 |
| `shopping_list` | 0.10 x 0.01 x 0.13 | 172 of 500 | 1 |

| Room | Result | Budget |
|---|---|---|
| Triangles | 50,804 | 300,000 |
| Draw calls in the environment report | 164 | 300 |
| Texture memory | 16.8 MB | 512 MB |

All 93 meshes match between Blender and Unity within 0.2 mm, and all anchors can be reached through a walkway of 0.8 m. 203 Unity, 61 Blender and 22 Python tests pass.

The new prints use empty space on the printed texture of the home. The areas that approved assets use did not change.

## Known problems

- Outside the windows is only a plain sky, as in the Home Bedroom.
- The food cannot be picked up or eaten in parts. Bowls and their content are one piece.
- The water, flames and steam are missing. They would be effects for a later phase.
- The chairs are the study chair of the bedroom, used four times.
- The measurements in a Windows build follow in the final review.

## Decision

Approval freezes the list of props for this room.

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
