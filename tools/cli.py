#!/usr/bin/env python3
"""Pack CLI (L35 §5). Pure-Python commands run anywhere; the others drive Blender in background.

  python tools/cli.py hashes                 # recompute tests/hashes.json (commit it on purpose)
  python tools/cli.py check                  # geometry checks of every variant (no Blender)
  python tools/cli.py build [ID] [--variant V] [--turntable]   # Blender: LODs, glb/fbx, previews, manifest
  python tools/cli.py export [ID]            # Blender: glb/fbx + manifest, no previews (R5 §5 `export`)
  python tools/cli.py preview ID [--turntable]  # Blender: previews/thumbnails of one asset (R5 §5 `preview`)
  python tools/cli.py validate               # glTF structure + UVs + manifest + Khronos gltf-validator
  python tools/cli.py compose                # Blender: sample scenes from L34 layouts
  python tools/cli.py release                # zips per engine in dist/release
Environment: BLENDER (default .tools/blender/blender.exe, or `blender` on PATH).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def blender() -> str:
    env = os.environ.get("BLENDER")
    if env:
        return env
    local = ROOT / ".tools" / "blender" / ("blender.exe" if os.name == "nt" else "blender")
    if local.exists():
        return str(local)
    found = shutil.which("blender")
    if not found:
        sys.exit("Blender not found: run `node tools/bootstrap.mjs` or set BLENDER")
    return found


def run_blender(script: str, args: list[str]) -> int:
    cmd = [blender(), "-b", "--factory-startup", "--offline-mode", "--python-exit-code", "1", "-P", str(ROOT / "tools" / script), "--", *args]
    return subprocess.run(cmd, check=False).returncode


def cmd_hashes() -> int:
    from tk_assets import registry

    data = {f"{a.id}/{v.name}": [m.geometry_hash() for m in a.lods(v)] for a in registry.discover() for v in a.variants}
    (ROOT / "tests" / "hashes.json").write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"tests/hashes.json: {len(data)} variants")
    return 0


def cmd_check() -> int:
    from tk_assets import checks, registry

    bad = n = 0
    for a in registry.discover():
        for v in a.variants:
            n += 1
            lods = a.lods(v)
            problems = checks.all_checks(lods[0], a.meta)
            for k, m in enumerate(lods[1:], start=1):
                problems += checks.lod_checks(m, a.meta, k)
            if problems:
                bad += 1
                print(f"FAIL {a.id}/{v.name}: {'; '.join(problems[:4])}")
    print(f"check: {n - bad}/{n} variants pass")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    cmd, rest = argv[0], argv[1:]
    if cmd == "hashes":
        return cmd_hashes()
    if cmd == "check":
        return cmd_check()
    if cmd == "build":
        return run_blender("run.py", ["build-all", *rest] if not rest or rest[0].startswith("-") else ["build", *rest])
    if cmd == "export":
        return run_blender("run.py", ["build-all", "--no-previews", *rest] if not rest or rest[0].startswith("-") else ["build", *rest, "--no-previews"])
    if cmd == "preview":
        if not rest or rest[0].startswith("-"):
            print("preview needs an asset id, e.g. `preview NAT_tree_pine`", file=sys.stderr)
            return 2
        return run_blender("run.py", ["build", *rest])
    if cmd == "validate":
        return subprocess.run([sys.executable, str(ROOT / "tools" / "validate.py"), *rest], check=False).returncode
    if cmd == "compose":
        return run_blender("compose.py", rest)
    if cmd == "release":
        return subprocess.run([sys.executable, str(ROOT / "tools" / "release.py"), *rest], check=False).returncode
    print(f"unknown command {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
