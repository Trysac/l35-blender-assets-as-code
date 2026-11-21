# Trysac Low-Poly Sampler (l35-blender-assets-as-code) — AGENTS.md (same as CLAUDE.md)

Tracking: follow seguimiento-v2 (Trysac/00c-mirador/standard/seguimiento-v2.md).
Keep mirador.yaml, STATE.md and odd/tasks/*.md in that exact shape; update them in the same
commit that changes the state. Anything that needs Miguel is `needs-miguel`, never a note
inside `done`. No secrets or client data in these files.

## What this is
A low-poly asset pack where every asset is a Python script: `generators/<KIT>/<asset>.py` builds a
pure-Python `tk_assets.Mesh`; Blender 4.5 LTS (headless, `.tools/blender`) converts, exports glb/fbx
and renders previews. 64 assets, 192 variants, 3 sample scenes from Seedworks (L34) layouts.

## Golden rules
1. Generators draw only from `ctx.rng(seed)`; never `random`, time or `bpy`.
2. Any geometry change updates `tests/hashes.json` explicitly (`python tools/cli.py hashes`).
3. Props: base at z = 0, pivot at the centre of the ground contact. Modules: corner pivot, 2 m grid.
4. Use palette swatch names from `palette/default.json`; one material for the whole pack.
5. Blender, exports and renders run in series; tests with at most 2 workers; nothing left running.
6. Commits: conventional, English, no co-author or session lines. Repository stays private.
7. Edit source files with the editor tool, not through shell heredocs (they corrupt quotes).

## Commands (`make X` == `node tools/task.mjs X`)
`setup` · `doctor` · `lint` · `test` · `build` · `validate` · `godot` · `release` · `ci` (pre-push)
· `e2e` · `eval` · `report` · `deploy`. One asset: `python tools/cli.py build NAT_tree_pine --variant b`.

## Map
`tk_assets/` library · `generators/` 64 assets · `palette/` atlas and palettes · `layouts/` L34
results · `tools/` pipeline · `engines/` Godot/Unity/Unreal · `site/` gallery · `tests/` pytest ·
`schema/` manifest schema · `devlog/` how it was built · `docs/` everything else, recipes in
`docs/recipes/`.
