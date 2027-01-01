# Review: New Hairstyles and Class Speed

**Status: approved by the project owner on 2027-01-01,** with the list of classmates. Built on the same day.

- **Pictures:** `renders/kit-parts/` (local only)

**Questions:** are the new hairstyles good enough for the classmates, and is a full class fast enough?

## New parts

| Part | Added | Choices now |
|---|---|---|
| Hairstyles | Long straight, low ponytail, two braids | 4, plus Haruka's twin tails |
| Hair colors | Black, dark brown, ash blonde | 5, plus Haruka's coral red |
| Extras | Hair ties for the ponytail and the braids | Glasses and hair ties |

Each hairstyle is shown on a test girl. These girls are not final classmates.

| Test girl | Triangles | Limit |
|---|---|---|
| Long straight | 16,958 | 18,000 |
| Low ponytail | 16,832 | 18,000 |
| Braids | 17,948 | 18,000 |

All three use 4 materials and 1024 px textures, and keep all 14 expressions.

## Movement

The hairstyles were checked in the idle, walk, sit and talk animations, and during a fast half turn. All return to their resting place within 3 seconds. In the class scene, the long hair hangs between her back and the chair.

| Problem found | Fix |
|---|---|
| A braid swung behind the shoulder and got stuck there | The arms no longer block braids, and braids are stiffer. They now stay in front in all four animations |
| A dark gap above the ear with the ponytail | The color layer under the hair now covers it |

## Class speed

| Classroom, entrance view | GPU frame | CPU frame |
|---|---|---|
| Empty | 1.06 ms | 1.08 ms |
| 1 main character and 6 students | 1.52 ms | 1.66 ms |
| 3 main characters and 10 students | 1.94 ms | 2.06 ms |

**A full class is fast enough on this computer.** The provisional limit is 6 ms. All numbers are in the [performance baseline](../performance-baseline.md#classroom-with-students).

## Known flaws

- The braids have only 52 triangles left, so a classmate with braids cannot wear glasses unless something else gets simpler
- From behind and close up, a small dark spot is visible where a braid starts
- Braids are stiffer than the other hairstyles and do not rest on the arms, so they can pass through a raised arm

## Not tested

- Speed on a GTX 1660, the planned minimum graphics card
- The wave animation with the new hairstyles

## Proposed classmates

| Classmate | Hair | Color | Extra |
|---|---|---|---|
| 1, approved | Bob | Chestnut | - |
| 2 | Long straight | Black | - |
| 3 | Low ponytail | Ash blonde | Hair tie |
| 4 | Braids | Dark brown | Hair ties |
| 5 | Bob | Ink blue | Glasses |
| 6 | Low ponytail | Black | Glasses and hair tie |

Heights, eye colors, fringes and face variations also differ. You approve the group from one line-up picture.

## Your decisions

1. Are the three hairstyles and three colors approved?
2. Is the list of classmates right?
