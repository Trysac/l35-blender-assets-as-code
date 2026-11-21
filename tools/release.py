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
import re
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


def _info(arc: str) -> zipfile.ZipInfo:
    """Fixed time, Unix host and 0644 on every entry, so the bytes do not depend on the OS that
    packs them (code review CR-5). The deflate output still depends on the zlib build (stock zlib
    vs zlib-ng), so SHA256SUMS are reproducible per toolchain; `make eval` packs twice to prove it."""
    info = zipfile.ZipInfo(arc, FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o644 << 16
    return info


def add_bytes(z: zipfile.ZipFile, data: bytes, arc: str) -> None:
    z.writestr(_info(arc), data)


def add(z: zipfile.ZipFile, src: Path, arc: str) -> None:
    add_bytes(z, src.read_bytes(), arc)


def add_text(z: zipfile.ZipFile, text: str, arc: str) -> None:
    add_bytes(z, text.encode("utf-8"), arc)


def head_files(prefix: str = "") -> list[str]:
    """Paths committed at HEAD (NUL-separated, so spaces are safe)."""
    out = subprocess.run(["git", "ls-tree", "-r", "-z", "--name-only", "HEAD", "--", prefix or "."], cwd=ROOT, capture_output=True, check=True).stdout
    return sorted(p.decode("utf-8") for p in out.split(b"\0") if p)


def head_blob(rel: str) -> bytes:
    """File content as committed at HEAD, never the working tree (code review CR-6 / SR-3)."""
    return subprocess.run(["git", "cat-file", "blob", f"HEAD:{rel}"], cwd=ROOT, capture_output=True, check=True).stdout


def verify_manifest(manifest: dict) -> list[str]:
    """Refuses to package a variant that failed its checks or a file whose bytes changed (CR-6)."""
    bad = []
    for e in manifest["assets"]:
        if e.get("checks") != "pass":
            bad.append(f"{e['id']}: checks = {e.get('checks')}")
        for rel, digest in e["files"].items():
            f = DIST / rel
            if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != digest:
                bad.append(f"{e['id']}: {rel} missing or changed since the build")
    return bad


SAFE_NAME = re.compile(r"^[A-Za-z0-9_]+$")
ENGINE_FILES = (".cs", ".py", ".md")


def common(z: zipfile.ZipFile, base: str) -> None:
    add(z, ROOT / "LICENSE", f"{base}/LICENSE")
    add(z, ROOT / "LICENSE-ASSETS", f"{base}/LICENSE-ASSETS")
    add(z, DIST / "manifest.json", f"{base}/manifest.json")
    add(z, ROOT / "palette" / "T_Palette_256.png", f"{base}/Textures/T_Palette_256.png")
    for s in sorted((DIST / "scenes").glob("*.scene.json")):
        add(z, s, f"{base}/Scenes/{s.name}")


def godot_scene(scene: dict) -> str:
    """Godot 4 .tscn instancing the pack glb files; Blender Z-up (x, y, z) -> Godot Y-up (x, z, -y)."""
    for value in [scene["scene"], *(v for p in scene["placements"] for v in (p["asset"], p["variant"]))]:
        if not SAFE_NAME.match(str(value)):
            raise ValueError(f"unsafe name in scene JSON: {value!r}")  # no .tscn injection (SR-9)
    files = sorted({f"{p['asset']}_{p['variant']}" for p in scene["placements"]})
    ids = {f: k + 1 for k, f in enumerate(files)}
    lines = [f"[gd_scene load_steps={len(files) + 1} format=3]", ""]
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
    problems = verify_manifest(manifest)
    if problems:
        print("release refused:", *problems[:20], sep="\n  ", file=sys.stderr)
        return 1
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
            prefix = f"engines/{engine}/"
            for rel in head_files(prefix):  # committed importer scripts and docs only (SR-2)
                if rel.endswith(ENGINE_FILES):
                    add_bytes(z, head_blob(rel), f"{base}/{rel[len(prefix) :]}")
        zips.append(path)

    path = out / f"{PACK}_source.zip"
    with zipfile.ZipFile(path, "w") as z:
        for rel in head_files():
            keep_dir = rel.startswith(("generators/", "tk_assets/", "tools/", "palette/", "layouts/", "schema/", "tests/", "engines/"))
            if keep_dir or rel in ("LICENSE", "LICENSE-ASSETS", "README.md", "pyproject.toml"):
                add_bytes(z, head_blob(rel), f"{PACK}_source/{rel}")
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
