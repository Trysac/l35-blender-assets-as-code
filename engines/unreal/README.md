# Trysac Low-Poly Sampler — Unreal Engine 5

1. Extract the zip next to your project and enable the *Python Editor Script Plugin*.
2. Run `import_trysac_sampler.py` (Tools → Execute Python Script). It imports every FBX into
   `/Game/TrysacSampler/Models` with its LODs and the `UCX_` collision shipped inside the file
   (no auto-generated collision, Nanite off for low poly), and the palette atlas with nearest
   filtering.
3. Set `TRYSAC_SCENE=forest` (or `camp`) before running to spawn another sample scene; the
   placements come from `Scenes/*.scene.json`, the same as in Blender, Godot and Unity.
4. Create one material from `T_Palette_256` (Base Color, roughness 1) and assign it to the
   meshes, or use your own atlas: every face samples a 16 × 16 palette cell.

Status: written for UE 5.x but not yet run in a real Unreal project (verification pending on the
engine runner). Licence: models CC0, code MIT.
