# SPDX-FileCopyrightText: 2027 Jean Verissimo
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check and export assets.

blender --background --python-exit-code 1 --python tools/blender/export_asset.py -- <id> [<id> ...] [--update-materials]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy  # noqa: E402

from nd_export import export_asset  # noqa: E402
from nd_paths import ROOT, load_metadata, script_args  # noqa: E402

args = script_args()
ids = [a for a in args if not a.startswith("--")]
if not ids:
    raise SystemExit(__doc__)
for asset_id in ids:
    metadata = load_metadata(asset_id)
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / metadata["source"]))
    for warning in export_asset(metadata, "--update-materials" in args):
        print(f"WARNING {warning}")
    print(f"EXPORTED {asset_id}")
