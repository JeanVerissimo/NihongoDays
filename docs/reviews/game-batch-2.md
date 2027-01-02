# Review: Game Batch 2, Talking

**Status: approved by the owner on 2027-01-01.** Built on 2027-01-01 with Unity 6000.7.1f1, following the [technical plan](../technical-plan.md).

## What can be tried

Start `unity/AssetLab/Builds/Game/Nihongo Days.exe`.

1. Open the bedroom door and choose the Courtyard. **Haruka** turns to you and waves. Talk to her with E.
2. Go on to the Corridor. **Mei** stands at the window. Her talk has wrong answers, so try one.

| Key | Action |
|---|---|
| E | Talk to somebody |
| Space, E or a click | Continue |
| 1 to 4, or mouse | Choose an answer |
| T | Show or hide the English text |
| Esc | Pause |

Both talks are the approved texts of the [Day 1 script](../days/day-01.md): the arrival at the gate, and the free talk with Mei. The day itself does not lead from one to the next yet. That comes in batch 3.

## What is new

- Speech bubble beside the speaker, with a tail. Learning lines show large Japanese, and explanations show large English
- Answer bar. A wrong answer is crossed out, a hint appears, and the player tries again
- People breathe, blink, look at the player, change their expression and turn around when somebody talks to them from behind
- The camera turns gently to the speaker, and the player steps back if the face is too close
- All texts are in language files. A new base language is a new folder, and a text can have versions for girl, boy and neutral
- Smooth edges. In batch 1 this was switched off, and outlines looked jagged

## Questions for the review

1. Is it always clear what to do and where to go?
2. Do the bubble and the answer bar look like the sketch you approved?
3. Does Haruka feel alive? Is anything about her movement strange?
4. Is the text large enough, and do the bubbles stay long enough under your control?
5. Is the hint after a wrong answer clear and friendly?

## Changes after the first try

| Owner said | Now |
|---|---|
| A sign for people with something new to say | A red "!" floats above them until the player has heard the whole talk once |
| A highlight for doors that can be used | A soft golden frame of light. Doors that are always closed have none |
| Haruka walked on the spot | She used walking steps to turn, and turned again and again to follow the player. Now she already faces the gate, only her head follows, and nobody steps on the spot |
| A window with the goal | It stands at the top left and is hidden during a talk. A star marks the door to the goal, and the right place in the list |

The goals of this batch are: go to school, talk to Haruka, meet Mei, go into the classroom. Batch 3 replaces them with the goals of the Day 1 script.

## Checks

| Check | Result |
|---|---|
| Robot player talks to Haruka until the end, in English and in the longer test language | Works |
| Bubble and answers at all six positions where somebody talks in Day 1, from three angles, with long texts and four answers | They never cover the face or each other, and never leave the screen |
| Simulated keys in the Windows build | Talking, answering, T and pause work |
| Speed at 1920 × 1080 with seven people in every place | At most 3.4 ms of graphics time, and the limit is 6 ms. It was 1.8 ms before the smooth edges |
| Content check without Unity, `tools/validate/content.py` | Every line has Japanese and English, and every question has one right answer |
| Tests | 503 tests in the editor and 43 tests in the running game pass |

## Known limits

- The mouth does not move with the words. Lip movement comes with the audio
- There is no sound button yet, because there is no audio. Each line already has the ID that its audio will use
- The Japanese has not been checked by someone fluent
- When somebody must turn far during a talk, the feet slide for a moment. Real turning steps need one more Mixamo animation
- A talk can be repeated as often as you like. Batch 3 makes it part of the day
