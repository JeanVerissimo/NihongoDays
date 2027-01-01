# Review: Character Kit Test

**Status: approved by the project owner on 2027-01-01.** Built on the same day, following the [test in the kit plan](../character-kit-plan.md#test-first).

**Question:** can the kit make two girls who look good and clearly different?

Both girls are built on the plain girl base that the owner made in VRoid Studio, and they move with the five Mixamo animations that the owner downloaded.

## Results

| Step | Result |
|---|---|
| Blender opens and exports the base without changes | **Passed** for the girl, the boy and the adult woman. Expressions, joints, moving parts and triangle counts are the same before and after |
| Expressions in Unity | **Passed.** All 14 work on both girls. The eyes turn |
| Moving hair and skirt | **Passed.** In a fast half turn, the ponytail ends swing 45 cm and the skirt 18 to 19 cm. Both are still again after 3 seconds |
| Five Mixamo animations | **Passed.** Idle, walk, sit, talk and wave play on both girls, and the feet stay on the floor |
| Uniform while moving | **Passed by eye, with small flaws.** Sitting needs a correction. See below |
| Second girl from a recipe only | **Passed in part.** Her recipe needed no code of its own, but her hair, side bangs and glasses were new parts, made during this test. The first new character without any new part is still to come |
| Same recipe gives the same file | **Passed** |

| | Girl A, main | Girl B, background |
|---|---|---|
| Triangles | 33,020 of 40,000 | 17,456 of 18,000 |
| Materials | 4 of 8 | 4 of 4 |
| Largest texture | 2048 px | 2048 px (proposed limit was 1024) |
| Height | 158 cm | 165 cm |

The face alone needs 8,280 triangles, because it carries all expressions. The owner therefore raised the background limit from the proposed 15,000 to 18,000 triangles.

## What was not tested

- **Speed.** Frame time with many students was not measured.
- **Smaller textures** for background students are not built yet.
- **Skin under clothes** was checked by eye only.
- **Sitting on a real chair.** The girls were tested on an empty floor.

## Known flaws

- The Mixamo sitting clip has the legs wide apart, which does not suit a skirt. The Unity test closes the knees by script after the clip plays. This correction exists only in the local test and must become part of the character setup in Unity
- While sitting, one finger slips slightly into the skirt
- Girl B shows small dark marks at the back of the skirt when she sits. A chair back hides them
- The ends of the bob are blunt and a little ragged
- The ponytails lift almost to shoulder height in a very fast turn
- The game must switch on the built-in `sitting` shape when a girl sits down, otherwise the skirt stands out like a cone

## Files

The scripts and tests are local only since 2027-01-01.

| Item | Place |
|---|---|
| Recipes | `metadata/characters/recipes/test_girl_a.json`, `test_girl_b.json` |
| Scripts | `tools/blender/build_character.py`, `character_mesh.py`, `character_outfit.py`, `character_hair.py` |
| Tests | `tools/blender/test_character_kit.py` |
| Models, local only | `art/characters/test/` |
