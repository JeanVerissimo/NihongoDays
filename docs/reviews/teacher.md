# Review: The Teacher

**Status: waiting for the project owner.** Built on 2027-01-01 from the owner's adult woman model and the [design](../characters/teacher.md).

- **Item ID:** `nd.char.teacher.teacher_01`
- **Pictures:** `renders/teacher/` (local only)

**Question:** is this the teacher you described?

## Result

| Measure | Result | Limit |
|---|---|---|
| Triangles | 34,872 | 40,000 |
| Materials | 4 | 8 |
| Largest texture | 2048 px | 2048 px |
| Height | 168 cm | - |

Only the body and face come from the owner's model. Its clothes and hair are not used.

## Checks

| Check | Result |
|---|---|
| Expressions in Unity | 14 of 14 |
| Idle, walk, sit, talk and wave, from the front, side and back | No skin seen through the clothes |
| Hair after a fast half turn | At rest within 3 seconds |
| On a chair, and behind the teacher's desk | Fits |
| Haruka and the classmates | The changed scripts give the same files as before |
| Automatic tests | 453 Unity tests and all Blender and Python tests pass |

## Walking

The general walk has long steps that stretch a pencil skirt. She has her own clip, `teacher_walk`, with 60% of that movement.

## Known flaws

- While she walks, the hem of the skirt is not straight, because each side follows its own leg
- Hair strands beside the face stay a little apart from the chest when seen from the side
- The tights have one painted color with lighter shins. They are not really transparent
- The closed mouth is a very thin line from far away
- Her speed was not measured. She has about as many triangles as Haruka

## Open

- **The VRoid file of this model is missing.** Only the exported `.vrm` was found. Without the `.vroid`, her face cannot be edited in VRoid Studio later
- She has no name

## Your decision

Is the Teacher approved, or what should change?
