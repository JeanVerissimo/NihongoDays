# Review: Haruka (G7b)

**Status: approved by the project owner on 2027-01-01, together with the character checklist.** Built on the same day from the owner's VRoid face and the [approved design](../characters/haruka.md).

- **Item ID:** `nd.char.student.haruka`
- **Pictures:** `renders/haruka/` (local only)

## Check of the VRoid export

| Check | Result |
|---|---|
| Body, joints and height | Identical to the girl base, so the uniform fits |
| Face | Changed by up to 11 mm, as intended |
| Expressions | All 14 |
| Author | `Nihongo Days`. No personal data |

## What was built

| Part | Result |
|---|---|
| Face | The owner's face and eyebrow shape. Eyebrows in the hair color, amber eyes, light smile at rest |
| Happy | Wide smile with the eyes still visible, as designed |
| Hair | New round fringe in two layers, loose strands, high side ponytails with pink tips, straight parting at the back |
| Bows | Ribbon red in front of a black ribbon with a hanging end |
| Sitting | New Unity component `SeatedPose`. It closes the knees, lifts the hands and bends the skirt |

## Measurements

| Measure | Result | Limit |
|---|---|---|
| Triangles | 35,396 | 40,000 |
| Materials | 4 | 8 |
| Largest texture | 2048 px | 2048 px |
| Height without hair | 158 cm | 158 cm, 1 cm tolerance |
| Ponytail ends in a fast half turn | Swing 45 cm, still again after 3 seconds | - |

The five Mixamo animations play without visible skin through the clothes. She was also checked on a student chair in the Classroom and standing in the Bedroom. All automatic tests pass.

## Compared with the uniform reference sheet

The girl on the sheet also has red hair with black ribbons at the sides and hair that turns pink, and her vest is red too. The general type is therefore similar. These points are different:

| | Haruka | Reference |
|---|---|---|
| Hair | Everything tied into two thick ponytails | Mostly loose, with two small side tails |
| Fringe | Round and even | Parted, with long points between the eyes |
| Hair decoration | Red bows | Pink roses |
| Eyes | Amber, large and round | Rose, narrower |
| Uniform | Navy neck bow, crest, navy knee-length skirt, dark knee socks | Thin black ribbon, short dark skirt, white thigh-high socks |

This is a comparison by eye, not legal advice.

## Known flaws

- In a very fast turn, the ponytails lift almost to shoulder height
- At a desk, the chair must be pulled back a few centimeters, or the desk edge touches the vest
- She waves and talks with the general Mixamo clips. A cheerful animation set does not exist yet

## Not tested

- Speed with several characters. This is measured when Ren exists
- Import in a fresh clone. The models are local files and are not in Git

## Your decisions

1. Is Haruka approved?
2. Is the [character checklist](../character-checklist.md) approved as the standard for the next characters?
