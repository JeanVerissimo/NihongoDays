# Character Kit Plan

**Status: approved by the project owner on 2027-01-01.** The kit test was approved on the same day, with a limit of 18,000 triangles for background students.

Characters will work like the props: shared parts, one small file per character, and scripts that build and check the result. In this document, "you" means the project owner.

## Who does what

| You | The agent |
|---|---|
| Make the base bodies and the main faces in VRoid Studio, following written steps | Everything after the export: clothes, hair, colors, hair movement, rig, checks, Unity |
| Download five Mixamo animations | Set them up and test them in Unity |
| Compare pictures and approve | Prepare the pictures |

VRoid Studio is operated by hand, so the agent cannot run it. The steps for the first base are in [Plain girl base](characters/vroid-base-girl.md).

## The kit

| Part | Contents | Made by |
|---|---|---|
| Bodies | Girl, boy, adult woman, adult man. Each keeps one fixed shape, and only its overall height changes | You, in VRoid |
| Faces | Own face for each main character. Variations of the base face for the others | You for main characters, scripts for the others |
| Hair | Front, back and tail pieces that can be combined. Long pieces carry their own movement | Scripts |
| Outfits | Made to fit one body. The school uniform comes first | Scripts |
| Accessories | Ribbons, bows, glasses, hair clips | Scripts |
| Expressions | One set of 14 for everyone, listed in `standards.json` | From the VRoid base |
| Animations | One set for everyone, plus a style: cheerful, calm or strict | Mixamo |

Only the bodies and outfits for Haruka, Ren and the Teacher are planned now. A body that no character needs is not made.

### One recipe per character

```json
{
  "id": "nd.char.student.haruka",
  "level": "main",
  "body": "student_girl",
  "height_m": 1.58,
  "model": "art/characters/student/haruka/haruka.vrm",
  "face": "standard",
  "brows": "own",
  "smile": 0.5,
  "happy_eyes": 0.3,
  "eyes": "amber",
  "hair": ["bangs_layered", "twin_tails_long"],
  "hair_color": "coral_red",
  "outfit": "uniform_girl",
  "accessories": ["ribbon_black", "bow_red"],
  "animations": "cheerful"
}
```

`model` is only for main characters: it names the VRoid export with their own face. `brows`, `smile` and `happy_eyes` are optional. The steps for a new character are in the [character checklist](character-checklist.md).

One command reads the recipe, builds the VRM, checks it and takes the review pictures. Personality and dialogue belong to a later phase and get their own file, so that text changes never touch the model.

## Two levels

| | Main characters | Background students |
|---|---|---|
| Who | Haruka, Ren, Teacher | 6 classmates, decided by the owner on 2027-01-01 |
| Face and hair | Own design | Combined from the kit |
| Approval | Design sheet, then finished model | One line-up picture for the whole group |
| Triangles | 40,000 (approved) | 18,000 (approved after the kit test) |
| Materials | 8 (approved) | 4 (approved) |
| Largest texture | 2048 px (approved) | 1024 px (approved) |
| Hair and skirt movement | Full | Short and simple, or none |
| Expressions | All 14 | All 14 |

The first background student reaches all of these limits. The owner approved them in the [review](reviews/background-student-01.md).

