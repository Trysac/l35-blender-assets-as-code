# B1 — tk_assets, palette, validation

Objective: the library, palette and checks every generator relies on.
Branch: `main`
Delivery: merged to main
Runner: `node tools/task.mjs test`

## Specs
- S1 R5 §3 generator contract and determinism
- S2 R5 §2 palette atlas, units, pivots, grid
- S3 R5 §6 validation (geometry, UV, budgets, glTF, determinism)

## Tasks
| ID | Task | Specs | Route | Status | Commit |
|---|---|---|---|---|---|
| T1 | Pinned Blender 4.5 LTS in .tools | S1 | inline | done | 1857aa9 |
| T2 | PCG32 of R4, mesh builder, primitives | S1 | inline | done | 1857aa9 |
| T3 | Palette atlas and three palettes | S2 | inline | done | 1857aa9 |
| T4 | Checks, registry, Blender adapter, run.py | S1, S3 | inline | done | 1857aa9 |
| T5 | pytest suite, hashes in CPython and Blender, glb validator, Khronos validator | S3 | inline | done (226 tests, 98 %) | 5e23c05 |
