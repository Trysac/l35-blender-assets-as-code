# User guide

## 1. What it is
A free low-poly asset pack (64 assets, 192 variants) where every asset is a Python script for
Blender, plus the pipeline that builds, validates and exports it for Godot, Unity and Unreal.

## 2. Who it is for
Indie developers and jam participants, technical artists, buyers of the Trysac Kits.

## 3. Download
Zips per engine from the release (`TrysacLowPolySampler_1.0.0_{godot,unity,unreal,source}.zip`),
or build them: `make release` → `dist/release/`.

## 4. Godot 4
Copy `TrysacSampler/` into `res://`, open `Scenes/town.tscn`. Verified automatically with Godot 4.7.2.

## 5. Unity 6 (URP)
Copy into `Assets/`; the editor importer configures collisions, LODs and the palette material;
*Trysac → Build Sampler Prefabs*; *Trysac → Build Sample Scene From JSON...*.

## 6. Unreal 5
Run `import_trysac_sampler.py` from the editor; it imports FBX with LODs and UCX collision.

## 7. Grid and pivots
Modules snap to a 2 m grid, 3 m per storey, pivot at the corner; props have their pivot at the base.

## 8. Recolouring
Replace `T_Palette_256.png` (or regenerate it from `palette/autumn.json` / `night.json` with the
source zip) and the whole pack changes colour.

## 9. Making variants
`generators/<KIT>/<asset>.variants.yaml` lists seeds and parameters; add one and run
`python tools/cli.py build <ASSET_ID>`.

## 10. Adding assets
`docs/recipes/add-prop.md`, `docs/recipes/add-module.md`.

## 11. Sample scenes
`dist/scenes/{town,forest,camp}.glb` and `.scene.json`; they come from Seedworks layouts in
`layouts/`.

## 12. Troubleshooting
| Symptom | Cause | Fix |
|---|---|---|
| `Blender not found` | not installed | `node tools/bootstrap.mjs blender` or set `BLENDER` |
| `geometry changed` in pytest | a generator changed | review the preview, then `python tools/cli.py hashes` |
| A colour looks wrong in an engine | texture filtered or compressed | point/nearest filtering, no compression, no mipmaps |
