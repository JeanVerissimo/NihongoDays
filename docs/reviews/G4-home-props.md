# Review: home small props, batch 3 (G4)

- **Items:** lamp, clock, curtains and rug (`nd.prop.home.*`), school bag, books and stationery (`nd.prop.shared.*`)
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `renders/home-props/` (local only) | Image viewer |
| `Assets/_Samples/Kit_HomeProps.unity` (local only) | Unity |
| `art/library/home/clock_wall.blend` and `art/library/shared/book_japanese.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look around the room in the Unity scene | The props match the furniture in color and softness | |
| Read the textbook, notebook, clock and book spines | The Japanese text is correct and easy to read | |
| Compare the prop sizes with the furniture | The lamp, books and bag look like real-life sizes | |
| In Blender, rotate a clock `Hand` object around Y | It turns around the center of the clock | |
| In Blender, rotate the textbook `Cover` object around Y | It opens on the spine side | |

## Measurements

| Item | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `clock_wall` | 0.300 x 0.036 x 0.300 | 860 of 2,500 | 4 |
| `curtain_window` | 1.664 x 0.138 x 1.385 | 2,140 of 2,500 | 2 |
| `lamp_desk` | 0.291 x 0.220 x 0.446 | 920 of 2,500 | 3 |
| `rug_bedroom` | 1.800 x 1.200 x 0.015 | 852 of 2,500 | 2 |
| `bag_school` | 0.380 x 0.159 x 0.411 | 1,364 of 2,500 | 4 |
| `book_japanese` | 0.184 x 0.258 x 0.016 | 144 of 500 | 1 |
| `books_row_a` | 0.274 x 0.178 x 0.245 | 928 of 2,500 | 1 |
| `books_row_b` | 0.225 x 0.172 x 0.250 | 696 of 2,500 | 1 |
| `books_stack` | 0.254 x 0.182 x 0.082 | 348 of 2,500 | 1 |
| `eraser` | 0.044 x 0.018 x 0.011 | 152 of 500 | 2 |
| `notebook` | 0.180 x 0.252 x 0.006 | 80 of 500 | 1 |
| `pencil` | 0.174 x 0.007 x 0.006 | 80 of 500 | 3 |
| `pencil_cup` | 0.075 x 0.075 x 0.180 | 572 of 2,500 | 4 |

## Known problems

- The layout and light are for review only. Phase 6 sets both.
- The lamp does not light up yet, and the clock hands do not move by themselves.
- The curtains do not open or close.
- The textbook cover opens, but the book has no separate pages.

## Decision

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
