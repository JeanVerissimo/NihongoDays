# Review G8: The Six Classmates

**Status: approved by the project owner on 2027-01-01.** Built on the same day with the [character checklist](../character-checklist.md).

- **Item IDs:** `nd.char.student.classmate_01` to `classmate_06`
- **Pictures:** `renders/classmates/` (local only)

**Question:** do the six classmates look good together, and can you tell them apart?

## The group

| Classmate | Hair | Color | Eyes | Face | Extra | Height | Triangles |
|---|---|---|---|---|---|---|---|
| 1, approved before | Bob | Chestnut | Brown | Soft | - | 153 cm | 17,390 |
| 2 | Long straight | Black | Brown | Standard | - | 161 cm | 16,958 |
| 3 | Low ponytail | Ash blonde | Violet | Calm | Hair tie | 167 cm | 16,832 |
| 4 | Braids | Dark brown | Green | Soft | Hair ties | 150 cm | 17,948 |
| 5 | Bob | Ink blue | Violet | Calm | Glasses | 164 cm | 17,456 |
| 6 | Low ponytail | Black | Green | Standard | Hair tie, glasses | 157 cm | 17,750 |

All are within the limits for background students: 18,000 triangles, 4 materials and 1024 px textures. Classmates 2 to 6 needed only a recipe each and no new code.

## Checks

| Check | Result |
|---|---|
| Idle, walk, sit, talk and wave, front and back | No skin seen through the clothes. The braids stay in front |
| Expressions in Unity | 14 of 14 for every classmate |
| At the desks in the Classroom | All six sit correctly |
| Height | Within about 1 cm |
| The same recipe gives the same file again | Yes |
| Silhouettes | Hair and height differ. Classmates 1 and 5 have the same bob, and 3 and 6 the same ponytail. In those pairs, only height and fringe differ |

## Known flaws

- The faces are three variations of one base face, so they look related. Hair, eyes and glasses make most of the difference
- At a desk, the chair must be pulled back a few centimeters
- From behind and close up, a small dark spot is visible where a braid starts
- Braids can pass through a raised arm

## Not tested

Speed with exactly these six. The [class speed test](../performance-baseline.md#classroom-with-students) used an approved classmate and four test girls with the same hairstyles and nearly the same triangle counts.

## Your decision

Is the group approved? This completes gate G8 for the girls. Ren and the Teacher remain paused.
