# Nihongo Days

A desktop 3D game for learning Japanese through everyday life at home and school, built with Unity and Blender.

**Status:** the 3D library is finished: eight places, their 184 models, the main character Haruka, the Teacher and six classmates. The game itself has just started: the player can walk through all places and talk to the first two people.

## What is here

| Folder | Contents |
|---|---|
| [docs](docs) | [Game design](docs/game-design.md), [teaching method](docs/teaching-method.md), [curriculum](docs/curriculum/japanese-n5-curriculum.md), [day scripts](docs/days), [technical plan](docs/technical-plan.md), [production plan](docs/3d-production-plan.md), [standards](docs/production-standards.md), [art direction](docs/art-direction.md), [asset pipeline](docs/asset-pipeline.md), [environment pipeline](docs/environment-pipeline.md) and [character checklist](docs/character-checklist.md) |
| [tools/blender](tools/blender) | Python scripts that build, check, preview and export assets |
| [tools/validate](tools/validate) | Metadata and repository checks, and the command that rebuilds a room |
| [unity/AssetLab](unity/AssetLab) | Unity project with the game in `Assets/Game`. It also imports and tests the assets |
| [metadata](metadata) | One JSON record per asset, environment and character |
| [licenses](licenses) | Register of third-party items |

**Models and textures are not included.** Binary art is kept outside Git, so a clone contains the code and documents only. Tests that need the art are skipped, and the metadata check reports the missing files. The scripts that build the characters are not included either.

## Running the checks

Except for the GPL scripts in `tools/blender`, these steps are for the owner and for people who have written permission.

You need Python 3.10 or later for the checks, Blender 5.2 for the asset tools and Unity 6000.7.1f1 for the Unity project. Exact versions are in [tool versions](docs/tool-versions.md).

```sh
python tools/validate/validate.py
python -m unittest discover -s tools/validate
```

Open `unity/AssetLab` from Unity Hub. The [asset pipeline](docs/asset-pipeline.md) explains how to export an asset from Blender.

## License

**Copyright (c) 2027 Jean Verissimo. All Rights Reserved.**

This repository is public for viewing only. You may not use, copy, modify or distribute the code, documents or assets without the owner's explicit written permission. See the [license](LICENSE).

**One exception:** the Blender scripts in [tools/blender](tools/blender) are under the [GNU GPL, version 3 or later](tools/blender/LICENSE), because they use Blender's Python interface. The exception covers only the files in that folder, not the assets made with them.

Third-party items, including Unity packages and Unity template files, keep their own licenses.

## Contributions

This is a personal portfolio project, so pull requests are not accepted. The assets and tools are built with AI assistance and reviewed by the project owner.
