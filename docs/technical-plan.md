# Technical Plan

**Status: approved by the project owner on 2027-01-01.**

This plan says how [Day 1](days/day-01.md) is built, so that later days, languages and audio need content and almost no new code. It follows the [game design](game-design.md) and the [teaching method](teaching-method.md).

## Main decisions

| Subject | Decision | Why | Not chosen |
|---|---|---|---|
| Unity project | Use the existing project `unity/AssetLab`. The game goes into `Assets/Game` | The art, light and import rules are already there and tested | A second project would need a copy of all art. Renaming the folder would touch many scripts for no gain |
| Interface | UI Toolkit, which is part of Unity | One style file controls the look of all panels, and panels grow with longer text | uGUI: each panel is adjusted by hand |
| Content | Text files in JSON | Readable changes in Git, can be checked without Unity, and the same system as the asset records | Unity assets: hard to read and compare |
| Languages | A small text loader of our own | The need is simple: find a text by its ID | Unity's Localization package: more features than needed, and it brings Addressables with it |
| Loading places | The scenes that the environment builder already makes, one at a time | No change to approved places | Addressables: useful for downloads and packages, which do not exist yet |
| Saving | One JSON file on this computer | Simple, and easy to test | A database or online saving |

No new package is needed.

## Structure

```text
unity/AssetLab/Assets/Game/
  Core/        Rules without Unity: days, conversations, exercises, word memory, friendship
  Runtime/     Unity side: player, places, people, interface, saving, settings
  Interface/   Panels and the style file
  Resources/Content/  All content, see below
  Scenes/      Game.unity, the only scene made by hand
  Tests/
```

- **Core does not know Unity.** Its rules can be tested in seconds.
- **Runtime shows what Core decides.** For example, Core says "this answer is right", and Runtime makes Haruka smile.
- `Game.unity` stays loaded all the time. It holds the player, the interface and the day. Places are loaded beside it and removed again.

```mermaid
flowchart LR
  Content[Content files] --> Core
  Core[Core: day, exercises, word memory] --> Runtime
  Runtime[Runtime: player, people, places] --> Interface[Panels and bubbles]
  Interface -- answers --> Core
  Core <--> Save[Save file]
```

## Content files

```text
Content/
  days/day_01.json              Steps, who stands where, answers, exercises. No texts
  japanese/expressions.json     Expressions to learn: Japanese, romaji, unit
  japanese/day_01.json          Japanese of every line
  languages/en/interface.json   Buttons and menus
  languages/en/expressions.json Meanings
  languages/en/day_01.json      English of every line, situations and hints
  people.json                   Name, model, animations
  places.json                   Scene, doors, and where they lead
```

An example with one line of Haruka. Names and details can still change while it is built.

```json
days/day_01.json          { "line": "d01.a01", "who": "haruka", "kind": "learning", "face": "happy", "move": "haruka_wave" }
japanese/day_01.json      "d01.a01": { "text": "おはよう！", "romaji": "ohayou!" }
languages/en/day_01.json  "d01.a01": "Good morning!"
```

- **A new language** is a new folder beside `en`. Nothing else changes.
- **Audio** is found by the same ID, for example `audio/ja/d01.a01`. Until the file exists, the sound button is hidden.
- **Gender:** a text can have versions, such as `{ "girl": "Obrigada!", "boy": "Obrigado!", "neutral": "..." }`. One plain text means the same for everyone.
- **IDs never change**, because saved games and audio depend on them.
- After a day is built, its content files are the source of truth. The script in `docs/days` stays as the design.

## A day is a list of steps

| Step | What it does |
|---|---|
| `goal` | Shows a goal and waits until the player reaches or uses something |
| `place` | Opens places and sets who stands where |
| `conversation` | Lines and answers |
| `cards` | Word cards |
| `exercise` | Choose, match or put in order |
| `free` | Optional conversations, until the player goes to the next goal |
| `review` | Questions at the desk |
| `fade` and `summary` | End of a part, end of the day |

Day 2 uses the same steps in another order. Only a new *kind* of step or exercise needs code.

AI conversations can come later as another source of lines for the same bubbles. Nothing is built for them now.

## Adding new features later

The owner will have new ideas for activities, quizzes and actions while the days are made, so that the game does not become repetitive. The structure expects this:

| New idea | What is added | What stays untouched |
|---|---|---|
| A new **exercise**, such as a memory game | One rule class in Core, one panel, one content check | Lesson, review, word memory and saving. They treat every exercise the same way |
| A new **step**, such as a small scene or a mini game | One step class, and its name in the day file | All other steps and all earlier days |
| A new **action** in a place, such as watering flowers or buying a drink | One interaction class, attached to a position by the day file | The place itself |
| A new **reaction** of a character | One animation or expression, and its name in the day file | Conversations |

