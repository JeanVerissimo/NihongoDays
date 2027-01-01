# Review: Library, layout and new assets

- **Item ID:** `nd.env.school.library`
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `renders/school-library/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolLibrary/Generated/SchoolLibrary.unity` (local only) | Unity |
| `art/environments/school_library/school_library.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the room from the door | A quiet, sunny library that belongs to the same school as the Classroom | |
| Look along the shelves | The shelves look full, and the books do not look like a repeated pattern | |
| Compare the characters with the room | The counter, tables and low shelves have believable heights | |
| Read the signs | 文学, 歴史, 自然科学 and 言語 are correct | |
| Read the notices | The lending rules (three books, two weeks), the recommended books and 静かに are correct | |

## Measurements

| Item | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `shelf_wall` | 1.80 x 0.30 x 2.10 | 2,160 of 8,000 | 1 |
| `shelf_low` | 1.82 x 0.58 x 1.20 | 2,592 of 8,000 | 1 |
| `counter_library` | 1.84 x 0.67 x 0.92 | 2,672 of 8,000 | 2 |
| `books_literature_a` | 1.73 x 0.15 x 1.91 | 2,952 of 8,000 | 1 |
| `books_literature_b` | 1.75 x 0.15 x 1.91 | 3,176 of 8,000 | 1 |
| `books_language` | 1.74 x 0.15 x 1.91 | 3,024 of 8,000 | 1 |
| `books_history` | 1.75 x 0.50 x 1.02 | 3,408 of 8,000 | 1 |
| `books_science` | 1.75 x 0.50 x 1.02 | 3,448 of 8,000 | 1 |
| `table_reading` | 1.80 x 0.90 x 0.70 | 896 of 2,500 | 3 |
| `cart_books` | 0.76 x 0.42 x 0.96 | 1,600 of 2,500 | 3 |
| `display_books` | 0.84 x 0.36 x 1.18 | 1,164 of 2,500 | 2 |
| `bench_reading` | 1.40 x 0.48 x 0.42 | 620 of 2,500 | 2 |
| `stool_step` | 0.42 x 0.40 x 0.44 | 352 of 2,500 | 1 |
| `plant_pot` | 0.83 x 0.90 x 1.07 | 2,312 of 2,500 | 3 |
| `laptop` | 0.31 x 0.27 x 0.21 | 828 of 2,500 | 4 |
| `book_open` | 0.30 x 0.19 x 0.01 | 68 of 500 | 1 |
| `notices_library` | 1.43 x 0.00 x 0.43 | 36 of 500 | 1 |
| `sign_literature` | 0.41 x 0.09 x 0.17 | 200 of 500 | 2 |
| `sign_history` | 0.41 x 0.09 x 0.17 | 200 of 500 | 2 |
| `sign_science` | 0.41 x 0.09 x 0.17 | 200 of 500 | 2 |
| `sign_language` | 0.41 x 0.09 x 0.17 | 200 of 500 | 2 |

| Room | Result | Budget |
|---|---|---|
| Triangles | 138,679 | 300,000 |
| Draw calls in the environment report | 223 | 300 |
| Texture memory | 60.5 MB | 512 MB |

All 196 meshes match between Blender and Unity within 0.2 mm, and all anchors can be reached through a walkway of 0.8 m. 245 Unity, 70 Blender and 22 Python tests pass.

## Known problems

- The same titles appear several times, because each subject has about 30 different books.
- Books on a shelf are one piece. A single book cannot be taken out, except the open book on the table.
- The chairs are the student chair of the Classroom.
- The measurements in a Windows build follow in the final review.

## Decision

Approval freezes the list of props for this room.

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
