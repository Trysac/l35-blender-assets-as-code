#!/usr/bin/env python3
"""Engine smoke test in a real Godot 4 (R5 §6): extracts the Godot release zip into a fresh
project, runs the headless import, then a GDScript that instantiates every sample scene and every
model, checks that meshes and the palette texture loaded, and reports counts. Fails on any
import error or on missing nodes.

  python tools/godot_smoke.py   (needs dist/release/*_godot.zip and .tools/godot)
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
GD = """extends SceneTree

func _init():
\tvar ok := true
\tvar models := 0
\tvar dir := DirAccess.open("res://TrysacSampler/Models")
\tfor f in dir.get_files():
\t\tif f.ends_with(".glb"):
\t\t\tvar ps: PackedScene = load("res://TrysacSampler/Models/" + f)
\t\t\tif ps == null:
\t\t\t\tprint("SMOKE FAIL model ", f)
\t\t\t\tok = false
\t\t\t\tcontinue
\t\t\tvar n := ps.instantiate()
\t\t\tvar meshes := n.find_children("*", "MeshInstance3D", true, false)
\t\t\tif meshes.is_empty():
\t\t\t\tprint("SMOKE FAIL no mesh in ", f)
\t\t\t\tok = false
\t\t\telse:
\t\t\t\tvar mat = meshes[0].mesh.surface_get_material(0)
\t\t\t\tif mat == null or mat.albedo_texture == null:
\t\t\t\t\tprint("SMOKE FAIL no palette texture in ", f)
\t\t\t\t\tok = false
\t\t\tmodels += 1
\t\t\tn.free()
\tfor s in ["town", "forest", "camp"]:
\t\tvar sc: PackedScene = load("res://TrysacSampler/Scenes/" + s + ".tscn")
\t\tif sc == null:
\t\t\tprint("SMOKE FAIL scene ", s)
\t\t\tok = false
\t\t\tcontinue
\t\tvar root := sc.instantiate()
\t\tvar inst := root.get_child_count()
\t\tvar meshes := root.find_children("*", "MeshInstance3D", true, false).size()
\t\tprint("SMOKE scene ", s, ": ", inst, " instances, ", meshes, " mesh instances")
\t\tif inst == 0 or meshes == 0:
\t\t\tok = false
\t\troot.free()
\tprint("SMOKE models ", models, " ok=", ok)
\tquit(0 if ok else 1)
"""


def main() -> int:
    godot_dir = ROOT / ".tools" / "godot"
    exe = next((p for p in godot_dir.glob("*_console.exe")), None) or shutil.which("godot")
    if not exe:
        print("godot not found: node tools/bootstrap.mjs godot")
        return 2
    from tk_assets import __version__  # noqa: PLC0415

    zips = [ROOT / "dist" / "release" / f"TrysacLowPolySampler_{__version__}_godot.zip"]  # CR-10
    if not zips[0].exists():
        print("no Godot release zip: run tools/release.py")
        return 2
    proj = ROOT / "dist" / "godot-smoke"
    shutil.rmtree(proj, ignore_errors=True)
    proj.mkdir(parents=True)
    (proj / "project.godot").write_text('config_version=5\n\n[application]\nconfig/name="TrysacSamplerSmoke"\n', encoding="utf-8")
    with zipfile.ZipFile(zips[-1]) as z:
        z.extractall(proj)
    (proj / "smoke.gd").write_text(GD, encoding="utf-8")
    env = {**os.environ, "GODOT_SILENCE_ROOT_WARNING": "1"}
    imp = subprocess.run([str(exe), "--headless", "--path", str(proj), "--import"], capture_output=True, text=True, env=env, timeout=900, check=False)
    log = imp.stdout + imp.stderr
    errors = [l for l in log.splitlines() if "ERROR" in l]
    run = subprocess.run(
        [str(exe), "--headless", "--path", str(proj), "--script", "res://smoke.gd"], capture_output=True, text=True, env=env, timeout=600, check=False
    )
    out = run.stdout + run.stderr
    for line in out.splitlines():
        if line.startswith("SMOKE") or "ERROR" in line:
            print(line)
    errors += [l for l in out.splitlines() if "ERROR" in l]
    for e in errors[:10]:
        print("import:", e)
    ok = run.returncode == 0 and not errors
    print(f"godot smoke: {'ok' if ok else 'FAILED'} ({len(errors)} errors)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
