# Review: school furniture, batch 2 (toward G6)

- **Items:** student desk and chair, teacher's desk, blackboard, lockers and notice board, `nd.prop.school.*`
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `renders/school-furniture/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolClassroom/Generated/SchoolClassroom.unity` (local only) | Unity |
| `art/library/school/desk_student.blend` and `desk_teacher.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the whole room | 30 desks in 5 columns and 6 rows, with enough space to walk between the columns | |
| Look at a desk and a chair up close | They look like the steel and wood furniture of a Japanese school | |
| Look at the seated character | The seat and the desk have the right height for a person of 1.56 m | |
| Look at the colors | The warm desks stand out from the pale floor and walls | |
| In Blender, move the `Drawer` object of the teacher's desk along -Y | It slides out and has a real inside | |

## Measurements

| Item | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `blackboard` | 3.60 x 0.11 x 1.20 | 276 of 2,500 | 2 |
| `chair_student` | 0.38 x 0.42 x 0.77 | 1,212 of 2,500 | 2 |
| `desk_student` | 0.65 x 0.45 x 0.70 | 844 of 2,500 | 2 |
| `desk_teacher` | 1.03 x 0.54 x 0.90 | 1,044 of 2,500 | 2 |
| `lockers_open` | 1.82 x 0.41 x 0.90 | 1,620 of 2,500 | 1 |
| `notice_board` | 1.80 x 0.02 x 0.90 | 444 of 2,500 | 2 |

| Room with furniture | Result | Budget |
|---|---|---|
| Triangles | 87,092 | 300,000 |
| Draw calls in the environment report | 228 | 300 |
| Texture memory | 51.7 MB | 512 MB |

## Known problems

- 72 draw calls are left for the ceiling lights, curtains, clock and small props.
- The blackboard, the notice boards, the lockers and the desks are empty. Chalk, notices and school things come with the props.
- The character is only a stand-in with a rough sitting pose.
- The light is still a first version.

## Decision

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
