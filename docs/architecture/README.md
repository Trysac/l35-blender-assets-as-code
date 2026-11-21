# Architecture

```mermaid
flowchart TB
  subgraph pure[Pure Python - testable, hashed]
    rng[tk_assets.rng PCG32 of R4] --> gen[generators/*.py]
    shapes[tk_assets.mesh + shapes] --> gen
    gen --> mesh[Mesh LOD0..2]
    mesh --> checks[tk_assets.checks]
    layouts[layouts/*.json from L34 pgk] --> compose[tk_assets.compose]
  end
  subgraph blender[Blender 4.5 LTS headless]
    run[tools/run.py] --> export[glb · fbx + UCX · previews · manifest]
    cscene[tools/compose.py] --> scenes[scenes glb + json]
  end
  mesh --> run
  compose --> cscene
  export --> validate[tools/validate.py + gltf-validator]
  export --> release[tools/release.py zips]
  release --> godot[tools/godot_smoke.py Godot 4.7]
  export --> site[site/ gallery]
```

Hexagonal reading: generators and checks are the domain (pure functions of parameters and seed);
Blender, the engines and the gallery are adapters that consume the mesh or the exported files.
