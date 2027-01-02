# Review: Game Batch 1, Walking

**Status: approved by the owner on 2027-01-01.** Built on 2027-01-01 with Unity 6000.7.1f1, following the [technical plan](../technical-plan.md).

## What can be tried

Start `unity/AssetLab/Builds/Game/Nihongo Days.exe`, or open `Assets/Game/Scenes/Game.unity` and press Play.

| Key | Action |
|---|---|
| W A S D and mouse | Walk and look |
| Shift | Run |
| E | Use a door |
| 1 to 9, or mouse | Choose a place |
| Esc | Pause and quit |

All 8 places can be visited. Nobody is there yet: characters come in batch 2.

## Questions for the review

1. Is the walking speed comfortable, normal and with Shift?
2. Does the mouse turn too fast or too slowly?
3. Do you get stuck anywhere, or can you go where you should not?
4. Is the view at the right height?
5. Is the list of places at the doors clear?

## Changes after the first try

| Owner said | Before | Now |
|---|---|---|
| The view is a little too high | 1.55 m | 1.45 m |
| Running should be faster | 3 m/s | 4.5 m/s. Starting and stopping are also quicker, so the player does not slide further |

## Checks

| Check | Result |
|---|---|
| Every door in both directions | Works. Slowest change 0.19 s in the editor and below 0.1 s in the Windows build. The fade adds half a second |
| Robot walks and runs over the whole floor of each place | It reaches every marked position and never leaves a place |
| Simulated keyboard and mouse in the Windows build | Walking, doors, number keys, pause and clicking work |
| Speed at 1600 × 900 | 6.1 ms per frame in every place, which is the limit of the 165 Hz screen |
| Tests | 471 tests in the editor and 18 tests in the running game pass |

## Found and fixed

- The player could climb on the bed, the low desks and garden furniture. The step height is now 8 cm
- No panel appeared in the first build, because the scene had lost its panel settings. A test now checks this
- After a door, the player looked along a wall. Now the view goes into the room

## Known limits

- The two doors of the second class in the Corridor are always closed
- Doors do not open visibly, as planned for Day 1
- Mouse speed and view angle cannot be changed yet. The settings come in batch 6
