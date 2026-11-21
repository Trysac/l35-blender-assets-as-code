"""Builds the three sample scenes in Blender (R5 §7): instances of the pack meshes placed from
L34 layouts, exported as dist/scenes/<name>.glb with a cover render and the placement JSON that
rebuilds the same scene in Godot, Unity and Unreal.

  blender -b --factory-startup --python-exit-code 1 -P tools/compose.py -- [town|forest|camp ...]
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import bpy  # noqa: E402  # type: ignore[import-not-found]

from tk_assets import Mesh  # noqa: E402
from tk_assets import blender as tb  # noqa: E402
from tk_assets.compose import SCENES, compose, scene_json  # noqa: E402
from tk_assets.palette import Palette  # noqa: E402
from tk_assets.registry import discover  # noqa: E402


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    names = argv or list(SCENES)
    pal = Palette.load(ROOT / "palette" / "default.json")
    atlas = ROOT / "palette" / "T_Palette_256.png"
    atlas.write_bytes(pal.atlas_png())
    assets = {a.id: a for a in discover()}
    out = ROOT / "dist" / "scenes"
    out.mkdir(parents=True, exist_ok=True)
    for name in names:
        placements = compose(name, ROOT / "layouts")
        tb.reset_scene()
        mat = tb.palette_material(atlas)
        cache: dict[tuple[str, str], bpy.types.Mesh] = {}
        objs = []
        bounds = Mesh()
        for k, p in enumerate(placements):
            key = (p.asset, p.variant)
            if key not in cache:
                a = assets[p.asset]
                m = a.build(a.variant(p.variant))
                obj = tb.to_object(m, f"SM_{p.asset}_{p.variant}", pal, mat)
                cache[key] = obj.data
                bpy.data.objects.remove(obj, do_unlink=True)
            o = bpy.data.objects.new(f"{p.asset}_{p.variant}.{k:03d}", cache[key])
            bpy.context.scene.collection.objects.link(o)
            o.location = (p.x, p.y, p.z)
            o.rotation_euler = (0.0, 0.0, math.radians(p.rot_z))
            objs.append(o)
            bounds.verts.extend([(p.x - 1, p.y - 1, p.z), (p.x + 1, p.y + 1, p.z + 2)])
        tb.export_glb(objs, out / f"{name}.glb")
        (out / f"{name}.scene.json").write_text(json.dumps(scene_json(name, placements), indent=1) + "\n", encoding="utf-8", newline="\n")
        cam = tb.setup_preview(1024)
        sc = bpy.context.scene
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        tb.frame_camera(cam, bounds, yaw_deg=35.0)
        cam.data.ortho_scale *= 1.0
        tb.render(out / f"{name}.png")
        tb.thumbnail(out / f"{name}.png", out / f"{name}.webp", 1280, 720)
        print(f"scene {name}: {len(placements)} placements, {len(cache)} distinct meshes")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # noqa: BLE001
        import traceback

        traceback.print_exc()
        sys.exit(1)
