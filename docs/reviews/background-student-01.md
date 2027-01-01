# Review: First Background Student

**Status: approved by the project owner on 2027-01-01.** Built on the same day with the [character checklist](../character-checklist.md).

- **Item ID:** `nd.char.student.classmate_01`
- **Pictures:** `renders/background-student/` (local only)

**Question:** can a recipe alone make a new student?

## Result

**Yes.** The first build used only a new recipe of 13 lines and no new code. It gave a complete student with all expressions, the uniform and moving hair.

The pictures then showed weak points of the kit, which were fixed for all later students:

| Weak point | Fix |
|---|---|
| The ends of the bob looked like a comb | The ends now overlap and form an even line |
| The ears came through the hair | More room at the sides |
| The roots of the loose strands were visible | The roots end in a point |
| Textures were 2048 px | Background students now get 1024 px |
| The build script saved her with the test models | Finished students get their own folder and a place in the Unity project |

## Measurements

| Measure | Result | Limit |
|---|---|---|
| Triangles | 17,390 | 18,000 |
| Materials | 4 | 4 |
| Largest texture | 1024 px | 1024 px |
| Height | 153 cm | 1 cm tolerance |
| Expressions | 14 of 14 | 14 |

She was checked in the five animations, at a desk in the Classroom and in the Bedroom. All automatic tests pass.

## Limits of the kit today

| Part | Choices |
|---|---|
| Hairstyles | Twin tails, which belong to Haruka, and one bob |
| Fringes | 3 |
| Hair colors | 3, and coral red belongs to Haruka |
| Faces | 3 variations of the base face |
| Extras | Glasses |

This is not enough for 5 to 10 students who look different. The group needs about 3 more hairstyles and 2 or 3 more hair colors. New parts need code once and are then free to use in every recipe. Boys need the boy body and his uniform, which come with Ren.

## Known flaws

- At a desk, the chair must be pulled back a few centimeters, as with Haruka
- While sitting without a chair, small dark marks are visible at the back of the skirt
- The shoulders are slightly angular from close up, because of the lower triangle count

## Not tested

Speed with a full class. This is measured before the group is built.

## Your decisions

1. Is this student approved?
2. Are 4 materials and 1024 px approved as limits for background students?
