"""Trysac Low-Poly Sampler - Unreal Engine 5 editor import (Python Editor Script Plugin).

Run from the UE editor (Tools > Execute Python Script) with the zip extracted next to the project:
  - imports Models/*.fbx into /Game/TrysacSampler/Models (metres -> UE cm, Nanite off), rebuilds
    the LOD chain of the files that carry one, and keeps the UCX_ hull shipped in each file;
  - imports Textures/T_Palette_256.png with nearest filtering and no mipmaps, creates
    Materials/M_TrysacPalette from it and assigns it to every mesh slot;
  - spawns a sample scene from Scenes/<TRYSAC_SCENE>.scene.json, "town" by default
    (Blender Z-up metres (x, y, z) -> UE Z-up centimetres (x, -y, z), yaw = -rot_z).

Why LODs are rebuilt here: the files name their nodes <mesh>_LOD0, <mesh>_LOD1 and
UCX_<mesh>_00. Unreal expects an FBX LOD group and UCX_<mesh>_LOD0_00, so a combined import
merges both levels and the hull into one render mesh.
"""

import json
import os

import unreal  # type: ignore[import-not-found]

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = "/Game/TrysacSampler"
PARTS = DEST + "/_ImportParts"
MATERIAL = DEST + "/Materials/M_TrysacPalette"
PALETTE = DEST + "/Textures/T_Palette_256"


def _model_task(name, destination):
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_materials = False
    opts.import_textures = False
    opts.import_as_skeletal = False
    sm = opts.static_mesh_import_data
    sm.combine_meshes = False
    # Unreal 5.8 (Interchange) drops the UCX_ hulls of the file too when this is False.
    sm.auto_generate_collision = True
    sm.build_nanite = False
    task = unreal.AssetImportTask()
    task.filename = os.path.join(HERE, "Models", name + ".fbx")
    task.destination_path = destination
    task.automated = True
    task.replace_existing = True
    task.options = opts
    return task


def _run(tasks):
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)


def import_palette():
    """Import the atlas and return the material that samples it."""
    tex = unreal.AssetImportTask()
    tex.filename = os.path.join(HERE, "Textures", "T_Palette_256.png")
    tex.destination_path = DEST + "/Textures"
    tex.automated = True
    tex.replace_existing = True
    _run([tex])
    texture = unreal.load_asset(PALETTE)
    if texture is None:
        raise RuntimeError("the palette texture was not imported")
    texture.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
    texture.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)

    if unreal.EditorAssetLibrary.does_asset_exist(MATERIAL):
        return unreal.load_asset(MATERIAL)
    folder, name = MATERIAL.rsplit("/", 1)
    material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name, folder, unreal.Material, unreal.MaterialFactoryNew()
    )
    lib = unreal.MaterialEditingLibrary
    sample = lib.create_material_expression(
        material, unreal.MaterialExpressionTextureSample, -400, 0
    )
    sample.set_editor_property("texture", texture)
    rough = lib.create_material_expression(material, unreal.MaterialExpressionConstant, -400, 300)
    rough.set_editor_property("r", 1.0)
    lib.connect_material_property(sample, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(material)
    return material


def _assemble(name, levels, material):
    """Build <name> with its LOD chain and hull from the separately imported parts."""
    assets = unreal.EditorAssetLibrary
    parts = [unreal.load_asset(f"{PARTS}/{name}_LOD{i}") for i in range(levels)]
    hull = unreal.load_asset(f"{PARTS}/UCX_{name}_00")
    if None in parts or hull is None:
        unreal.log_warning(f"{name}: LOD or collision part missing, model not imported")
        return
    for part in parts:  # same material as the target: a second import then adds no slot
        part.set_material(0, material)
    target = f"{DEST}/Models/{name}"
    if assets.does_asset_exist(target):
        mesh = unreal.load_asset(target)  # keep the asset, so existing levels stay linked
    else:
        mesh = assets.duplicate_asset(f"{PARTS}/{name}_LOD0", target)
    meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for level, part in enumerate(parts):
        if meshes.set_lod_from_static_mesh(mesh, level, part, 0, True) != level:
            unreal.log_warning(f"{name}: LOD{level} could not be set")
    body = mesh.get_editor_property("body_setup")
    body.set_editor_property("agg_geom", _hull_geometry(meshes, hull))


def _hull_geometry(meshes, hull):
    meshes.set_convex_decomposition_collisions(hull, 1, 32, 100000)
    return hull.get_editor_property("body_setup").get_editor_property("agg_geom")


def import_models(material):
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as fh:
        levels = {a["id"]: len(a["tris"]) for a in json.load(fh)["assets"]}
    names = sorted(f[:-4] for f in os.listdir(os.path.join(HERE, "Models")) if f.endswith(".fbx"))
    with_lods = [n for n in names if levels.get(n, 1) > 1]
    _run(
        [
            _model_task(n, PARTS if levels.get(n, 1) > 1 else DEST + "/Models")
            for n in names
        ]
    )
    for name in with_lods:
        _assemble(name, levels[name], material)
    unreal.EditorAssetLibrary.delete_directory(PARTS)
    for name in names:
        mesh = unreal.load_asset(f"{DEST}/Models/{name}")
        if mesh is None:
            unreal.log_warning(f"{name}: not imported")
            continue
        for slot in range(len(mesh.get_editor_property("static_materials"))):
            mesh.set_material(slot, material)


def spawn_scene(name):
    with open(os.path.join(HERE, "Scenes", f"{name}.scene.json"), encoding="utf-8") as fh:
        doc = json.load(fh)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for p in doc["placements"]:
        mesh_name = f"SM_{p['asset']}_{p['variant']}"
        mesh = unreal.load_asset(f"{DEST}/Models/{mesh_name}")
        if mesh is None:
            unreal.log_warning(f"{name}: {mesh_name} is missing, placement skipped")
            continue
        loc = unreal.Vector(p["x"] * 100.0, -p["y"] * 100.0, p["z"] * 100.0)
        rot = unreal.Rotator(0.0, 0.0, -float(p["rot_z"]))
        actors.spawn_actor_from_object(mesh, loc, rot)


if __name__ == "__main__":
    import_models(import_palette())
    unreal.EditorAssetLibrary.save_directory(DEST)
    spawn_scene(os.environ.get("TRYSAC_SCENE", "town"))
