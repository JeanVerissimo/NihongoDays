# Day 1: First Greetings

**Status: approved by the project owner on 2027-01-01,** with the names, the older student and the three gender choices.

**Japanese texts: not yet checked by someone fluent.** This must happen before a public release.

This is the complete script of the first playable day. It follows the [game design](../game-design.md), the [teaching method](../teaching-method.md) and [Unit 01](../curriculum/japanese-n5-curriculum.md#unit-01-introduction-to-japanese) of the curriculum.

## New expressions

| # | Japanese | Romaji | English | When it is used |
|---|---|---|---|---|
| 1 | おはよう | ohayou | Good morning | To friends and family |
| 2 | おはようございます | ohayou gozaimasu | Good morning (polite) | To teachers, older students and people you do not know well |
| 3 | はじめまして | hajimemashite | Nice to meet you | Only the first time you meet someone |
| 4 | よろしくおねがいします | yoroshiku onegaishimasu | I look forward to getting to know you | At the end of an introduction |
| 5 | はい | hai | Yes | To agree, and when someone calls your name |
| 6 | ありがとうございます | arigatou gozaimasu | Thank you (polite) | To anyone |
| 7 | じゃあ、また | jaa, mata | See you later | When leaving friends |

**Heard, but not taught or tested:** names with です, such as はるかです, and the title さん.

## People

The owner approved all names on 2027-01-01.

| Name shown | Full name | Model | Who she is | In Day 1 |
|---|---|---|---|---|
| Haruka | Hanamori Haruka, 花森 はるか | `haruka` | First friend, member of the calligraphy club | Main character |
| Fujimura-sensei | Fujimura Sayuri, 藤村 小百合 | `teacher_01` | Japanese teacher | Lesson |
| Mei | Kobayashi Mei, 小林 芽衣 | `classmate_01`, chestnut bob | Likes drawing | Free moment |
| Chizuru | Shiraishi Chizuru, 白石 千鶴 | `classmate_02`, long black hair | Leader of the calligraphy club, **one or two years older** | Club Room |
| Sara | Amano Sara, 天野 紗良 | `classmate_03`, ash blonde ponytail | Calm, but always late | Club Room |
| Hina | Morita Hina, 森田 陽菜 | `classmate_04`, braids | Looks after the flowers | Free moment |
| Shiori | Aoki Shiori, 青木 栞 | `classmate_05`, blue bob and glasses | Loves books and quiet | Free moment |
| Yui | Okada Yui, 岡田 結衣 | `classmate_06`, black ponytail and glasses | Introduced on a later day | Sits in the lesson |

An older student is useful for teaching: the player must choose between おはよう and おはようございます.

## How to read the script

- **L** is a learning line: Japanese large. **E** is an explanation line: the base language large, Japanese small.
- Answers: ✔ fits, ✘ does not fit. They are shown in random order.
- Japanese is written in kana with spaces, as the player sees it. Romaji stays visible all day.

## 0. Start of a new game

1. Choose the language. Only English is available in the first version.
2. Type a name.
3. Choose a gender: **Girl**, **Boy** or **Prefer not to say**. The last one uses neutral words, such as わたし and さん.

Day 1 has no Japanese line that changes with the gender. The choice is saved for Unit 03 and for base languages such as Portuguese (*obrigado*, *obrigada*).

## 1. Morning at home (about 2 minutes)

**Bedroom.** Goal: *Go to the kitchen.* The desk can be used and says: "You will review your new words here in the evening."

**Kitchen.** Goal: *Read the note on the table.* Breakfast is ready.

| ID | Who | Kind | Japanese | Romaji | English |
|---|---|---|---|---|---|
| M1 | Note | L | おはよう！ | ohayou! | Good morning! |
| M2 | Note | E | わたしたちは しごとに いきました。 あさごはんは テーブルに あります。 | - | We have left for work. Your breakfast is on the table. |
| M3 | Note | E | がっこう、がんばってね！ | - | Good luck at school! |

Goal: *Go to school.* The kitchen door opens the place list, with only the Courtyard.

## 2. Arrival (about 3 minutes)

**Courtyard, at the gate.** Haruka waves. The player repeats each expression by choosing it. There is only one answer, so nothing can go wrong.

| ID | Who | Kind | Japanese | Romaji | English |
|---|---|---|---|---|---|
| A1 | Haruka | L | おはよう！ | ohayou! | Good morning! |
| | Player | | おはよう！ | ohayou! | |
| A2 | Haruka | E | あたらしい りゅうがくせいだよね？ | - | You are the new exchange student, right? |
| A3 | Haruka | L | はじめまして！ はるかです！ | hajimemashite! haruka desu! | Nice to meet you! I'm Haruka! |
| | Player | | はじめまして。 | hajimemashite. | |
| A4 | Haruka | L | よろしくおねがいします！ | yoroshiku onegaishimasu! | I look forward to getting to know you! |
| | Player | | よろしくおねがいします。 | yoroshiku onegaishimasu. | |
| A5 | Haruka | E | おなじ クラスだよ。 きょうしつに いこう！ | - | We are in the same class. Let's go to the classroom! |

**Corridor.** Fujimura-sensei stands near the classroom with a notebook. The player only watches.

| ID | Who | Kind | Japanese | Romaji | English |
|---|---|---|---|---|---|
| A6 | Haruka | L | おはようございます！ | ohayou gozaimasu! | Good morning! |
| A7 | Fujimura-sensei | L | おはようございます。 はなもりさん。 | ohayou gozaimasu. hanamori-san. | Good morning. Hanamori-san? |
| A8 | Haruka | L | はい！ | hai! | Yes! |
| A9 | Fujimura-sensei | E | この ノート、はなもりさんのですか。 なかにわに ありましたよ。 | - | Is this notebook yours? It was in the courtyard. |
| A10 | Haruka | L | あっ！ ありがとうございます！ | a! arigatou gozaimasu! | Oh! Thank you very much! |
| A11 | Fujimura-sensei | E | りゅうがくせいの かたですね。 ようこそ。 もうすぐ じゅぎょうが はじまります。 | - | And you are our exchange student. Welcome! The lesson starts soon. |
| A12 | Haruka | E | あっ、せんぱいに わたす ものが あるんだった！ | - | Oh, I have to give something to an older student! |
| A13 | Haruka | L | じゃあ、また！ | jaa, mata! | See you later! |

Goal: *Go into the classroom.*

## 3. Lesson (about 9 minutes)

**Classroom.** The player sits at a desk. Haruka, Mei, Hina, Shiori and Yui are there. Sara's chair is empty.

| ID | Who | Kind | Japanese | Romaji | English |
|---|---|---|---|---|---|
| L1 | Fujimura-sensei | L | おはようございます。 | ohayou gozaimasu. | Good morning. |
| | Player | | おはようございます。 | ohayou gozaimasu. | |
| L2 | Fujimura-sensei | E | にほんごを たんとうする ふじむらです。 きょうは あいさつを べんきょうしましょう。 | - | I am Fujimura, your Japanese teacher. Today we will learn greetings. |

### Part 1: two ways to say good morning

Word cards: おはよう, おはようございます

| ID | Kind | Japanese | English |
|---|---|---|---|
| L3 | E | どちらも あさの あいさつです。 | Both mean "good morning". |
| L4 | E | ともだちや かぞくには「おはよう」と いいます。 | Use おはよう with friends and family. |
| L5 | E | せんせいや、よく しらない ひとには「おはようございます」と いいます。 | Use おはようございます with teachers and people you do not know well. It is more polite. |

- **Exercise 1, choose.** You meet your friend Haruka in the morning. ✔ おはよう ✘ はじめまして ✘ じゃあ、また
- **Exercise 2, choose.** You meet Fujimura-sensei in the morning. Which one is polite? ✔ おはようございます ✘ おはよう

### Part 2: meeting someone new

Word cards: はじめまして, よろしくおねがいします

| ID | Kind | Japanese | English |
|---|---|---|---|
| L6 | E | 「はじめまして」は、はじめて あう ひとに いいます。 | Say はじめまして only when you meet someone for the first time. |
| L7 | E | 「よろしくおねがいします」は、じこしょうかいの さいごに いいます。 | Say よろしくおねがいします at the end of an introduction. English has no exact match. It asks the other person to be kind to you from now on. |

- **Exercise 3, match.** はじめまして, よろしくおねがいします and おはようございます with their meanings.
- **Exercise 4, put in order.** Haruka introduces herself: はじめまして。 / はるかです。 / よろしくおねがいします。

### Part 3: yes and thank you

Word cards: はい, ありがとうございます

| ID | Kind | Japanese | English |
|---|---|---|---|
| L8 | E | 「はい」は へんじです。 なまえを よばれた ときも「はい」と いいます。 | はい means "yes". You also say it when someone calls your name. |
| L9 | E | 「ありがとうございます」は ていねいな おれいの ことばです。 | ありがとうございます is a polite "thank you". |

- **Exercise 5, choose.** Fujimura-sensei gives you a book. What do you say to her? ✔ ありがとうございます ✘ はじめまして ✘ おはよう
- **Exercise 6, choose.** Fujimura-sensei calls your name. ✔ はい ✘ ありがとうございます ✘ じゃあ、また

### Part 4: see you later

Word card: じゃあ、また

| ID | Kind | Japanese | English |
|---|---|---|---|
| L10 | E | 「じゃあ、また」は、ともだちと わかれる ときに いいます。 | Say じゃあ、また to friends when you leave and will meet again. |

- **Exercise 7, choose.** You and Haruka go home after school. ✔ じゃあ、また ✘ はじめまして ✘ よろしくおねがいします
- **Exercise 8, match.** じゃあ、また, はい, ありがとうございます and おはよう with their meanings.

Items with a mistake return here once.

| ID | Who | Kind | Japanese | English |
|---|---|---|---|---|
| L11 | Fujimura-sensei | E | よく できました。 やすみじかんです。 | Well done! It is break time. |
| L12 | Haruka | E | しょどうぶに きてね！ まってるよ！ | Come to the calligraphy club! I'll wait for you there! |

## 4. Free moment (about 4 minutes, optional)

Goal: *Visit Haruka in the Club Room, or look around first.* Open places: Classroom, Corridor, Courtyard, Library and Club Room. The Cafeteria is still closed.

Each conversation has the same four steps, and the first lines are always:

| Who | Kind | Japanese | Romaji | English |
|---|---|---|---|---|
| Classmate | L | はじめまして。 *name* です。 | hajimemashite. *name* desu. | Nice to meet you. I'm *name*. |
| Player | | ✔ はじめまして ✘ じゃあ、また | | |
| Classmate | E | *her own line, see below* | - | |
| Player | | ✔ よろしくおねがいします ✘ おはようございます | | |

| ID | Who | Place | Japanese | English |
|---|---|---|---|---|
| F1 | Mei | Corridor, by the window | わたし、えを かくのが すきなの。 ここの ポスターも すき！ | I like drawing. I like the posters here too! |
| F2 | Hina | Courtyard, garden | この はなの せわを しているの。 きれいでしょう？ | I look after these flowers. Aren't they pretty? |
| F3 | Shiori | Library, reading table | ここは しずかでしょう？ だから すきなの。 | It's quiet here, isn't it? That's why I like it. |

## 5. Use it (about 4 minutes)

**Club Room.** Haruka stands beside Chizuru. From here on, answers are shown **without English**. The short situation text above the answers stays.

| ID | Who | Kind | Japanese | Romaji | English |
|---|---|---|---|---|---|
| U1 | Haruka | E | きてくれたんだ！ こちらは ぶちょうの しらいしせんぱい。 | - | You came! This is Shiraishi-senpai, the leader of our club. She is older than us. |
| U2 | Chizuru | L | おはようございます。 | ohayou gozaimasu. | Good morning. |
| | | | *An older student you have never met greets you.* ✔ おはようございます ✘ おはよう ✘ じゃあ、また | | |
| U3 | Chizuru | L | はじめまして。 しらいしです。 | hajimemashite. shiraishi desu. | Nice to meet you. I'm Shiraishi. |
| | | | *You meet her for the first time.* ✔ はじめまして ✘ ありがとうございます ✘ じゃあ、また | | |
| U4 | Chizuru | E | しょどうは おもしろいですよ。 みてみますか。 | - | Calligraphy is fun. Would you like to watch? |
| | | | *You would like to.* ✔ はい ✘ はじめまして ✘ じゃあ、また | | |
| U5 | Chizuru | E | これは「はな」と いう じです。 どうぞ。 | - | This character means "flower". It is for you. |
| | | | *She gives you her calligraphy.* ✔ ありがとうございます ✘ おはようございます ✘ はじめまして | | |
| U6 | Chizuru | L | これから よろしくおねがいします。 | korekara yoroshiku onegaishimasu. | I look forward to getting to know you. |
| | | | *Your introduction ends.* ✔ よろしくおねがいします ✘ おはようございます ✘ じゃあ、また | | |

Sara stands at the door.

| ID | Who | Kind | Japanese | Romaji | English |
|---|---|---|---|---|---|
| U7 | Haruka | E | あっ、さらちゃん！ おなじ クラスの ともだちだよ。 | - | Oh, Sara! She is a friend from our class. |
| U8 | Sara | L | おはよう！ | ohayou! | Good morning! |
| | | | *A classmate greets you like a friend.* ✔ おはよう ✘ じゃあ、また ✘ ありがとうございます | | |
| U9 | Sara | E | ねぼうしちゃった。 | - | I overslept. |
| U10 | Haruka | E | もう こんな じかん！ | - | Oh, look at the time! |
| U11 | Haruka | L | じゃあ、また！ | jaa, mata! | See you later! |
| | | | *You leave your friends.* ✔ じゃあ、また ✘ はじめまして ✘ おはよう | | |

The picture fades: "The rest of the school day goes by."

## 6. Evening (about 4 minutes)

**Bedroom.** Goal: *Review at your desk.*

1. All 7 expressions, one question each. Three ask for the meaning of a Japanese expression, and four ask for the right expression for a situation. The situations are new, not the ones from the lesson.
2. Expressions with a mistake return once at the end.
3. Goal: *Go to bed.* The summary shows the 7 expressions with their strength, the people met and the calligraphy from Chizuru.
4. The game saves and returns to the title. Without Day 2, it says: "More days are coming."

| Question | ✔ | ✘ |
|---|---|---|
| What does おはよう mean? | Good morning | Thank you / See you later |
| What does はじめまして mean? | Nice to meet you | Good morning / Yes |
| What does はい mean? | Yes | See you later / Nice to meet you |
| You meet the school director in the morning. | おはようございます | おはよう / じゃあ、また |
| Hina gives you a flower. | ありがとうございます | はじめまして / おはようございます |
| You told a new classmate your name. How do you finish? | よろしくおねがいします | おはよう / じゃあ、また |
| You leave the library, and Shiori stays. | じゃあ、また | はじめまして / おはよう |

## Hints after a mistake

| Right expression | Hint |
|---|---|
| おはよう | It is morning, and you are talking to a friend. |
| おはようございます | It is morning. Be polite to this person. |
| はじめまして | You have never met this person before. |
| よろしくおねがいします | This comes at the end of an introduction. |
| はい | Which one means "yes"? |
| ありがとうございます | This person did something kind for you. |
| じゃあ、また | You are leaving and will meet again. |

In a conversation, the character also smiles and waits. Haruka says ゆっくりで いいよ！ ("Take your time!") if she is there.

## Friendship at the end of the day

Haruka, Fujimura-sensei, Chizuru and Sara reach level 1. Mei, Hina and Shiori reach level 1 if the player talked to them.

## What already exists and what is missing

| Needed | State |
|---|---|
| Places, and positions for people and the camera | All exist |
| Models for the note, notebook, breakfast and calligraphy | All exist. The note can use `shopping_list` or `paper_blank`, and the calligraphy is `paper_hana` |
| Animations: idle, talk, sit, wave | All exist |
| Handing over an object | Not animated. The object appears as a picture beside the bubble |
| Walking characters | Not needed. People stand in their places when the player arrives |
| Lip movement | Not in Day 1. It comes with the audio |

## Checks before the day counts as done

- Each of the 7 expressions appears in the steps meet, understand, practice and use.
- No exercise has two answers that could be right.
- Every line has Japanese, English and an empty place for audio.
- A new player finishes in 20 to 30 minutes without help.
