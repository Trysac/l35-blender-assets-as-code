#!/usr/bin/env python3
"""Validation of the exported pack (R5 §6), outside Blender:

- dist/manifest.json against schema/asset-manifest.v1.json;
- every file listed exists and matches its SHA-256;
- every .glb: glTF 2.0 binary, one mesh, Y-up, no cameras/lights/animations, one material with the
  palette texture sampled NEAREST, every TEXCOORD_0 inside the interior of one palette cell (no
  bleeding), triangle count equal to the manifest, height equal to the manifest bounds;
- pack size budget (zip of the LOD0 and LOD glb files <= 25 MB);
- Khronos gltf-validator (node tools/gltf-validate.mjs) with 0 errors and 0 warnings.

  python tools/validate.py [--dist dist] [--no-khronos]
"""

from __future__ import annotations

import hashlib
import io
import json
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tk_assets.palette import uv_inside_swatch  # noqa: E402

NEAREST = 9728
COMPONENT = {5126: ("f", 4), 5123: ("H", 2), 5125: ("I", 4), 5121: ("B", 1)}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_glb(path: Path) -> tuple[dict, bytes]:
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67 or version != 2 or length != len(data):
        raise ValueError("not a glTF 2.0 binary")
    jlen, jtype = struct.unpack_from("<II", data, 12)
    if jtype != 0x4E4F534A:
        raise ValueError("first chunk is not JSON")
    gltf = json.loads(data[20 : 20 + jlen])
    off = 20 + jlen
    blen, btype = struct.unpack_from("<II", data, off)
    if btype != 0x004E4942:
        raise ValueError("second chunk is not BIN")
    return gltf, data[off + 8 : off + 8 + blen]


def accessor(gltf: dict, binary: bytes, index: int) -> list:
    acc = gltf["accessors"][index]
    view = gltf["bufferViews"][acc["bufferView"]]
    fmt, size = COMPONENT[acc["componentType"]]
    n = NCOMP[acc["type"]]
    stride = view.get("byteStride", size * n)
    base = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    out = []
    for i in range(acc["count"]):
        vals = struct.unpack_from("<" + fmt * n, binary, base + i * stride)
        out.append(vals if n > 1 else vals[0])
    return out


def check_glb(path: Path, tris_expected: int, height_expected: float) -> list[str]:
    problems = []
    try:
        gltf, binary = read_glb(path)
    except Exception as e:  # noqa: BLE001
        return [f"{path.name}: {e}"]
    if gltf.get("asset", {}).get("version") != "2.0":
        problems.append("asset.version is not 2.0")
    for forbidden in ("cameras", "animations", "skins"):
        if gltf.get(forbidden):
            problems.append(f"contains {forbidden}")
    if "KHR_lights_punctual" in json.dumps(gltf.get("extensionsUsed", [])):
        problems.append("contains lights")
    if len(gltf.get("meshes", [])) != 1:
        problems.append(f"{len(gltf.get('meshes', []))} meshes, expected 1")
    mats = gltf.get("materials", [])
    if len(mats) != 1:
        problems.append(f"{len(mats)} materials, expected 1")
    else:
        tex = mats[0].get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if tex is None:
            problems.append("material has no base colour texture (palette atlas)")
        else:
            sidx = gltf["textures"][tex["index"]].get("sampler")
            sampler = gltf["samplers"][sidx] if sidx is not None and gltf.get("samplers") else {}
            if sampler.get("magFilter") != NEAREST:  # no sampler = implementation-defined (CR-9)
                problems.append("palette texture is not sampled NEAREST")
    tris = 0
    ymin, ymax = float("inf"), float("-inf")
    for prim in gltf["meshes"][0]["primitives"] if gltf.get("meshes") else []:
        if prim.get("mode", 4) != 4:
            problems.append("primitive is not TRIANGLES")
        tris += gltf["accessors"][prim["indices"]]["count"] // 3
        pos = gltf["accessors"][prim["attributes"]["POSITION"]]
        ymin, ymax = min(ymin, pos["min"][1]), max(ymax, pos["max"][1])
        if "TEXCOORD_0" not in prim["attributes"]:
            problems.append("no TEXCOORD_0")
            continue
        uv_acc = gltf["accessors"][prim["attributes"]["TEXCOORD_0"]]
        if uv_acc.get("normalized") or "sparse" in uv_acc or uv_acc.get("componentType") != 5126:
            problems.append("TEXCOORD_0 is not a plain float accessor")
            continue
        for u, v in accessor(gltf, binary, prim["attributes"]["TEXCOORD_0"]):
            # glTF stores v flipped (origin top-left): convert back to the Blender convention.
            if uv_inside_swatch(u, 1.0 - v) is None:
                problems.append(f"UV ({u:.4f}, {v:.4f}) outside a palette cell interior")
                break
    if tris != tris_expected:
        problems.append(f"{tris} triangles, manifest says {tris_expected}")
    if height_expected is not None and abs((ymax - ymin) - height_expected) > 0.002:
        problems.append(f"height {ymax - ymin:.4f} m (Y up) differs from manifest {height_expected:.4f}")
    return [f"{path.name}: {p}" for p in problems]


def main(argv: list[str]) -> int:
    dist = ROOT / (argv[argv.index("--dist") + 1] if "--dist" in argv else "dist")
    manifest = json.loads((dist / "manifest.json").read_text(encoding="utf-8"))
    problems: list[str] = []
    try:
        import jsonschema  # dev dependency (requirements-dev.txt)

        schema = json.loads((ROOT / "schema" / "asset-manifest.v1.json").read_text(encoding="utf-8"))
        jsonschema.validate(manifest, schema)
    except ImportError:
        print("warning: jsonschema not installed, schema not checked")
    except Exception as e:  # noqa: BLE001
        problems.append(f"manifest schema: {str(e).splitlines()[0]}")
    glbs = 0
    for e in manifest["assets"]:
        for rel, digest in e["files"].items():
            p = dist / rel
            if not p.exists():
                problems.append(f"{rel}: missing")
                continue
            if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
                problems.append(f"{rel}: SHA-256 differs from the manifest")
            if p.suffix == ".glb":
                lod = int(p.stem.rsplit("_LOD", 1)[1]) if "_LOD" in p.stem else 0
                height = e["bounds_m"][2] if lod == 0 else None
                problems += check_glb(p, e["tris"][lod], height)
                glbs += 1
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted((dist / "glb").glob("*.glb")):
            z.write(p, p.name)
    size_mb = len(buf.getvalue()) / 2**20
    if size_mb > 25:
        problems.append(f"glb pack is {size_mb:.1f} MB compressed (budget 25 MB)")
    if "--no-khronos" not in argv:
        r = subprocess.run(["node", str(ROOT / "tools" / "gltf-validate.mjs"), str(dist / "glb")], capture_output=True, text=True, check=False)
        print(r.stdout.strip())
        if r.returncode != 0:
            problems.append("Khronos gltf-validator: " + (r.stdout.strip().splitlines() or [r.stderr.strip()])[-1])
    for p in problems[:40]:
        print("FAIL", p)
    print(f"validate: {len(manifest['assets'])} variants, {glbs} glb files, pack {size_mb:.1f} MB zipped, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
