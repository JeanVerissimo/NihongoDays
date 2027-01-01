# Tool Versions

Recorded 2027-01-01. Update this file whenever a tool is upgraded.

| Tool | Version | Notes |
|---|---|---|
| Unity Editor | 6000.7.1f1 LTS | Replaced 6000.6.0f1 on 2027-01-01 after a [trial](reviews/unity-lts-trial.md) |
| Unity Hub | 4.0.4 | |
| URP | 17.7.0 | |
| UniVRM | 0.131.5 | VRM 1.0 packages `com.vrmc.gltf` and `com.vrmc.vrm`, pinned by Git tag |
| Blender | 5.2.1 LTS | Embedded Python 3.13.13 |
| Blender VRM add-on | 4.10.2 | |
| VRoid Studio | Steam build 27650755 | |
| Git | 2.53.0 | Git LFS 3.7.1 is installed but not used |
| Python (standalone scripts) | 3.12.13 | Managed by uv |

## Setup after cloning

Run these once inside the repository:

```sh
git config core.longpaths true
git config core.hooksPath tools/githooks
```

Then open `unity/AssetLab` with Unity 6000.7.1f1. In the first import, errors about `.vrm` files are normal. The project imports those files a second time by itself and logs the result.

## Files kept outside Git

Binary art is not in Git, so a clone contains no models or textures. See section 10 of the [production standards](production-standards.md).

Raw Mixamo downloads must not be committed. Keep them in a backed-up folder outside the repository.
