# Review: Character Kit Test

**Status: waiting for the owner's decision.** Built on 2027-01-01, following the [test in the kit plan](../character-kit-plan.md#test-first).

**Question:** can the kit make two girls who look good and clearly different?

The owner asked to use the existing models for now. The test therefore uses the sample girl from VRoid Studio instead of the plain base. She is a stand-in: no finished character may be built on her.

## Results

| Step | Result |
|---|---|
| Blender opens and exports the base without changes | **Passed** for the girl, the boy and the adult woman. Expressions, joints, moving parts and triangle counts are the same before and after |
| Expressions in Unity | **Passed.** All 14 work on both girls. The eyes turn |
| Moving hair and skirt | **Passed.** In a fast half turn, the ponytail ends swing 45 cm and the skirt 17 to 18 cm. Both are still again after 3 seconds |
| Uniform in five poses | **Passed by eye, with one flaw.** See below |
| Second girl from a recipe only | **Passed in part.** Her recipe needed no code of its own, but her hair, side bangs and glasses were new parts, made during this test. The first new character without any new part is still to come |
| Same recipe gives the same file | **Passed** |

| | Girl A, main | Girl B, background |
|---|---|---|
| Triangles | 32,729 of 40,000 | 16,603 (proposed limit was 15,000) |
| Materials | 4 of 8 | 4 of 4 |
| Largest texture | 2048 px | 2048 px (proposed limit was 1024) |
| Height | 158 cm | 165 cm |

The face alone needs 7,147 triangles, because it carries all expressions. **Proposal: raise the background limit to 18,000 triangles.** The smaller textures for background students are not built yet.

## What was not tested

- **Mixamo animations.** The files are not downloaded yet, so the five movements are still poses made by script. Real walking can show problems that a pose does not.
- **Speed.** Frame time with many students was not measured.
- **Your own base.** The clothes must be fitted again when it replaces the sample girl.
- **Skin under clothes** was checked by eye only.

## Known flaws

- Girl B shows a small dark patch at the back of the skirt when she sits. A chair back hides it
- From a low camera in front, the dark shorts are visible while sitting
- The ends of the bob are blunt and a little ragged
- The ponytails lift almost to shoulder height in a very fast turn
- The game must switch on the built-in `sitting` shape when a girl sits down, otherwise the skirt stands out like a cone

## Files

| Item | Place |
|---|---|
| Recipes | `metadata/characters/recipes/test_girl_a.json`, `test_girl_b.json` |
| Scripts | `tools/blender/build_character.py`, `character_mesh.py`, `character_outfit.py`, `character_hair.py` |
| Tests | `tools/blender/test_character_kit.py` |
| Models, local only | `art/characters/test/` |
