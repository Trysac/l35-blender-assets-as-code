"""Trysac Low-Poly Sampler — Unreal Engine 5 editor import (Python Editor Script Plugin).

Run from the UE editor (Tools > Execute Python Script) with the zip extracted next to the project:
  - imports Models/*.fbx into /Game/TrysacSampler/Models (combine meshes, import LODs, use UCX_
    collision, no auto-generated collision, Nanite off for low poly, metres -> UE cm);
  - imports Textures/T_Palette_256.png with nearest filtering and no mipmaps;
  - optionally spawns a sample scene from Scenes/<name>.scene.json
    (Blender Z-up metres (x, y, z) -> UE Z-up centimetres (x, -y, z), yaw = -rot_z).
NOTE: written for UE 5.x; not yet verified in a real Unreal project (needs-miguel).
"""

import json
import os

import unreal  # type: ignore[import-not-found]

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = "/Game/TrysacSampler"


def import_models():
    tasks = []
    for f in sorted(os.listdir(os.path.join(HERE, "Models"))):
        if not f.lower().endswith(".fbx"):
            continue
        opts = unreal.FbxImportUI()
        opts.import_mesh = True
        opts.import_materials = False
        opts.import_textures = False
        opts.import_as_skeletal = False
        sm = opts.static_mesh_import_data
        sm.combine_meshes = True
        sm.auto_generate_collision = False
        sm.import_mesh_lo_ds = True
        sm.build_nanite = False
        task = unreal.AssetImportTask()
        task.filename = os.path.join(HERE, "Models", f)
        task.destination_path = DEST + "/Models"
        task.automated = True
        task.replace_existing = True
        task.options = opts
        tasks.append(task)
    tex = unreal.AssetImportTask()
    tex.filename = os.path.join(HERE, "Textures", "T_Palette_256.png")
    tex.destination_path = DEST + "/Textures"
    tex.automated = True
    tex.replace_existing = True
    tasks.append(tex)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    t = unreal.load_asset(DEST + "/Textures/T_Palette_256")
    if t:
        t.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
        t.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)


def spawn_scene(name):
    with open(os.path.join(HERE, "Scenes", f"{name}.scene.json"), encoding="utf-8") as fh:
        doc = json.load(fh)
    for p in doc["placements"]:
        mesh = unreal.load_asset(f"{DEST}/Models/SM_{p['asset']}_{p['variant']}")
        if mesh is None:
            continue
        loc = unreal.Vector(p["x"] * 100.0, -p["y"] * 100.0, p["z"] * 100.0)
        rot = unreal.Rotator(0.0, 0.0, -float(p["rot_z"]))
        unreal.EditorLevelLibrary.spawn_actor_from_object(mesh, loc, rot)


if __name__ == "__main__":
    import_models()
    spawn_scene(os.environ.get("TRYSAC_SCENE", "town"))
