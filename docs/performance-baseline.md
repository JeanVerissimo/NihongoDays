# Performance Baseline

Frame times of the nearly empty template scene, recorded 2027-01-01. Later environment reports compare against these numbers.

| Setting | Value |
|---|---|
| Build | Windows x64, Mono, release, `PC_RPAsset` |
| Hardware | NVIDIA GeForce RTX 5060 |
| Output | 1920 x 1080, windowed, Direct3D 11, VSync off |
| Samples | 3 runs, 2,000 frames each, after 300 warm-up frames |

| Measure | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| CPU frame, median | 0.61 ms | 0.64 ms | 0.59 ms |
| CPU frame, 95th percentile | 0.98 ms | 1.05 ms | 1.02 ms |
| GPU frame, median | 0.30 ms | 0.30 ms | 0.30 ms |
| GPU frame, 95th percentile | 0.72 ms | 0.63 ms | 0.84 ms |

The driver returned GPU timings for about 80% of the sampled frames.

These results come from an RTX 5060. They do not show how the project runs on the GTX 1660 target.

## How to repeat

1. In Unity, choose **Nihongo Days > Build Performance Player**.
2. Close the editor, then run from `unity/AssetLab`:

```sh
Builds/Probe/AssetLab.exe -screen-fullscreen 0 -screen-width 1920 -screen-height 1080 -ndProbe result.json
```

To measure one room, rebuild it first, then build the player for its scene with the project closed. Run from `unity/AssetLab`:

```sh
Unity.exe -batchmode -quit -projectPath . -executeMethod NihongoDays.Tooling.Editor.ProbeBuild.Build -ndScene Assets/Art/Environments/HomeBedroom/Generated/HomeBedroom.unity
```

Add `-ndProbeTurn` to the player command to turn the camera once around during the samples.

## Home Bedroom

Recorded 2027-01-01 with the same hardware and settings, an Intel Core i5-14400F, and no characters in the room. Each value is the middle one of 3 runs. The runs differed by 0.05 ms or less.

| Measure | Entrance view | Turning once around |
|---|---|---|
| CPU frame, median | 1.08 ms | 1.11 ms |
| CPU frame, 95th percentile | 1.45 ms | 1.46 ms |
| GPU frame, median | 1.04 ms | 1.09 ms |
| GPU frame, 95th percentile | 1.42 ms | 1.43 ms |
| Draw calls, highest | 216 | 308 |
| Triangles, highest | 88,933 | 142,805 |
| Memory used | 294 MB | 296 MB |
| Time from start to the loaded room | 2.1 s | 2.1 s |

The GPU time is well below the provisional limit of 6 ms. Draw calls and triangles are higher than in the environment report because the build also counts shadows, the depth pass and screen effects.

## Classroom

Recorded 2027-01-01 in the same way, with 30 desks and chairs and no characters. Each value is the middle one of 3 runs.

| Measure | Entrance view | Turning once around |
|---|---|---|
| CPU frame, median | 1.10 ms | 1.19 ms |
| CPU frame, 95th percentile | 1.37 ms | 1.49 ms |
| GPU frame, median | 1.07 ms | 1.16 ms |
| GPU frame, 95th percentile | 1.35 ms | 1.46 ms |
| Draw calls, highest | 337 | 350 |
| Triangles, highest | 306,091 | 306,831 |
| Memory used | 288 MB | 291 MB |
| Time from start to the loaded room | 2.1 s | 2.1 s |

The Classroom has more than three times as many triangles as the Home Bedroom, but takes almost the same time per frame.

## Corridor

Recorded 2027-01-01 in the same way, with no characters. Each value is the middle one of 17 runs for the view from the stairs and of 7 runs for turning. The medians differed by 0.06 ms or less between runs.

| Measure | View from the stairs | Turning once around |
|---|---|---|
| CPU frame, median | 1.00 ms | 1.13 ms |
| CPU frame, 95th percentile | 1.39 ms | 1.50 ms |
| GPU frame, median | 0.96 ms | 1.10 ms |
| GPU frame, 95th percentile | 1.36 ms | 1.47 ms |
| Draw calls, highest | 404 | 449 |
| Triangles, highest | 166,811 | 170,091 |
| Memory used | 286 MB | 289 MB |
| Time from start to the loaded room | 2.1 s | 2.1 s |

### Crash while measuring

The first 6 runs of this build crashed twice, about 4 seconds after the start. The next 32 runs of the same build did not crash, including 8 with half of the processor cores busy. The cause is not proven, and the crash could not be repeated on purpose.

