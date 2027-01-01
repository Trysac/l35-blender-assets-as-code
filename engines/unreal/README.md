# Trysac Low-Poly Sampler — Unreal Engine 5

1. Extract the zip next to your project and enable the *Python Editor Script Plugin*.
2. Run `import_trysac_sampler.py` (Tools → Execute Python Script). It imports every FBX into
   `/Game/TrysacSampler/Models` with its LODs and the convex `UCX_` hull shipped inside the file
   as its only collision (Nanite off for low poly), and the palette atlas with nearest filtering.
   It can be run again over a previous import.
3. Set `TRYSAC_SCENE=forest` (or `camp`) before running to spawn another sample scene; the
   placements come from `Scenes/*.scene.json`, the same as in Blender, Godot and Unity.
4. The script creates `M_TrysacPalette` from `T_Palette_256` (Base Color, roughness 1) and
   assigns it to every mesh. To use your own atlas, keep its layout: every face samples a
   16 × 16 palette cell.

Status: verified on 2027-01-01 in Unreal Engine 5.8.4: 192 meshes with the right scale, axes,
LODs, collision and material, and the 205 placements of `town`. Licence: models CC0, code MIT.
