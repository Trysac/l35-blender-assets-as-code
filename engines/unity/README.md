# Trysac Low-Poly Sampler — Unity 6 (URP)

1. Copy `TrysacSampler/` into `Assets/` (the folder must be `Assets/TrysacSampler`).
2. `Editor/TrysacSamplerImporter.cs` configures the FBX on import: metres, no cameras/lights,
   `UCX_*` collision → convex MeshCollider, one shared URP material with the palette atlas
   (point filtering). Unity builds the LOD Group from the `_LOD0.._LOD2` mesh names.
3. **Trysac → Build Sampler Prefabs** saves one prefab per variant in `Prefabs/`.
4. **Trysac → Build Sample Scene From JSON...** rebuilds `town`, `forest` or `camp` from
   `Scenes/*.scene.json` (the same placements as the Blender and Godot scenes).

Status: verified on 2027-01-01 in Unity 6000.3.27f1 with URP: 192 models with the right scale,
axes, LODs and collider, and the 205 placements of `town`. Without a render pipeline the
material falls back to the built-in `Standard` shader. Licence: models CC0, code MIT.
