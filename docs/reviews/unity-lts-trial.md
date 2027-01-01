# Trial of Unity 6.7 LTS

**Status: waiting for the owner's decision.** Tested on 2027-01-01 with Unity 6000.7.1f1 on a copy of the project. The project itself still uses 6000.6.0f1.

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
3. **The speed test reported twice the real number of draw calls.** Unity 6.7 has a new counter that already holds the total, and `FrameTimeProbe.cs` added it to the others. The fix is to leave that counter out. It is not written yet.

The crashes and wrong textures that [some users report](https://discussions.unity.com/t/what-the-hell-happened-to-unity-6-7-lts-import-workers-crash-textures-import-wrong-the-cache-is-broken-and-6000-7-1f1-fixes-nothing/1745216) did not appear here.

## Not tested

- Working in the editor window by hand. Every check ran from the command line
- A light bake of the other 7 places
- Whether the [rare crash of the Windows build](../performance-baseline.md#crash-while-measuring) is gone. Nine runs are too few to show that

## What a switch would do

1. Close the Unity editor and back up the local art.
2. Make the corrections above and update the version, the packages and the project settings.
3. Import everything again, which takes a few minutes, and import the character files a second time if needed.
4. Run all tests, compare the pictures of every place again, and ask for approval before the push.

Unity 6.7 asks for its terms to be accepted when it is first opened. Only the owner can do that.

Going back is possible: restore the previous commit and import again with 6.6. Version 6.6 should stay installed until the switch is approved.
