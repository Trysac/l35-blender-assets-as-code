# Recipe for agents: add a module (example: `SIE_wall_arch`)

Same as [add-prop](add-prop.md), with the grid rules:

1. **Local frame:** pivot at the min corner; a wall runs along +X from 0 to 2 m with its thickness
   towards +Y (0 to 0.3 m) and its base at z = 0; one storey is 3 m. Use `shapes.slab(m, x0, y0,
   z0, x1, y1, z1, ...)` (corner coordinates) and `wall_with_opening`.
2. **Footprint:** each axis is a multiple of 2 m (±0.5 mm) or at most 1 m. *Check:*
   `python tools/cli.py check` reports `grid` problems otherwise.
3. **LOD1:** modules publish LOD0 and LOD1 (≤ 300 triangles, ≥ 40 % fewer); reduce plank, tile
   or stone counts with `ctx.detail(...)`.
4. **Fit test:** add the module to a scene in `tk_assets/compose.py` (e.g. map a Seedworks
   floorplan module to it) and run `make build`; open `dist/scenes/town.png` and check that it
   meets its neighbours without gaps.
5. `python tools/cli.py hashes`, `make ci`, style review.
