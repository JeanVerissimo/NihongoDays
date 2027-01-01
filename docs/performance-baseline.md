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
