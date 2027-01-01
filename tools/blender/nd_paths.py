# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared paths and metadata access for the Blender scripts."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "unity/AssetLab/Assets/Art"
TEXTURES = ART / "Textures"
MATERIALS = ART / "Materials"
VALIDATOR = ROOT / "tools/validate/validate.py"


def script_args() -> list[str]:
    """Arguments after the -- on the Blender command line."""
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def metadata_path(item_id: str) -> Path:
    folder = "environments" if item_id.startswith("nd.env.") else "assets"
    return ROOT / "metadata" / folder / f"{item_id}.json"


def load_metadata(item_id: str) -> dict:
    return json.loads(metadata_path(item_id).read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def metadata_errors(metadata: dict) -> list[str]:
    return ask_validator("asset", metadata)


def environment_errors(metadata: dict, layout: dict) -> list[str]:
    return ask_validator("environment", {"metadata": metadata, "layout": layout})


def ask_validator(command: str, data: dict) -> list[str]:
    """The validator is a separate program under another license. Never import it here."""
    result = subprocess.run([sys.executable, str(VALIDATOR), command], input=json.dumps(data),
                            capture_output=True, text=True, encoding="utf-8", timeout=60)
    errors = [line.removeprefix("ERROR ") for line in result.stdout.splitlines() if line.startswith("ERROR ")]
    if result.returncode != (1 if errors else 0):
        raise RuntimeError(f"the validator failed: {result.stderr.strip()}")
    return errors


def asset_name(metadata: dict) -> str:
    """The <Name> in SM_<Name>.fbx."""
    return Path(metadata["export"]).stem.removeprefix("SM_")


def environment_name(metadata: dict) -> str:
    """The name of the folder that holds the layout."""
    return Path(metadata["export"]).parent.name


def skip_without_art() -> None:
    """For setUpModule: the textures are local files, so a fresh clone skips the tests that need them."""
    if not any(TEXTURES.glob("T_*.png")):
        raise unittest.SkipTest("the textures are local files")
