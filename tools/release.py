#!/usr/bin/env python3
"""Builds the release zips (L35 §5) from dist/ (run `cli.py build` and `cli.py compose` first):

  dist/release/TrysacLowPolySampler_<version>_godot.zip   glb + generated .tscn sample scenes
  dist/release/TrysacLowPolySampler_<version>_unity.zip   FBX (LOD0-2 + UCX) + editor importer script
  dist/release/TrysacLowPolySampler_<version>_unreal.zip  FBX + UE Python import script
  dist/release/TrysacLowPolySampler_<version>_source.zip  generators, tk_assets, tools, palette, layouts
  dist/release/SHA256SUMS.txt

Every zip carries LICENSE, the manifest, the palette atlas and the scene JSON files. No executables.
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))

from tk_assets import __version__  # noqa: E402

PACK = f"TrysacLowPolySampler_{__version__}"
BUDGET_MB = 25.0
FIXED_TIME = (2026, 1, 1, 0, 0, 0)  # reproducible zips


def add(z: zipfile.ZipFile, src: Path, arc: str) -> None:
    info = zipfile.ZipInfo(arc, FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    z.writestr(info, src.read_bytes())


def add_text(z: zipfile.ZipFile, text: str, arc: str) -> None:
    info = zipfile.ZipInfo(arc, FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(info, text.encode("utf-8"))


def common(z: zipfile.ZipFile, base: str) -> None:
    add(z, ROOT / "LICENSE", f"{base}/LICENSE")
    add(z, ROOT / "LICENSE-ASSETS", f"{base}/LICENSE-ASSETS")
    add(z, DIST / "manifest.json", f"{base}/manifest.json")
    add(z, ROOT / "palette" / "T_Palette_256.png", f"{base}/Textures/T_Palette_256.png")
    for s in sorted((DIST / "scenes").glob("*.scene.json")):
        add(z, s, f"{base}/Scenes/{s.name}")


def godot_scene(scene: dict) -> str:
    """Godot 4 .tscn instancing the pack glb files; Blender Z-up (x, y, z) -> Godot Y-up (x, z, -y)."""
    files = sorted({f"{p['asset']}_{p['variant']}" for p in scene["placements"]})
    ids = {f: k + 1 for k, f in enumerate(files)}
    lines = [f'[gd_scene load_steps={len(files) + 1} format=3]', ""]
    for f, k in ids.items():
        lines.append(f'[ext_resource type="PackedScene" path="res://TrysacSampler/Models/SM_{f}.glb" id="{k}"]')
    lines += ["", f'[node name="{scene["scene"].title()}" type="Node3D"]', ""]
    for n, p in enumerate(scene["placements"]):
        f = f"{p['asset']}_{p['variant']}"
        lines.append(f'[node name="{f}_{n:03d}" parent="." instance=ExtResource("{ids[f]}")]')
        lines.append(f"position = Vector3({p['x']:.4f}, {p['z']:.4f}, {-p['y']:.4f})")
        if p["rot_z"]:
            lines.append(f"rotation = Vector3(0, {math.radians(p['rot_z']):.6f}, 0)")
        lines.append("")
    return "\n".join(lines)


def build() -> int:
    out = DIST / "release"
    out.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((DIST / "manifest.json").read_text(encoding="utf-8"))
    zips = []

    path = out / f"{PACK}_godot.zip"
    with zipfile.ZipFile(path, "w") as z:
        base = "TrysacSampler"
        common(z, base)
        for e in manifest["assets"]:
            for rel in e["files"]:
                if rel.startswith("glb/") and "_LOD" not in rel:
                    add(z, DIST / rel, f"{base}/Models/{Path(rel).name}")
        for s in sorted((DIST / "scenes").glob("*.scene.json")):
            add_text(z, godot_scene(json.loads(s.read_text(encoding="utf-8"))), f"{base}/Scenes/{s.stem.replace('.scene', '')}.tscn")
        add(z, ROOT / "engines" / "godot" / "README.md", f"{base}/README.md")
    zips.append(path)

    for engine in ("unity", "unreal"):
        path = out / f"{PACK}_{engine}.zip"
        with zipfile.ZipFile(path, "w") as z:
            base = "TrysacSampler"
            common(z, base)
            for e in manifest["assets"]:
                for rel in e["files"]:
                    if rel.startswith("fbx/"):
                        add(z, DIST / rel, f"{base}/Models/{Path(rel).name}")
            for f in sorted((ROOT / "engines" / engine).rglob("*")):
                if f.is_file():
                    add(z, f, f"{base}/{f.relative_to(ROOT / 'engines' / engine).as_posix()}")
        zips.append(path)

    path = out / f"{PACK}_source.zip"
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    with zipfile.ZipFile(path, "w") as z:
        for rel in tracked:
            keep_dir = rel.startswith(("generators/", "tk_assets/", "tools/", "palette/", "layouts/", "schema/", "tests/", "engines/"))
            if keep_dir or rel in ("LICENSE", "LICENSE-ASSETS", "README.md", "pyproject.toml"):
                add(z, ROOT / rel, f"{PACK}_source/{rel}")
    zips.append(path)

    sums = []
    bad = 0
    for p in zips:
        mb = p.stat().st_size / 2**20
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        sums.append(f"{digest}  {p.name}")
        flag = "" if mb <= BUDGET_MB else "  OVER BUDGET"
        bad += bool(flag)
        print(f"{p.name}: {mb:.2f} MB{flag}")
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8", newline="\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(build())
