# Review: school props and placement, batch 3 (toward G6)

- **Items:** ceiling light, curtains, notices, blackboard writing, chalk and eraser, `nd.prop.school.*`, and the Classroom with all props and anchors
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `renders/school-props/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolClassroom/Generated/SchoolClassroom.unity` (local only) | Unity |
| `art/environments/school_classroom/school_classroom.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the whole room | It looks like a Japanese classroom on a quiet morning | |
| Read the blackboard | A greeting in the middle, with the date and 日直 (student on duty) on the right | |
| Read the notices | Club poster, timetable, goal of the month, hiragana table, library news and cleaning duty. All the Japanese is correct and natural | |
| Look at the curtains | Cream curtains, drawn back between the windows | |
| Look at the desk next to the corridor | Textbook, notebook, pencil and eraser. This is the player's desk for now | |
| Look at a school bag | It hangs by one handle on the hook of a desk | |

## Measurements

| Item | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `blackboard_eraser` | 0.16 x 0.06 x 0.04 | 88 of 500 | 1 |
| `board_writing` | 2.55 x flat x 0.69 | 1,913 of 2,500 | 1 |
| `ceiling_light` | 1.24 x 0.26 x 0.07 | 240 of 2,500 | 2 |
| `chalk_set` | 0.28 x 0.03 x 0.01 | 176 of 500 | 1 |
| `curtain_classroom` | 1.80 x 0.13 x 2.01 | 1,364 of 2,500 | 2 |
| `notices_a` | 1.48 x flat x 0.60 | 36 of 2,500 | 1 |
| `notices_b` | 1.29 x flat x 0.35 | 36 of 2,500 | 1 |

| Room with furniture and props | Result | Budget |
|---|---|---|
| Triangles | 104,981 | 300,000 |
| Draw calls in the environment report | 283 | 300 |
| Texture memory | 54.9 MB | 512 MB |

The room now has 1 CAM, 1 EXT, 3 CHR, 2 DLG and 7 INT anchors: both doors, blackboard, teacher's desk, student desk, textbook and clock. All of them can be reached through a walkway of 0.8 m.

## Known problems

- Only 17 draw calls are left, so later additions must be few or share an object.
- The player's desk is next to the corridor. The space between the other desks is narrower than 0.8 m, so a desk by the window would be hard to reach.
- The ceiling lights look white but do not light the room yet. The final light comes in the last step.
- The view outside the windows is still a plain sky color.

## Decision

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
