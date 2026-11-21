# Trysac Low-Poly Sampler — Unity 6 (URP)

1. Copy `TrysacSampler/` into `Assets/` (the folder must be `Assets/TrysacSampler`).
2. `Editor/TrysacSamplerImporter.cs` configures the FBX on import: metres, no cameras/lights,
   `UCX_*` collision → convex MeshCollider, one shared URP material with the palette atlas
   (point filtering). Unity builds the LOD Group from the `_LOD0.._LOD2` mesh names.
3. **Trysac → Build Sampler Prefabs** saves one prefab per variant in `Prefabs/`.
4. **Trysac → Build Sample Scene From JSON...** rebuilds `town`, `forest` or `camp` from
   `Scenes/*.scene.json` (the same placements as the Blender and Godot scenes).

Status: the importer is written for Unity 6 URP but has not been run in a real Unity project
yet (verification pending on the engine runner). Licence: models CC0, code MIT.
