# Review: home furniture, batch 2 (G4)

- **Items:** bed, desk, chair, bookshelf and wardrobe, `nd.prop.home.*`
- **Date:** 2027-01-01

## What to open

| File | Program |
|---|---|
| `Assets/_Samples/Kit_HomeFurniture.unity` (local only) | Unity |
| `art/library/home/desk_study.blend` and `wardrobe_double.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look around the furnished room in the Unity scene | All pieces belong to one family: light wood, soft edges, muted green cloth | |
| Compare the sizes with the test character | The bed, desk and wardrobe look usable for a 1.55 m person | |
| In Blender, move a `Drawer` object along -Y | It slides out and has a real inside | |
| In Blender, rotate a wardrobe `Door` object around Z | It turns on its outer edge | |

## Measurements

| Item | Size in m (width x depth x height) | Triangles | Materials |
|---|---|---|---|
| `bed_single` | 1.05 x 2.09 x 0.82 | 7,660 of 8,000 | 3 |
| `bookshelf_tall` | 0.80 x 0.29 x 1.76 | 1,080 of 2,500 | 1 |
| `chair_study` | 0.40 x 0.45 x 0.83 | 1,976 of 2,500 | 2 |
| `desk_study` | 1.20 x 0.61 x 0.72 | 1,620 of 2,500 | 2 |
| `wardrobe_double` | 1.02 x 0.61 x 1.90 | 2,744 of 8,000 | 2 |

## Known problems

- The layout and light are for review only. Phase 6 sets both.
- The drawers and doors do not move by themselves yet.
- The shelves and the desk are empty. Books, lamp and stationery come in batch 3.

## Decision

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
