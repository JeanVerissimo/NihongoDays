# Review: Haruka's Animations

**Status: approved by the project owner on 2027-01-01.** Built on the same day.

- **Item ID:** `nd.char.student.haruka`, version 2
- **Pictures:** `renders/haruka-animations-final/` (local only). The `.gif` files show the movement

**Question:** does Haruka move the way she should?

## Her animations

| Clip | Use | Length | Made from |
|---|---|---|---|
| `haruka_idle` | Standing | 10.0 s | Mixamo clip with 45% of the original movement, as the owner asked for a calmer version |
| `haruka_talk` | Talking | 10.3 s | Mixamo clip, unchanged |
| `haruka_wave` | Normal greeting | 3.2 s | Mixamo clip with the left arm kept down |
| `haruka_wave_excited` | Greeting when she is excited | 3.2 s | The same clip, unchanged, with both arms |

She shares walking and sitting with the classmates. All clips loop.

## Ponytails

The owner unlocked Haruka to fix a ponytail that passed through her arm while she talked.

| Measure, while talking | Before | After |
|---|---|---|
| Closest distance from the hair to the middle of an arm | 0.3 cm | 6.3 cm |
| Frames closer than 3 cm | 1% | None |

In the other three clips and while walking, the hair stays at least 6.5 cm away. Only the invisible collision shapes changed, from 22 to 40. Her shape, textures, face, expressions and joints are identical to the approved version.

## Checks

| Check | Result |
|---|---|
| Feet | They move less than 3 cm in the standing clips |
| Skin through the clothes | None seen |
| Ponytails after a fast turn | At rest within 3 seconds |
| Automatic tests | All pass |

## Limits

- The expressions in the pictures were set by the test. The clips move only the body, so the game chooses the face
- The change from one clip to the next, for example from standing to waving, was not tested. It belongs to the gameplay phase
- The speed with the added collision shapes was not measured again
- The collision shapes were added only to Haruka. The classmates are unchanged

## Your decision

Are the animations and version 2 of Haruka approved? She is then locked again.