- Both crashes happened at the same place inside Unity 6000.6.0f1, in `ShaderVariantMonitor::FrameFinished`. No project code is in the stack trace.
- The Home Bedroom and Classroom builds had no crash in 18 runs.
- Unity 6000.7.0f1 lists a fix for a rare player crash in shader variant analytics ([UUM-160719](https://unityreleases.com/issues/UUM-160719)). This may be the same fault, but Unity describes it when quitting or pausing, and these crashes happened while the room was running. The notes of 6000.6.1f1 to 6000.6.3f1 do not list the fix.

If a later build crashes, compare its stack trace with this one. Test the Unity version again before the first public build.

## Kitchen

Recorded 2027-01-01 in the same way, with breakfast on the table and no characters. Each value is the median of 4 runs. None of the 8 runs crashed.

| Measure | Entrance view | Turning once around |
|---|---|---|
| CPU frame, median | 1.03 ms | 1.13 ms |
| CPU frame, 95th percentile | 1.39 ms | 1.51 ms |
| GPU frame, median | 0.99 ms | 1.10 ms |
| GPU frame, 95th percentile | 1.37 ms | 1.49 ms |
| Draw calls, highest | 439 | 526 |
| Triangles, highest | 147,693 | 172,569 |
| Memory used | 299 MB | 297 MB |
| Time from start to the loaded room | 2.1 s | 2.1 s |

The Kitchen has the most draw calls of the four rooms so far, because it has many small things with several materials. The frame time is still the same as in the other rooms.

## Library

Recorded 2027-01-01 in the same way, with full shelves and no characters. Each value is the median of 4 runs. None of the 8 runs crashed.

| Measure | Entrance view | Turning once around |
|---|---|---|
| CPU frame, median | 1.39 ms | 1.26 ms |
| CPU frame, 95th percentile | 2.01 ms | 1.85 ms |
| GPU frame, median | 1.33 ms | 1.23 ms |
| GPU frame, 95th percentile | 2.00 ms | 1.83 ms |
| Draw calls, highest | 337 | 341 |
| Triangles, highest | 440,639 | 453,855 |
| Memory used | 282 MB | 285 MB |
| Time from start to the loaded room | 2.1 s | 2.1 s |

The Library has the most triangles of the five rooms so far and is the slowest, but it stays far below the provisional budget of 6 ms. The entrance view costs more than turning, because it shows most of the shelves at once.

## Cafeteria

Recorded 2027-01-01 in the same way, at lunch time with all chairs and meals and no characters. Each value is the median of 4 runs. None of the 8 runs crashed.

| Measure | Entrance view | Turning once around |
|---|---|---|
| CPU frame, median | 1.12 ms | 1.13 ms |
| CPU frame, 95th percentile | 1.52 ms | 1.52 ms |
| GPU frame, median | 1.08 ms | 1.10 ms |
| GPU frame, 95th percentile | 1.50 ms | 1.50 ms |
| Draw calls, highest | 431 | 433 |
| Triangles, highest | 429,503 | 431,791 |
| Memory used | 293 MB | 296 MB |
| Time from start to the loaded room | 2.1 s | 2.1 s |

The Cafeteria is the largest room and has the most draw calls in the environment report, but it is faster than the Library and about as fast as the Classroom.

## Club Room

Recorded 2027-01-01 in the same way, with all works and tools and no characters. Each value is the median of 4 runs. None of the 8 runs crashed.

| Measure | Entrance view | Turning once around |
|---|---|---|
| CPU frame, median | 1.04 ms | 1.17 ms |
| CPU frame, 95th percentile | 1.43 ms | 1.55 ms |
| GPU frame, median | 1.00 ms | 1.14 ms |
| GPU frame, 95th percentile | 1.41 ms | 1.52 ms |
| Draw calls, highest | 343 | 535 |
| Triangles, highest | 138,107 | 177,579 |
| Memory used | 290 MB | 291 MB |
| Time from start to the loaded room | 2.1 s | 2.1 s |

While turning, the Club Room has the most draw calls of the seven rooms so far, just ahead of the Kitchen. Both have many small things. The frame time is still about the same as in the Classroom.

## Courtyard

Recorded 2027-01-01 in the same way, with all plants and bicycles and no characters. Each value is the median of 4 runs. None of the 8 runs crashed.

| Measure | Entrance view | Turning once around |
|---|---|---|
| CPU frame, median | 1.23 ms | 1.20 ms |
| CPU frame, 95th percentile | 1.61 ms | 1.58 ms |
| GPU frame, median | 1.19 ms | 1.18 ms |
| GPU frame, 95th percentile | 1.59 ms | 1.56 ms |
| Draw calls, highest | 391 | 396 |
| Triangles, highest | 783,723 | 783,723 |
| Memory used | 290 MB | 289 MB |
| Time from start to the loaded place | 2.1 s | 2.1 s |

The triangles include the shadow passes, which draw the trees and hedges several times. That is why the number is far above the 221,148 triangles of the place itself. The frame time stays well below the provisional 6 ms, so the trees do not need a simpler version for a distance on this computer. Check this again when a GTX 1660 is available.

## Classroom with students

Recorded 2027-01-01 in the same way, in the finished Classroom. Main characters stand at the blackboard and background students sit at the desks. All play an animation, and hair and skirts move. Three copies of Haruka stand in for the main characters, and five different models for the students. Each value is the median of 4 runs. None of the 24 runs crashed.

Entrance view, where nearly everyone is visible:

| Measure | Empty room | 1 main + 6 students | 3 main + 10 students |
|---|---|---|---|
| CPU frame, median | 1.08 ms | 1.66 ms | 2.06 ms |
| CPU frame, 95th percentile | 1.36 ms | 2.07 ms | 2.52 ms |
| GPU frame, median | 1.06 ms | 1.52 ms | 1.94 ms |
| GPU frame, 95th percentile | 1.34 ms | 1.88 ms | 2.43 ms |
| Draw calls, highest | 337 | 459 | 587 |
| Triangles, highest | 306,091 | 827,573 | 1,457,929 |

Turning once around:

| Measure | Empty room | 1 main + 6 students | 3 main + 10 students |
|---|---|---|---|
| CPU frame, median | 1.17 ms | 1.46 ms | 1.66 ms |
| CPU frame, 95th percentile | 1.49 ms | 2.05 ms | 2.35 ms |
| GPU frame, median | 1.14 ms | 1.35 ms | 1.51 ms |
| GPU frame, 95th percentile | 1.48 ms | 1.80 ms | 2.23 ms |
| Draw calls, highest | 350 | 469 | 596 |
| Triangles, highest | 306,831 | 877,867 | 1,498,451 |

The planned class adds about 0.5 ms and the worst case about 0.9 ms of GPU time to the entrance view. Both stay well below the provisional 6 ms. Triangles include the shadow passes.

Memory was 483 to 508 MB in all cases. It cannot be compared between the columns, because the whole class is loaded first and the extra characters are then removed. This computer has an RTX 5060, so the result for the minimum computer with a GTX 1660 is still unknown.

## All places with seven characters

Recorded 2027-01-01 for the final report, in a Windows build that holds all eight places. Haruka, with her new collision shapes, and the six classmates stand in front of the start camera, play an animation, and their hair and skirts move. Each value is the median of 3 runs. None of the 48 runs crashed. The owner's Unity editor was open in the background, so the times may be slightly too high.

Entrance view:

| Place | CPU median | CPU 95th percentile | GPU median | GPU 95th percentile | Draw calls, highest | Triangles, highest | Memory used |
|---|---|---|---|---|---|---|---|
| Bedroom | 1.72 ms | 2.21 ms | 1.57 ms | 1.97 ms | 349 | 635,085 | 519 MB |
| Kitchen | 1.71 ms | 2.21 ms | 1.61 ms | 2.10 ms | 572 | 693,845 | 536 MB |
| Classroom | 1.77 ms | 2.29 ms | 1.60 ms | 2.08 ms | 470 | 852,243 | 509 MB |
| Corridor | 1.76 ms | 2.37 ms | 1.65 ms | 2.19 ms | 537 | 712,963 | 522 MB |
| Library | 2.04 ms | 2.59 ms | 1.94 ms | 2.49 ms | 470 | 986,791 | 514 MB |
| Cafeteria | 1.77 ms | 2.26 ms | 1.69 ms | 2.17 ms | 564 | 975,655 | 534 MB |
| Calligraphy Club | 1.85 ms | 2.50 ms | 1.70 ms | 2.29 ms | 479 | 693,729 | 525 MB |
| Courtyard | 1.95 ms | 2.57 ms | 1.83 ms | 2.34 ms | 524 | 1,329,875 | 527 MB |

Turning once around:

| Place | CPU median | CPU 95th percentile | GPU median | GPU 95th percentile | Draw calls, highest | Triangles, highest | Memory used |
|---|---|---|---|---|---|---|---|
| Bedroom | 1.42 ms | 1.99 ms | 1.29 ms | 1.75 ms | 478 | 859,119 | 510 MB |
| Kitchen | 1.47 ms | 2.11 ms | 1.34 ms | 1.92 ms | 657 | 714,929 | 537 MB |
| Classroom | 1.48 ms | 2.13 ms | 1.35 ms | 1.92 ms | 476 | 852,983 | 520 MB |
| Corridor | 1.46 ms | 2.09 ms | 1.35 ms | 1.90 ms | 583 | 769,497 | 541 MB |
| Library | 1.53 ms | 2.27 ms | 1.41 ms | 2.07 ms | 474 | 1,000,007 | 525 MB |
| Cafeteria | 1.48 ms | 2.10 ms | 1.36 ms | 1.93 ms | 566 | 977,943 | 556 MB |
| Calligraphy Club | 1.61 ms | 2.29 ms | 1.47 ms | 2.07 ms | 684 | 778,041 | 534 MB |
| Courtyard | 1.56 ms | 2.23 ms | 1.44 ms | 2.07 ms | 529 | 1,329,875 | 522 MB |

The slowest place is the Library, with 1.94 ms of GPU time. All places stay well below the provisional 6 ms. Draw calls and triangles include the characters and the shadow passes, so they cannot be compared with the budgets of the places.

This computer has an RTX 5060. The result for the minimum computer with a GTX 1660 is still unknown.
