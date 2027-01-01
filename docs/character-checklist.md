# Character Checklist

**Status: approved by the project owner on 2027-01-01 with the [G7b review](reviews/G7b-haruka.md).**

Follow these steps to add a character. The reasons are in the [character kit plan](character-kit-plan.md), and the limits are in the [production standards](production-standards.md).

## Main character

1. **Design:** write `docs/characters/<name>.md`. The owner approves it.
2. **Face:** the owner opens the base `.vroid`, saves it under the new name and changes only the face. Body, height and head size stay the same.
3. **Export:** VRM 1.0 to `art/characters/<area>/<name>/<name>.vrm`, next to the `.vroid`, with the settings from the [base steps](characters/vroid-base-girl.md#4-export).
4. **Check the export:** the body and joints must be identical to the base, and the author must be `Nihongo Days`.
5. **Recipe:** copy `metadata/characters/recipes/haruka.json` and change the values.
6. Continue with the steps for both.

## Background student

1. **Recipe:** copy `metadata/characters/recipes/classmate_01.json` and change hair, colors, face and height. Leave out `model`.
2. Continue with the steps for both.

## Both

The character scripts are only on the owner's computer. A clone of the repository does not contain them.

1. **Build:** `blender -b -P tools/blender/build_character.py -- metadata/characters/recipes/<name>.json`
2. **Test in Blender:** `blender -b -P tools/blender/test_character_kit.py`
3. **Test in Unity:** run the `CharacterTests`. If a VRM was not imported, reimport the file.
4. **Look at the character** in idle, walk, sit, talk and wave, with every expression, from the front, side and back.
5. **Compare** with all other characters, in color and as silhouettes, and with the uniform reference sheets.
6. **Metadata:** add `metadata/characters/<id>.json` and run `python tools/validate/validate.py`.

## Animations

1. **Download** the Mixamo clips on the default Mixamo character, with the settings from the [base steps](characters/vroid-base-girl.md#5-mixamo-animations).
2. **Save** them in `Assets/_ThirdPartyLocal/Mixamo/` of the Unity project. This folder is never in Git.
3. **List** the clip and its change, if it needs one, in `CharacterAnimations.cs`.
4. **Build:** choose **Nihongo Days > Build Character Animations** in Unity. The finished clips are saved in `Assets/Art/Characters/Animations/`, which is local too.

## In a Unity scene

| Component | Purpose |
|---|---|
| `CharacterExposure` | Keeps the colors natural in the light of the room |
| `SeatedPose` | Switch on `seated` while a sitting animation plays. It closes the knees, lifts the hands off the skirt and bends the skirt |

Without `SeatedPose`, the skirt does not follow the legs on a chair.
