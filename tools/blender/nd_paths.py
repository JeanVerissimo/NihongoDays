"""Shared paths and metadata access for the Blender scripts."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "unity/AssetLab/Assets/Art"
TEXTURES = ART / "Textures"
MATERIALS = ART / "Materials"

sys.path.insert(0, str(ROOT / "tools/validate"))
import validate  # noqa: E402  (needs the path above)


def script_args() -> list[str]:
    """Arguments after the -- on the Blender command line."""
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def metadata_path(asset_id: str) -> Path:
    return ROOT / "metadata/assets" / f"{asset_id}.json"


def load_metadata(asset_id: str) -> dict:
    return json.loads(metadata_path(asset_id).read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def asset_name(metadata: dict) -> str:
    """The <Name> in SM_<Name>.fbx."""
    return Path(metadata["export"]).stem.removeprefix("SM_")
