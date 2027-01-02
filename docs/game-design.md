# Game Design

**Status: approved by the project owner on 2027-01-01.** Keys marked *proposed* can still change after the first test.

This document says what the player does. The [teaching method](teaching-method.md) says how the player learns, and the [curriculum](curriculum/japanese-n5-curriculum.md) says what.

## The goal

Nihongo Days is a portfolio project. The first version is **one complete school day** that lasts 20 to 30 minutes, works without mistakes and teaches something the player remembers. Later days reuse the same features.

## Choices of the owner

| Subject | Choice |
|---|---|
| Conversations | A speech bubble beside the character, and answers in a bar at the bottom |
| Shape of a day | Guided, with free moments |
| Moving between places | The player walks inside a place and uses its door to choose the next one |
| Role of the player | A new exchange student who knows no Japanese |
| Motivation | Friendship, and a notebook that fills up |
| Look | Cream panels with rounded corners and rounded letters |
| Voices | Characters always speak Japanese, whatever language the text has. Audio is planned after Day 1 |
| Dialogue | Written by hand. AI may come later |
| Base language | English first. Others, such as Brazilian Portuguese, can be added later |

## The story

The player has just arrived in Japan as an exchange student. Haruka is the first friend, Fujimura-sensei is the teacher, and the six classmates are met little by little.

The player lives with a host family that leaves for work early. They are never seen, but they leave short notes on the kitchen table. This explains the empty home, and the notes become easy reading practice later.

## One day

| Part | Place | What happens | Minutes |
|---|---|---|---|
| Morning | Bedroom, Kitchen | See the goals of the day, look around, read a note | 2 |
| Arrival | Courtyard, Corridor | Meet Haruka and hear the new expressions in a real situation | 3 |
| Lesson | Classroom | Fujimura-sensei explains, then short exercises | 9 |
| Free moment | Any open school place | Talk to classmates, look at objects, explore. Optional | 4 |
| Use it | Changes each day | A conversation that needs the new expressions | 4 |
| Evening | Bedroom | Review at the desk, see what was learned, sleep | 4 |

- This is about 26 minutes. The free moment can be shorter or longer.
- The current goal is always visible in one short line.
- The day moves on when the player finishes a part. There is no clock that runs out.
- Going to bed ends the day and shows a summary.

## What the player can do

| Action | Keys (*proposed*) |
|---|---|
| Walk and look around | W A S D and mouse |
| Talk, open, use | E |
| Choose an answer | 1 to 4, or mouse |
| Continue | Space, or mouse |
| Show or hide the base language | T |
| Open the notebook | Tab |
| Pause and settings | Esc |

- The player has no visible body and no voice.
- A small label appears when something can be used, for example "Talk to Haruka".
- During a conversation the player stands still and the camera turns gently to the character.

### Name and gender of the player

The player types a name at the start. It appears in the notebook and in the player's own answers. Characters never say it, because recorded audio cannot contain every name.

The player also chooses a gender. It is used where the language really differs:

- **Japanese:** words such as the two ways to say "I", 私 and 僕, or the titles さん and くん. They come from Unit 03 on
- **Base language:** in some languages the player's own words change. In Portuguese, "thank you" is *obrigado* or *obrigada*

The choice never changes the lessons, the friendships or what the player can do, and it can be changed in the settings. Each text can have one version per gender, but most texts need only one.

## Screens

| Screen | What it shows |
|---|---|
| **Speech bubble** | Name, text and sound button. The tail points at the speaker. If the speaker is out of view, the bubble moves to the edge of the screen |
| **Answer bar** | Two to four answers at the bottom |
| **Goal window** | The current goal, at the top left. Hidden during a talk |
| **Signs** | "!" above a person with something new to say, a golden frame around doors that can be used, and a star on the way to the goal |
| **Word card** | One new expression with reading, meaning and sound button |
| **Exercise panel** | One exercise at a time, with progress dots |
| **Place list** | Opens at a door. Shows the places that can be visited now and where the goal is |
| **Notebook** | Words learned, goals of the day, and friends |
| **Day summary** | New words, strongest and weakest words, friendship |
| **Title, pause and settings** | Continue, new game, language, text size, sound, mouse speed |

Every screen must stay readable at 1280 × 720 and at 1920 × 1080. Color is never the only sign that an answer is right or wrong.

## Friendship

- Each character has a friendship level from 0 to 5.
- It grows by talking, by using new expressions and by helping. It never goes down.
- New levels open new conversations, for example about hobbies. They never lock a lesson.
- The notebook has a page for each friend, with facts learned in conversations.

## Reusable features

Each feature is built once. A new day adds only content: texts, words, exercises and a list of steps.

| Feature | Used for |
|---|---|
| Interaction | Talking, doors, desk, bed, notes, objects |
| Conversation | Bubbles, answers, expressions and gestures of the characters |
| Day steps | The order of the parts and the goals |
| Place change | Doors, loading, where characters stand |
| Word card and exercises | Lesson, practice and review |
| Notebook and word memory | Words, strength, next review |
| Friendship | Levels and what they open |
| Languages | All texts outside the program code |
| Saving | Automatic, after each part of the day, on this computer only |

**Test for reuse:** a second day can be added without new program code.

## Changing the base language

The base language is the one the game uses for menus, translations and explanations. Japanese is the language being learned and does not change.

1. **No base-language text inside program code, pictures or 3D models.** Every text has an ID, and each language has its own list of texts.
2. **Japanese is stored once** and shared by all base languages, together with its reading and audio. A new base language needs no new audio.
3. **Explanations are written for each language, not only translated.** For example, a comparison with English sounds does not help a Brazilian player.
4. **Panels have space for texts 40% longer** than the English ones.
5. **The language can be changed in the settings at any time.** Progress belongs to the Japanese words, so nothing is lost.
6. **A check lists missing texts** for each language. A missing text appears in English and is reported.
7. **Dates, numbers and plurals** follow the rules of each language.

To test this from the start, the first version includes an artificial test language with long, accented texts. The game font already contains the Portuguese letters.

## Not in the first version

Audio, AI conversations, a second base language, more than one day, Ren, a visible player body, a clock, money, online saving, controllers, phones and VR.

## How we know it is good

- A person who knows no Japanese finishes the day without help in 20 to 30 minutes.
- On the next day that person still remembers at least half of the new expressions.
- Nobody gets stuck without knowing what to do next.
- It runs at 60 frames per second on the minimum PC, and changing places takes less than 3 seconds.

## Later decisions of the owner

- The host family is never seen and leaves notes on the kitchen table
- The player types a name and chooses a gender