Worst case for one classroom: 3 main characters and 10 background students are 300,000 triangles, on top of a room of up to 300,000. Measured on 2027-01-01: 1.94 ms of GPU time at most on the development computer, see the [performance baseline](performance-baseline.md#classroom-with-students).

## Test first

**Done on 2027-01-01 with the owner's plain girl base and five Mixamo animations, approved by the owner on the same day.** Haruka comes next. See the [test review](reviews/character-kit-test.md).

The test answers one question: **can the kit make two girls who look good and clearly different?** It uses one plain base and no final character.

| Step | Work | Passes when |
|---|---|---|
| 1 | You export the plain girl base | The file has a body, a face, 14 expressions and a valid rig |
| 2 | Blender opens and exports it without any change | All expressions and the eye movement still work in Unity. New hair joints move |
| 3 | Uniform on the base | No skin shows through in idle, walk, sit, talk and wave |
| 4 | Girl 1: one long hairstyle | You like the hair from the front, side and back |
| 5 | Girl 2: other hair, colors, face and height, from a recipe only | No new code was needed. You can tell both girls apart, also as black silhouettes |
| 6 | Measurements | Girl 1 fits the main budget, and girl 2 fits the background budget or gives us a better number |

**You then decide from one folder of pictures:**

| Result | What happens |
|---|---|
| Everything is good | The kit is used as planned and Haruka is built |
| Hair is not good enough | You make hair in VRoid, and scripts do the rest |
| Faces look too alike | You make a few extra faces on the same base in VRoid |
| Expressions do not survive Blender | The face stays as VRoid exported it, and only clothes and hair are added |
| The uniform does not fit well | Stop and review the plan before any character is built |

## Order of work

**Change on 2027-01-01:** the owner wants only characters on the girl body for now. Steps 1 to 5 are done. Steps 6 and 7 are paused, and step 8 comes next with girls only. It started with more [kit parts](reviews/kit-parts-and-class-speed.md), and the [six classmates](reviews/G8-classmates.md) are built and approved. [Haruka's own animations](reviews/haruka-animations.md) are approved too.

**Second change on 2027-01-01:** only Ren is paused. The [Teacher](reviews/teacher.md) is built on the adult woman and approved. Her body differs from the girl's, so she has her own clothes, but hair, expressions and animations work for both bodies.

| Step | Result | Your approval |
|---|---|---|
| 1 | This plan and [Haruka's design sheet](characters/haruka.md) | Plan and **G7a** |
| 2 | Plain girl base and Mixamo downloads, made by you | - |
| 3 | Kit test | Test result |
| 4 | Haruka: you make her face, scripts do the rest | **G7b** |
| 5 | One background student from a recipe only | Same review as Haruka |
| 6 | Ren, on the boy body | G8 |
| 7 | Teacher, on an adult body | G8 |
| 8 | The other background students | G8, as a group |

If step 5 needs new code, the kit is fixed before Ren starts.

## Checks

| Check | How |
|---|---|
| Budgets, 14 expressions, required joints, license fields, height within 1 cm | Script |
| Every part named in a recipe exists and fits the chosen body | Script |
| The same recipe gives the same model again | Script |
| VRMs import in a fresh clone without manual steps | Script |
| Skin showing through clothes during the five animations | Script finds suspicious frames, you look at the pictures |
| Look-alikes: all characters side by side, in color and as silhouettes | Review |
| No likeness to the characters on the uniform reference sheets | Review |

Body skin hidden by clothes is removed from finished characters. Characters are always shown dressed, including in test pictures.

## Files

| Item | Place | In Git |
|---|---|---|
| Recipes | `metadata/characters/recipes/` | Yes |
| Character scripts | `tools/blender/` | No, local only since 2027-01-01 |
| VRoid bases and exports | `art/characters/bases/` | No, local only |
| Parts and finished `.blend` files | `art/characters/` | No, local only |
| Finished VRMs | `unity/AssetLab/Assets/Art/Characters/` | No, local only |

**Backup.** Most art so far can be rebuilt from scripts. A `.vroid` file cannot: if the drive fails, the face has to be made again by hand. Please copy each finished `.vroid` to a USB stick or a private cloud folder. This costs nothing and the files are small enough for free storage. Do the same with the character scripts, because GitHub no longer receives them.

## Open points

| Point | Needed by |
|---|---|
| **VRoid terms on character tools.** The owner supplied the full [guidelines](https://vroid.com/en/studio/guidelines) on 2027-01-01. Commercial use, editing in other software and use in games are allowed for preset items without special clauses, and nothing in them limits how many characters one base may have. But an application that outputs 3D models made of combined or changed VRoid meshes needs a license from pixiv, unless only its author uses it. So the game must never contain a character creator based on these meshes, and the owner decided to keep the character scripts local, because others could run them with their own VRoid files. Versions from before this decision remain in the public Git history | Decided on 2027-01-01 |
| The owner already exported a boy and an adult woman from VRoid. Both have all 14 expressions. The boy's body has the same triangle count as the test girl's, and the adult woman's does not (8,772 instead of 8,096), so clothes may not transfer to her directly | The Teacher got her own clothes on 2027-01-01. The boy is checked before step 6 |

Answered: the Teacher is a woman of about 29. The group has 6 background students, counting the first one.
