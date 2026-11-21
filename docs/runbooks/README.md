# Runbooks

## pytest says "geometry changed"
A generator, a primitive or the palette changed a mesh. Look at the preview
(`python tools/cli.py build <ID>`); if intended, `python tools/cli.py hashes` and commit the file.

## A variant fails a check
`python tools/cli.py check` prints the problem: watertight/inward (primitive winding), pivot
(`ground_base`/`centre_base`), grid (module footprint), budget (reduce facets with `ctx.detail`).

## Khronos validator reports issues
Run `node tools/gltf-validate.mjs dist/glb` and read the codes; most come from the exporter options
in `tk_assets/blender.py`.

## Godot import test fails
Open `dist/godot-smoke/` in Godot 4 to see the errors; re-run `make release` before retrying.
