# Plain Girl Base: Steps for VRoid Studio

**Status: approved on 2027-01-01 with the [character kit plan](../character-kit-plan.md). Done: the base and the five animations were received and checked on the same day.**

This makes the body that Haruka and every other girl student will share. It should look plain. Hair, uniform and colors are added later by scripts.

Button names can differ slightly between VRoid versions. If something does not match, send a screenshot instead of guessing.

## 1. Create the model

1. Open VRoid Studio and create a new model with the **feminine** base.
2. **Face:** keep the standard face. Do not change the shape, eyes or makeup.
3. **Hair:** remove the hair, or choose the shortest style if it cannot be removed. Scripts delete it later.
4. **Outfit:** choose a simple T-shirt and shorts from the items included in VRoid Studio. No socks, shoes or accessories. Scripts delete these clothes later.
5. Do not use items from Booth, VRoid Hub or other people.

## 2. Set the body

This shape is shared by all girls, so it cannot change after the test.

| Setting | Target |
|---|---|
| Height | As close to 158 cm as possible, if the program shows it. Scripts correct the rest |
| Head | Standard size. The sheet plans about 6.5 heads of total height |
| Shoulders, waist, hips, arms, legs | Standard, or slightly slimmer. Natural proportions for a high-school student |
| Chest | Small to medium, so that the vest sits flat |
| Hands and feet | Standard |

If you are unsure about a slider, leave it at its standard value.

## 3. Save the source

Save the project as `girl_base.vroid` in this folder, and create the folder if it is missing:

```text
art\characters\bases\girl\
```

Also keep a copy outside this computer's drive. This file cannot be rebuilt by a script.

## 4. Export

Export as **VRM 1.0** to `girl_base.vrm` in the same folder.

| Option | Value | Reason |
|---|---|---|
| Reduce polygons | Off | Reducing changes the shape that clothes must fit |
| Delete transparent meshes | **Off** | It removes skin under the T-shirt that the uniform needs for fitting |
| Reduce materials | Off, or the highest number | Scripts merge them later |
| Reduce bones | Off | The rig must be complete |
| Texture size | Largest offered | Scripts make the smaller versions |

**Model information**

| Field | Value |
|---|---|
| Name | `Girl Base` |
| Author | `Nihongo Days`. Do not enter your own name or email, because this text stays inside the file |
| Who may use it | Only the author |
| Redistribution and modification by others | Not allowed |

## 5. Mixamo animations

Download these five on the **default Mixamo character**. Do not upload our characters.

| Save as | Search for |
|---|---|
| `idle.fbx` | Idle, standing and calm |
| `walk.fbx` | Walking, with **In Place** ticked |
| `sit.fbx` | Sitting Idle, on a chair |
| `talk.fbx` | Talking, standing |
| `wave.fbx` | Waving, standing |

Format **FBX for Unity**, **Without Skin**, 30 frames per second, no keyframe reduction. Save them in a folder **outside the repository**, because Mixamo does not allow sharing the raw files.

## 6. Finished

Tell the agent that the base is ready and where the Mixamo folder is. The agent then checks the files before any other work and says if something must be exported again.
