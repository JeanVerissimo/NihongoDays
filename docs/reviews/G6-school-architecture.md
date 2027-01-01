# Review: school architecture, batch 1 (toward G6)

- **Items:** 9 modules, `nd.arch.school.*`, shown in the empty Classroom
- **Date:** 2027-01-01

The plan for the whole room is in the [brief](../briefs/school-classroom.md).

## What to open

| File | Program |
|---|---|
| `renders/school-architecture/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolClassroom/Generated/SchoolClassroom.unity` (local only) | Unity |
| `art/library/school/door_classroom.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the whole room | It reads as a Japanese classroom, even without furniture | |
| Look at the colors | Off-white walls, pale wood and blue-gray trim, clearly different from the home | |
| Look at the light | Bright, neutral daylight | |
| Look at the character at the door | The size of the door and the windows is believable for a person of 1.56 m | |
| In Blender, move a `Leaf` object along X | It slides past the other leaf | |

## Measurements

| Module | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `ceiling_tile_180` | 1.80 x 1.80 x 0.10 | 12 of 1,000 | 1 |
| `door_classroom` | 1.79 x 0.12 x 2.65 | 2,492 of 2,500 | 5 |
| `floor_board_180` | 1.80 x 1.80 x 0.10 | 12 of 1,000 | 1 |
| `wall_corner_300` | 0.10 x 0.10 x 3.00 | 12 of 500 | 1 |
| `wall_panel_180` | 1.80 x 0.12 x 3.00 | 68 of 1,000 | 3 |
| `wall_panel_door_180` | 1.80 x 0.12 x 3.00 | 144 of 1,000 | 3 |
| `wall_panel_window_180` | 1.80 x 0.12 x 3.00 | 112 of 1,000 | 3 |
| `window_classroom` | 1.70 x 0.14 x 1.86 | 1,388 of 2,500 | 4 |
| `window_corridor` | 1.70 x 0.14 x 1.86 | 1,388 of 2,500 | 4 |

| Empty room | Result | Budget |
|---|---|---|
| Triangles | 18,344 | 300,000 |
| Draw calls in the environment report | 96 | 300 |
| Texture memory | 48.6 MB | 512 MB |

## Known problems

- The door uses almost its whole triangle budget.
- The frosted panes are solid, so no shapes show through them from the corridor.
- There is nothing outside the windows or behind the open door except a plain sky color.
- The light is a first version. It is tuned again when the furniture is in place.
- There are no columns. The Corridor may need them.

## Decision

**Approved**

- **Changes requested:** none. The Classroom gets 30 student desks
- **Decided by, and date:** project owner, 2027-01-01
