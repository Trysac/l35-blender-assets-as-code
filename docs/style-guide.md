# Style guide (R5 §2)

![NAT kit](img/sheet-nat.webp)

## Look
- Stylised low poly, flat shading (one normal per face), silhouettes readable from an isometric
  camera at 20 m and on a phone screen. No realism, nothing medieval-parchment, nothing that
  copies a real place or an identifiable textile.
- Highland village (`SIE`): stylised adobe and stone walls on a stone plinth, timber bands,
  clay-tile roofs, blue shutters. Generic shapes, no replica of any real town.
- Nature (`NAT`): faceted conifers, a pale stylised eucalyptus, a twisted highland tree, dry grass
  tufts, mossy boulders.
- Camp (`CMP`): canvas tents, crates and barrels, log posts, a fire ring.

## Palette
- One atlas `palette/T_Palette_256.png`: 16 × 16 cells of 16 px, each a vertical gradient from
  `hex_top` (lit) to `hex_bottom`. 58 semantic swatches (`stone_light`, `wood_dark`, `leaf_mid`,
  `tile_red`, `water`…) and named ramps fill the rest. Alternative palettes: `autumn`, `night`.
- Each face samples **one** cell: top-facing faces at the light row, side faces at the middle,
  down-facing faces at the dark row, always 3 px inside the cell so nothing bleeds. Swap the atlas
  and the pack is recoloured.
- One material, one texture, no normal maps or PBR in v1.

## Units, axes, pivots, grid
- Metres; Z up in Blender, Y up in glTF (the exporter converts).
- **Props:** pivot at the centre of the ground contact, base exactly at z = 0.
- **Modules:** pivot at the min corner (x = y = z = 0). Along each axis the footprint is a whole
  number of **2 m** cells (±0.5 mm) or at most 1 m deep (elements that sit on a grid line: walls
  0.3 m, fences, pillars, balconies). One storey = **3 m**. Module names match Seedworks
  `building.floorplan` (`floor`, `wall`, `wall_window`, `door`, `corner`, `stairs`, `roof_*`).

## Names
`SM_<KIT>_<asset>_<variant>` for meshes, `_LOD0.._LOD2` per level, `UCX_SM_…_00` for collision.

## Budgets (triangles)
| Class | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| small prop | ≤ 300 | — | — |
| medium prop | ≤ 800 | ≤ 400 | ≤ 120 |
| large prop | ≤ 1 500 | ≤ 700 | ≤ 200 |
| module | ≤ 600 | ≤ 300 | — |

A LOD is published only when it removes at least 40 % of the triangles of the previous level.
The pack stays far below the ceilings (low poly by design): see `manifest.json`.
