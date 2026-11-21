"""Entry point inside Blender (R5 §3):

  blender -b --factory-startup --python-exit-code 1 -P tools/run.py -- build-all [--only ID] [--variant V]
          [--no-previews] [--turntable] [--out dist]

For every published variant: build LODs (pure Python), run the geometry checks, convert to Blender
objects with palette UVs, add the UCX collision, export glb (one per LOD) and FBX (all LODs + UCX),
render the Workbench preview, and write dist/manifest.json (asset-manifest.v1). Serial on purpose
(low-power laptop). Exits 1 if any variant fails a check.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tk_assets import GENERATOR_VERSION, checks  # noqa: E402
from tk_assets import blender as tb  # noqa: E402
from tk_assets.palette import Palette  # noqa: E402
from tk_assets.registry import discover  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def args() -> dict:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    a = {"cmd": argv[0] if argv else "build-all", "only": None, "variant": None, "previews": True, "turntable": False, "out": "dist"}
    i = 1
    while i < len(argv):
        k = argv[i]
        if k in ("--only", "--variant", "--out"):
            a[k[2:]] = argv[i + 1]
            i += 2
            continue
        if k == "--no-previews":
            a["previews"] = False
        elif k == "--turntable":
            a["turntable"] = True
        else:
            a["only"] = k  # `build NAT_tree_pine`
        i += 1
    return a


def main() -> int:
    a = args()
    out = ROOT / a["out"]
    pal = Palette.load(ROOT / "palette" / "default.json")
    atlas = ROOT / "palette" / "T_Palette_256.png"
    png = pal.atlas_png()
    if not atlas.exists() or atlas.read_bytes() != png:  # no churn from a different zlib (CR-11)
        if not atlas.exists() or _pixels(atlas.read_bytes()) != _pixels(png):
            atlas.write_bytes(png)
    assets = discover(only=a["only"])
    if not assets:
        print(f"no asset matches {a['only']}", file=sys.stderr)
        return 1
    manifest_path = out / "manifest.json"
    partial = a["only"] or a["variant"]  # a partial build merges into the manifest (CR-7)
    entries = {e["id"]: e for e in json.loads(manifest_path.read_text(encoding="utf-8"))["assets"]} if manifest_path.exists() and partial else {}
    failures = 0
    t0 = time.time()
    for asset in assets:
        for v in asset.variants:
            if a["variant"] and v.name != a["variant"]:
                continue
            vid = f"{asset.meta.mesh_name}_{v.name}"
            lods = asset.lods(v)
            problems = checks.all_checks(lods[0], asset.meta)
            for k, m in enumerate(lods[1:], start=1):
                problems += checks.lod_checks(m, asset.meta, k)
            if problems:
                failures += 1
                print(f"FAIL {vid}: " + "; ".join(problems[:6]))
            tb.reset_scene()
            mat = tb.palette_material(atlas)
            objs = []
            for k, m in enumerate(lods):
                name = vid if len(lods) == 1 else f"{vid}_LOD{k}"
                objs.append(tb.to_object(m, name, pal, mat))
            col_mesh = tb.collision_mesh(lods[0], asset.meta.collision)
            ucx = tb.collision_object(col_mesh, f"UCX_{vid}_00")
            files = {}
            for k, o in enumerate(objs):
                p = out / "glb" / (f"{vid}.glb" if k == 0 else f"{vid}_LOD{k}.glb")
                tb.export_glb([o], p)
                files[p.relative_to(out).as_posix()] = sha256(p)
            fbx = out / "fbx" / f"{vid}.fbx"
            tb.export_fbx(objs + [ucx], fbx)
            files[fbx.relative_to(out).as_posix()] = sha256(fbx)
            if a["previews"]:
                for o in objs[1:] + [ucx]:
                    o.hide_render = True
                cam = tb.setup_preview(512)
                tb.frame_camera(cam, lods[0])
                prev = out / "previews" / f"{vid}.png"
                tb.render(prev)
                files[prev.relative_to(out).as_posix()] = sha256(prev)
                thumb = out / "thumbs" / f"{vid}.webp"
                tb.thumbnail(prev, thumb)
                files[thumb.relative_to(out).as_posix()] = sha256(thumb)
                if a["turntable"]:
                    bpy_scene_turntable(cam, lods[0], out / "previews" / f"{vid}_turn", objs[0])
            (x0, y0, z0), (x1, y1, z1) = lods[0].bounds()
            entries[vid] = {
                "schema": "asset-manifest.v1",
                "id": vid,
                "asset": asset.meta.id,
                "title": asset.meta.title or asset.meta.id,
                "kit": asset.meta.kit,
                "kind": asset.meta.kind,
                "size_class": asset.meta.size,
                "tags": list(asset.meta.tags),
                "variant": v.name,
                "params": asset.params(v).as_dict(),
                "seed": v.seed,
                "geometry_hash": lods[0].geometry_hash(),
                "geometry_hash_lods": [m.geometry_hash() for m in lods],
                "tris": [m.tris() for m in lods],
                "budget": list(asset.meta.budget),
                "bounds_m": [round(x1 - x0, 4), round(y1 - y0, 4), round(z1 - z0, 4)],
                "pivot": "base-centre" if asset.meta.kind == "prop" else "corner",
                "collision": {"kind": asset.meta.collision, "verts": len(col_mesh.verts), "name": f"UCX_{vid}_00"},
                "files": files,
                "blender_version": tb.blender_version(),
                "generator_version": GENERATOR_VERSION,
                "license": "CC0-1.0",
                "provenance": "procedural-code",
                "checks": "pass" if not problems else "fail",
            }
            print(f"ok   {vid}  tris={[m.tris() for m in lods]}")
    out.mkdir(parents=True, exist_ok=True)
    ordered = [entries[k] for k in sorted(entries)]
    # Determinism across interpreters (R5 §3.1): Blender's Python must reproduce tests/hashes.json.
    recorded_path = ROOT / "tests" / "hashes.json"
    if recorded_path.exists():
        recorded = json.loads(recorded_path.read_text(encoding="utf-8"))
        for e in ordered:
            key = f"{e['asset']}/{e['variant']}"
            if key in recorded and recorded[key] != e["geometry_hash_lods"]:
                failures += 1
                print(f"FAIL {e['id']}: geometry hash differs from tests/hashes.json inside Blender")
    manifest_path.write_text(
        json.dumps({"schema": "asset-manifest.v1", "pack": "TrysacLowPolySampler", "version": GENERATOR_VERSION, "assets": ordered}, indent=1) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"built {len(ordered)} variants in {time.time() - t0:.1f} s, {failures} failing")
    return 1 if failures else 0


def bpy_scene_turntable(cam, mesh, stem: Path, obj) -> None:
    """24-frame turntable at 256 px (PNG frames in previews/<id>_turn/; the gallery uses model-viewer instead, ADR-0007)."""
    import bpy  # type: ignore[import-not-found]

    sc = bpy.context.scene
    sc.render.resolution_x = sc.render.resolution_y = 256
    stem.mkdir(parents=True, exist_ok=True)
    for f in range(24):
        obj.rotation_euler = (0.0, 0.0, 2 * math.pi * f / 24)
        tb.render(stem / f"{f:02d}.png")
    obj.rotation_euler = (0.0, 0.0, 0.0)
    sc.render.resolution_x = sc.render.resolution_y = 512


def _pixels(png: bytes) -> bytes:
    """Decoded scanlines of our own PNG (IDAT chunks inflated), to compare atlases by content."""
    import zlib

    data, pos = b"", 8
    while pos < len(png):
        n = int.from_bytes(png[pos : pos + 4], "big")
        if png[pos + 4 : pos + 8] == b"IDAT":
            data += png[pos + 8 : pos + 8 + n]
        pos += 12 + n
    return zlib.decompress(data)


if __name__ == "__main__":
    try:
        code = main()
    except Exception as e:  # noqa: BLE001 — report and fail the Blender process
        import traceback

        traceback.print_exc()
        print(f"error: {e}", file=sys.stderr)
        code = 1
    sys.exit(code)
