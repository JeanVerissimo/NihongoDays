# Review: Club Room, layout and new assets

- **Item ID:** `nd.env.school.club`
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `renders/school-club/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolClub/Generated/SchoolClub.unity` (local only) | Unity |
| `art/environments/school_club/school_club.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the room from the door | A calm calligraphy club that belongs to the same school as the Classroom | |
| Look at the writing | It looks written with a brush, and every letter is correct | |
| Look at one desk | Paper, paperweight, inkstone, ink stick, water jar and brush can be recognized | |
| Read the notices | The eight strokes of 永, the writing advice and the club days are correct and natural | |
| Compare the characters with the room | The table, sink, shelf and scrolls have believable heights | |
| Read the new font in the [third-party register](../../licenses/third-party-register.md) | You agree to use Yuji Boku, an open font | |

## Measurements

| Item | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `tatami_mat` | 1.80 x 1.80 x 0.03 | 264 of 2,500 | 2 |
| `desk_low` | 0.90 x 0.40 x 0.33 | 648 of 2,500 | 1 |
| `cushion_floor` | 0.55 x 0.55 x 0.06 | 318 of 2,500 | 1 |
| `shelf_calligraphy` | 1.52 x 0.37 x 1.05 | 4,428 of 8,000 | 3 |
| `rack_drying` | 0.62 x 0.42 x 1.30 | 1,360 of 2,500 | 2 |
| `rack_brushes` | 0.40 x 0.13 x 0.34 | 1,728 of 2,500 | 2 |
| `brush_calligraphy` | 0.06 x 0.23 x 0.02 | 324 of 500 | 1 |
| `brush_large` | 0.34 x 0.17 x 0.09 | 464 of 500 | 1 |
| `inkstone` | 0.12 x 0.13 x 0.03 | 328 of 500 | 1 |
| `ink_bottle` | 0.06 x 0.04 x 0.15 | 144 of 500 | 1 |
| `paper_ei` | 0.29 x 0.37 x 0.01 | 100 of 500 | 2 |
| `paper_hana` | 0.29 x 0.37 x 0.01 | 100 of 500 | 2 |
| `paper_blank` | 0.29 x 0.37 x 0.01 | 100 of 500 | 2 |
| `paper_large` | 1.34 x 0.41 x 0.02 | 144 of 500 | 3 |
| `scroll_once` | 0.48 x 0.03 x 1.50 | 156 of 500 | 3 |
| `scroll_progress` | 0.48 x 0.03 x 1.50 | 156 of 500 | 3 |
| `banner_club` | 1.95 x 0.02 x 0.97 | 228 of 500 | 2 |
| `works_nature` | 1.56 x 0.01 x 0.43 | 288 of 500 | 3 |
| `works_dreams` | 1.56 x 0.01 x 0.43 | 288 of 500 | 3 |
| `sign_club` | 0.20 x 0.03 x 0.70 | 12 of 500 | 1 |
| `notices_club` | 1.53 x 0.00 x 0.63 | 36 of 500 | 1 |

| Room | Result | Budget |
|---|---|---|
| Triangles | 49,071 | 300,000 |
| Draw calls in the environment report | 172 | 300 |
| Texture memory | 55.6 MB | 512 MB |

All 121 meshes match between Blender and Unity within 0.2 mm, and all anchors can be reached through a walkway of 0.8 m. 334 Unity, 87 Blender and 22 Python tests pass.

## Known problems

- Some letters appear several times, because the drying rack uses the same ten works as the walls.
- The writing is a font, so the same letter always looks the same.
- The test characters cannot sit on the cushions yet.
- The measurements in a Windows build follow in the final review.

## Decision

Approval freezes the list of props for this room.

**Approved**, including the font Yuji Boku

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
