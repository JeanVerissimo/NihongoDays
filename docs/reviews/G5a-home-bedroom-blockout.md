# Review: Home Bedroom blockout (G5a)

- **Item ID:** `nd.env.home.bedroom`
- **Date:** 2027-01-01

The blockout sets the layout, the sizes and the anchors. It already uses the approved assets, so no gray boxes were needed. The small dressing props follow after this review.

## What to open

| File | Program |
|---|---|
| `renders/home-bedroom-blockout/` (local only) | Image viewer |
| `Assets/Art/Environments/HomeBedroom/Generated/HomeBedroom.unity` (local only) | Unity |
| `art/environments/home_bedroom/home_bedroom.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the plan | Bed, desk, shelf, wardrobe and door are where you want them | |
| Look at the room from the entrance | The desk, bed and bookshelf are easy to see, and the room feels right for a student | |
| Compare the furniture with the test character | The sizes look believable for a person of 1.56 m | |
| Look at the free floor | There is enough space for two characters and a conversation | |
| Check the anchors in the plan | Blue is the camera, orange a character, pink a dialogue position, green an interaction and red the exit | |

## Measurements

| Measure | Result | Budget |
|---|---|---|
| Triangles | 25,116 | 300,000 |
| Draw calls | 54 | 300 |
| Texture memory | 16.4 MB | 512 MB |

| Check | Result |
|---|---|
| Blender and Unity positions | All meshes match within 0.2 mm |
| Anchors | 1 CAM, 2 CHR, 1 DLG, 1 EXT, 7 INT |
| Clear walkway of 0.8 m from the door to every anchor | Yes |

The draw calls are counted without shadows. The final review measures them in a build.

## Known problems

- The test character looks almost white. Its light and materials are tuned before the final review.
- The desk, the shelves and the front left corner are still empty.
- The clock always shows 12:00, and the lamp gives no light.

## Decision

**Approved**

- **Changes requested:** none. The front left corner stays open as walking space
- **Decided by, and date:** project owner, 2027-01-01