- Each kind registers itself by name. There is no central list that grows with every idea.
- Every exercise reports the same result: which expressions were answered, and if each was right on the first try.
- A new kind also works in earlier days, and the robot player must be able to play it.
- A new day should bring at least one thing the day before did not have: an activity, a place, a person or an event.
- New ideas are collected in the plan of the day that uses them. They are not built before a day needs them.

## Parts that need care

| Part | Solution |
|---|---|
| **Player** | Unity's character controller with the colliders the places already have. Walking speed 1.6 m/s, running 4.5 m/s, eyes 1.45 m above the floor. The field of view can be set from 60 to 90 degrees |
| **Camera** | Each place has its own test camera. The game switches it off and uses the player's |
| **People** | The approved VRM files. The game blends their animations smoothly. They look at the player and blink. `people.json` says which model and animations a person has, and the menu "Nihongo Days/Prepare People" connects them with the local character files |
| **Bubbles** | The tail follows the head of the speaker. If the speaker is not in view, the bubble stays at the edge of the screen |
| **Japanese text** | Zen Maru Gothic, the font already registered for the project. Like all binary files it stays local, in `Resources/Fonts`. Without it, Unity's own font appears. Text is built from small pieces, so furigana can be added above a word in Unit 03 |
| **Sitting in class** | The camera goes to a desk. Chairs with a student are moved back a few centimeters, which solves a known flaw |
| **Doors** | The place list opens and the picture fades. Doors do not swing in Day 1 |
| **Saving** | After each part, at the start of the next step. The file is written completely before it replaces the old one, and one older copy is kept. It has a version number for later changes |
| **Review dates** | Calendar days on the player's computer. If the clock goes backward, nothing is lost and no review is counted twice |

Progress belongs to the Japanese expression, not to its translation. Changing the base language therefore keeps everything.

## Checks

| Check | How |
|---|---|
| **Content** | `tools/validate/content.py`, without Unity: every ID exists and is used once, every line has Japanese and English, one right answer per question, every new expression goes through meet, understand, practice and use |
| **Languages** | The same script lists missing texts for each language. The artificial test language has texts 40% longer, and a test finds texts that do not fit |
| **Rules** | Unit tests for word memory, dates, exercises, saving and old save files |
| **Whole day** | A robot player plays Day 1 from start to end, once with right answers and once with mistakes. It finds dead ends |
| **Places** | The robot goes through every door in both directions, and tries to walk out of every place |
| **Speed** | The existing speed test: 6 ms GPU time at most on this computer with 4x edge smoothing, and less than 3 seconds to change places |
| **By hand** | The owner plays each batch in a Windows build |

Development builds have small test tools: F9 changes the language, and later batches add a way to jump to a step and show the speed. It is not in the final build.

## Build order

Every batch ends with something to play and waits for the owner's approval.

| Batch | What is built | What the owner tries |
|---|---|---|
| **1. Walking** | Player, doors, place list, loading, all 8 places | Walk through home and school. Is the speed good? Can you get stuck or fall out? |
| **2. Talking** | Bubbles, answer bar, labels, languages, living characters | Talk to Haruka at the gate. Do the bubbles look like the sketches? Does she feel alive? |
| **3. The day begins** | Day steps, goals, name and gender, saving. Morning and arrival | Play from the bedroom to the classroom, close the game and continue |
| **4. The lesson** | Word cards, three exercises, word memory | Take the lesson. Is it clear, and is the length right? |
| **5. The day ends** | Free moment, Club Room, friendship, notebook, review and summary | Play the whole day |
| **6. Finish** | Title, pause, settings, robot player in both ways, speed, final build | Give it to a person who knows no Japanese |

Batch 2 includes the language system, so no text is ever written into the code.

After batch 6 come the plans for audio and then Day 2.

## Privacy and licenses

- The saved game holds the typed name, the chosen gender and the progress. It stays on the player's computer, and nothing is sent anywhere.
- The code and texts are public in the repository under its All Rights Reserved license. Art, character files and builds stay out of it.
- The gender choice changes only words. The game has no character creator, as the VRoid terms require.
- Before a build is given to other people, the licenses of the font, UniVRM and Mixamo are checked again, and credits are added.

## Risks

| Risk | What we do |
|---|---|
| Too much system for one day | Only what Day 1 needs is built. Each feature must appear in its script |
| Bubbles cover faces or each other | Checked in batch 2 in every place where somebody talks |
| The player gets stuck on furniture | The robot and the owner test it in batch 1 |
| The Japanese has mistakes | Texts are separate files, so a fluent person can correct them without touching the code |
| Writing each day takes long | Measured with Day 2, before more days are planned |
