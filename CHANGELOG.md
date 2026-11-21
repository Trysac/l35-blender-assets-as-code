# Changelog

## [1.0.0] — 2026-11-21
### Added
- `tk_assets` 1.0.0: PCG32 of R4 (same vectors as Seedworks), pure-Python low-poly mesh builder,
  primitives and shapes, palette atlas (default, autumn, night), generator contract, checks,
  sample-scene composition from L34 layouts.
- 64 assets / 192 variants: NAT (6 modules, 16 props), SIE (14 modules, 12 props), CMP
  (4 modules, 12 props), with LODs, UCX collision, previews and thumbnails.
- Pipeline: Blender 4.5 LTS headless build, glb/fbx export, `asset-manifest.v1`, validator with
  Khronos gltf-validator, release zips per engine, Godot 4.7 headless import test, determinism
  evaluation (two builds, identical bytes).
- Sample scenes: town, forest, camp (glb, Godot `.tscn`, placement JSON).
- Engine integrations: Godot package, Unity 6 URP editor importer, Unreal 5 Python import script.
- Gallery: filters, lazy `<model-viewer>`, variant explorer, scene covers.

### Changed after the independent reviews
- Lower LODs keep the LOD0 layout and pivot; every geometry check runs on every LOD, including
  per-shell volume, n-gon planarity and per-triangle area (docs/reviews/code.md).
- Release zips are packed from `HEAD`, refuse variants that failed their checks and are
  byte-identical when packed twice; `cli.py export` and `preview` commands; wrangler pinned.

### Public API (`tk_assets`)
`Mesh`, `Xf`, `Params`, `rng_field`, `AssetMeta`, `Context`, `Pcg32`; `tk_assets.shapes`;
`tk_assets.checks`; `tk_assets.registry.discover`; `tk_assets.compose`.
