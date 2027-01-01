"""Rebuild one environment in Unity from its .blend, check it and record its measurements.

Usage: python tools/validate/environment.py <id> [--no-bake]

Close the Unity project first. Set ND_BLENDER or ND_UNITY if a program is not in its default folder.
Pictures and reports go to renders/<id>/. Exit code 1 means that something failed.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "unity/AssetLab"
TOLERANCE = 0.0002  # Meters. On a 17 cm pencil this is less than 0.1 degrees.


def compare(blender: list[dict], unity: list[dict]) -> list[str]:
    """Compare the corner points of every mesh, wherever the two programs place them."""
    first, second = ({p["name"]: points(p["corners"]) for p in parts} for parts in (blender, unity))
    errors = [f"{name} exists only in {'Blender' if name in first else 'Unity'}" for name in sorted(first.keys() ^ second.keys())]
    for name in sorted(first.keys() & second.keys()):
        # The corners come in another order, so each one is compared with the nearest.
        distance = max(min(math.dist(a, b) for b in second[name]) for a in first[name])
        if distance > TOLERANCE:
            errors.append(f"{name} is {distance * 1000:.1f} mm away from its place in Blender")
    return errors


def points(values: list[float]) -> list[tuple]:
    return list(zip(values[::3], values[1::3], values[2::3]))


def program(variable: str, default: str) -> str:
    path = os.environ.get(variable, default)
    if not Path(path).is_file():
        sys.exit(f"ERROR {path} not found. Set {variable} to the full path of the program")
    return path


def project_is_open() -> bool:
    """Unity keeps this file locked while the project is open."""
    lock = PROJECT / "Temp/UnityLockfile"
    try:
        with lock.open("r+b"):
            return False
    except FileNotFoundError:
        return False
    except PermissionError:
        return True


def blender(script: str, identifier: str) -> list[str]:
    return [program("ND_BLENDER", "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"), "--background",
            "--python-exit-code", "1", "--python", str(ROOT / "tools/blender" / script), "--", identifier]


def finish(process: subprocess.Popen, name: str, log: Path) -> None:
    """Wait for a program and show the useful part of its output if it failed."""
    if process.wait() == 0:
        return
    text = log.read_text(encoding="utf-8", errors="replace")
    useful = re.findall(r"^(?:ERROR .*|.*error CS\d+.*|\w*(?:Exception|Error): .*(?:\n\w+_\d\d: .*)*|no model .*)$", text, re.M)
    sys.exit(f"ERROR {name} failed, see {log}\n" + "\n".join(dict.fromkeys(useful)))


def start(command: list[str], log: Path) -> subprocess.Popen:
    with log.open("wb") as output:
        return subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT)


def main(argv: list[str]) -> int:
    options = {a for a in argv if a.startswith("--")}
    ids = [a for a in argv if a not in options]
    if len(ids) != 1 or options - {"--no-bake"}:
        print(__doc__)
        return 2
    identifier = ids[0]
    record = ROOT / "metadata/environments" / f"{identifier}.json"
    if not record.is_file():
        sys.exit(f"ERROR no environment {identifier}")
    if project_is_open():
        sys.exit("ERROR the Unity project is open. Close it first")
    folder = ROOT / "renders" / identifier
    folder.mkdir(parents=True, exist_ok=True)

    log = folder / "export.log"
    finish(start(blender("export_environment.py", identifier), log), "the Blender export", log)
    version = re.search(r"m_EditorVersion: (\S+)", (PROJECT / "ProjectSettings/ProjectVersion.txt").read_text())[1]
    layout = Path(json.loads(record.read_text(encoding="utf-8"))["export"]).relative_to("unity/AssetLab").as_posix()
    unity_log, preview_log = folder / "unity.log", folder / "preview.log"
    command = [program("ND_UNITY", f"C:/Program Files/Unity/Hub/Editor/{version}/Editor/Unity.exe"), "-batchmode", "-quit",
               "-projectPath", str(PROJECT), "-executeMethod",
               "NihongoDays.Tooling.Editor.EnvironmentBuilder.RebuildFromCommandLine", "-ndLayout", layout, "-logFile", "-"]
    unity = start(command + (["-ndNoBake"] if "--no-bake" in options else []), unity_log)
    preview = start(blender("preview_environment.py", identifier), preview_log)
    try:
        finish(unity, "the Unity rebuild", unity_log)
    finally:
        preview.wait()
    finish(preview, "the Blender preview", preview_log)

    report = json.loads((folder / "unity.json").read_text(encoding="utf-8"))
    parts = json.loads((folder / "blender.json").read_text(encoding="utf-8"))["parts"]
    errors = compare(parts, report["parts"])
    for message in report["warnings"]:
        print(f"WARNING {message}")
    for message in errors:
        print(f"ERROR {message}")
    if errors:
        return 1
    measured = {key: round(report[key], 1) for key in ("triangles", "draw_calls", "texture_mb")}
    print(f"{identifier}: {len(parts)} meshes match within {TOLERANCE * 1000} mm. {measured}, {report['lightmaps']} lightmaps")
    if report["baked"]:  # Without baked light the texture memory would be too low.
        metadata = json.loads(record.read_text(encoding="utf-8"))
        metadata["measured"] = measured
        record.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8", newline="\n")
    return subprocess.run([sys.executable, str(ROOT / "tools/validate/validate.py")]).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
