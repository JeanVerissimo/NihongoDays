# Review: Corridor, layout and new assets

- **Item ID:** `nd.env.school.corridor`
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `renders/school-corridor/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolCorridor/Generated/SchoolCorridor.unity` (local only) | Unity |
| `art/environments/school_corridor/school_corridor.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look down the corridor from both ends | It looks like the corridor of a Japanese school and matches the Classroom | |
| Compare the characters with the room | The corridor feels neither too narrow nor too wide | |
| Look at the sink | Pale blue tiles and four taps, below a window | |
| Read the class signs and the red sign | 二年一組, 二年二組 and 消火器 are correct | |
| Look at the stairs door | A plain steel double door with frosted panes | |

## Measurements

| Item | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `wall_panel_045` | 0.45 x 0.12 x 3.00 | 68 of 1,000 | 3 |
| `floor_board_090` | 1.80 x 0.90 x 0.10 | 12 of 1,000 | 1 |
| `ceiling_tile_090` | 1.80 x 0.90 x 0.10 | 12 of 1,000 | 1 |
| `door_hall` | 1.79 x 0.16 x 2.65 | 1,520 of 2,500 | 4 |
| `notices_hall` | 1.40 x flat x 0.60 | 36 of 2,500 | 1 |
| `class_sign_a` | 0.02 x 0.21 x 0.43 | 112 of 500 | 2 |
| `class_sign_b` | 0.02 x 0.21 x 0.43 | 112 of 500 | 2 |
| `sink_hall` | 1.78 x 0.49 x 0.86 | 1,244 of 2,500 | 4 |
| `fire_extinguisher` | 0.19 x 0.20 x 1.12 | 492 of 500 | 3 |

| Room | Result | Budget |
|---|---|---|
| Triangles | 42,375 | 300,000 |
| Draw calls in the environment report | 221 | 300 |
| Texture memory | 50.7 MB | 512 MB |

All 145 meshes match between Blender and Unity within 0.2 mm, and all anchors can be reached through a walkway of 0.8 m.

## Known problems

- The view outside is the same as in the Classroom, although these windows are on the other side of the building.
- The window at the far end is frosted, because there is no scenery on that side.
- All doors are closed, and nothing is modeled behind them.
- The measurements in a Windows build follow in the final review.

## Decision

Approval freezes the list of props for this room.

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
