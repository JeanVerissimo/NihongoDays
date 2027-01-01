# Review: Library, final

- **Item ID:** `nd.env.school.library`
- **Date:** 2027-01-01

One thing changed since the approved layout. Dark spots were visible on the shelves behind some books, mostly in the lowest row. The shelves are now evenly lit. New are also the measurements in a Windows build and the rebuild from a fresh clone.

## What to open

| File | Program |
|---|---|
| `renders/school-library-final/` (local only) | Image viewer |
| `Assets/Art/Environments/SchoolLibrary/Generated/SchoolLibrary.unity` (local only) | Unity |
| `art/environments/school_library/school_library.blend` (local only) | Blender |

## What to check

| Step | Expected result | OK? |
|---|---|---|
| Look at the room from the door | A quiet, sunny afternoon that matches the Classroom | |
| Look at the shelves behind the books | Evenly lit wood without dark spots | |
| Look at the light | Soft sunlight on the tables and the floor. No area is too dark or burnt out | |
| Look at the shelves, tables and counter | Nothing floats, flickers or cuts into something else | |
| Look at the test characters | The colors of skin and clothes look natural | |

## Measurements

| Measure | Result | Budget |
|---|---|---|
| Triangles in the whole room | 138,679 | 300,000 |
| Draw calls in the environment report | 223 | 300 |
| Texture memory | 60.5 MB | 512 MB |
| GPU frame in a Windows build, median from the entrance | 1.33 ms | 6 ms, provisional |
| Draw calls in a Windows build, highest | 341 | none, builds are judged by frame time |

| Check | Result |
|---|---|
| Validator | 0 errors |
| Blender and Unity positions | All 196 meshes match within 0.2 mm |
| Automated tests | 246 Unity, 71 Blender and 22 Python tests pass |
| Anchors | All can be reached through a walkway of 0.8 m |
| Windows build | 8 measuring runs without a crash |
| Rebuild from a fresh clone plus the local asset library | Same layout and measurements. Compared in 8 pictures, fewer than 300 of 1.4 million pixels per picture differ visibly, all from small differences in the baked light |

The Home Bedroom was rebuilt too, because the script that builds all rooms changed. Its layout is the same.

The full numbers are in the [performance baseline](../performance-baseline.md).

## Known problems

- The speed on a GTX 1660 is unknown. All measurements come from an RTX 5060.
- The rare crash from the Corridor measurements did not appear here, but its cause is still not proven. See the [performance baseline](../performance-baseline.md#crash-while-measuring).
- The books cast no baked shadow on the shelves.
- The same titles appear several times, because each subject has about 30 different books.
- Books on a shelf are one piece. Only the open book on the table is separate.
- The test characters are only stand-ins with a simple pose.

## Decision

Approval finishes the Library and locks the room.

**Approved**

- **Changes requested:** none
- **Decided by, and date:** project owner, 2027-01-01
