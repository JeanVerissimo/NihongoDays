# Trial of Unity 6.7 LTS and the switch

**Status: the owner approved the switch on 2027-01-01. The switched project waits for the owner's review.** The trial used Unity 6000.7.1f1 on a copy of the project. The result of the switch is [at the end](#the-switch).

## Recommendation

**Switch to 6.7 LTS before gameplay starts.** Unity 6.6 receives no more fixes. In the copy, 6.7 LTS gave the same pictures and slightly better speed after the small corrections below.

## Results

| Check | Result |
|---|---|
| First import of everything | 160 seconds, no script errors. The 14 character files failed and needed a second import |
| Edit mode tests | 453 of 453 pass, after the corrections |
| Pictures of all 8 places with characters | 31 pictures compared with 6.6. The largest average difference is 0.44 on a scale of 255, which the eye cannot see |
| Characters | No broken materials. All 14 expressions of the Teacher work |
| Rebuild and light bake of the Classroom | 75 seconds. Triangles, draw calls and texture memory equal the approved record, and the picture is the same |
| Windows build | Works. The first build took 12 minutes because of shaders, the next one 23 seconds |
| Crashes | None in 9 measuring runs of the Windows build |

### Speed

Windows build, 1920 × 1080, seven characters, still camera. Values are the median of 3 runs, and the two versions took turns.

| Place | GPU 6.6 | GPU 6.7 | Memory 6.6 | Memory 6.7 |
|---|---|---|---|---|
| Library | 1.85 ms | 1.79 ms | 528 MB | 553 MB |
| Courtyard | 1.77 ms | 1.72 ms | 519 MB | 546 MB |
| Classroom | 1.60 ms | 1.50 ms | 522 MB | 544 MB |

## Problems found

1. **Sky, clouds and distant scenery were black or gray.** Since 6.7, a glowing material needs the extra flag `RealtimeDirectEmission` to glow on screen. Two small changes in `NdMaterialImporter.cs` fix it: the flag, and a new importer version. Tested in the copy.
2. **All 14 character files failed in the first import.** UniVRM read them before its shader was ready. Importing them again fixed all of them. This can also happen on a fresh copy of the project.
3. **The speed test reported twice the real number of draw calls.** Unity 6.7 has a new counter that already holds the total, and `FrameTimeProbe.cs` added it to the others. The fix leaves that counter out.

The crashes and wrong textures that [some users report](https://discussions.unity.com/t/what-the-hell-happened-to-unity-6-7-lts-import-workers-crash-textures-import-wrong-the-cache-is-broken-and-6000-7-1f1-fixes-nothing/1745216) did not appear here.

## The switch

The project now uses Unity 6000.7.1f1 with URP 17.7.0. UniVRM stays at 0.131.5. Before the switch, all local art was copied to the backup folder and compared file by file.

The three problems above are corrected in the project. `VrmImportRetry.cs` now imports a character again by itself when its first import fails. In an import from zero it repaired all 14 files.

| Check after the switch | Result |
|---|---|
| Blender, Python and Unity tests | All pass, 453 of them in Unity |
| Pictures of all 8 places | 31 pictures, largest average difference to 6.6 is still 0.44 of 255 |
| Speed in all 8 places, still and turning | At most 1.81 ms on the GPU, at most 592 MB of memory |
| Draw calls | The speed test shows the same numbers as with 6.6 again |
| Crashes | None in 16 runs |
| Rebuild and light bake of all 8 places, done in the trial copy | Triangles, draw calls and texture memory equal the approved records. 9 pictures, largest average difference 0.39 of 255 |

## Good to know

- Unity 6.7 asks for its terms to be accepted when it is first opened. Only the owner can do that
- The first import prints errors about `.vrm` files before the repair. That is expected
- `ProjectSettings/PackageManager.policy` is created by Unity and cannot be read as text. It stays out of Git, because it is not clear what it contains
- Nobody has worked in the 6.7 editor window by hand yet. Every check ran from the command line
- The [rare crash of the Windows build](../performance-baseline.md#crash-while-measuring) did not appear in 25 runs with 6.7, which are too few to prove that it is gone

Going back is possible: restore the previous commit and import again with 6.6. Version 6.6 should stay installed until the switch is approved.
