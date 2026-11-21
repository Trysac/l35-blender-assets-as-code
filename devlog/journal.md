# Trysac Low-Poly Sampler (L35) — development journal

## 2026-11-21
- 00:58 Repository created private (Miguel: every portfolio repo stays private; visibility is a
  `needs-miguel` item). Repo-local git identity set before the first commit.
- 01:00 Blender 4.5.16 LTS portable (official zip, SHA-256 from blender.org) in `.tools/`;
  headless Workbench render and glTF export checked in 13 s.
- 01:05 Key design decision ([ADR-0002](../docs/adr/0002-pure-python-geometry.md)): generators
  build geometry in **pure Python** (`tk_assets.mesh`), so it is deterministic, hashable and
  testable with pytest outside Blender; Blender only converts, exports and renders. LODs are
  regenerated with fewer facets instead of `Decimate`, because collapsing edges would blend UVs
  across palette cells.
- 01:10–01:20 NAT (22), SIE (26) and CMP (16) kits: 64 assets, 192 variants. The watertight
  check found a winding bug in `extrude` before any export (E003).
- 01:22 pytest suite (98 % of `tk_assets`), `tests/hashes.json`, glb validator, Khronos
  gltf-validator: 286 files, 0 errors, 0 warnings, 0 infos. Hashes computed inside Blender's
  Python 3.11 equal the ones from CPython 3.14.
- 01:27 Sample scenes composed from three Seedworks (L34) layouts: town (`building.floorplan`),
  forest (`cave.cellular`), camp (`path.td_route`), with a scene JSON that rebuilds them in any
  engine.
- 01:31 Real engine check: Godot 4.7.2 (official zip, SHA-512) imports the Godot package headless,
  192 models and 3 scenes, 0 errors. Unity and Unreal importers written, not yet run.
- 01:35 Gallery (Vite + `<model-viewer>` loaded on demand), Playwright + axe green in light and dark.
