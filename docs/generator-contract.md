# Generator contract (R5 §3)

Each asset is `generators/<KIT>/<asset>.py` plus `<asset>.variants.yaml`.

```python
from dataclasses import dataclass
from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, ground_base

@dataclass(frozen=True)
class P(Params):                      # ranges are validated on creation
    height_m: float = rng_field(6.0, 3.0, 9.0, "total height")

META = AssetMeta(id="NAT_tree_pine", kit="NAT", kind="prop", size="large",
                 tags=("tree",), collision="capsule", title="Pine")

def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)               # PCG32 stream of R4 for (seed, asset id)
    m = Mesh()
    ...
    ground_base(m)                    # props: base at z = 0
    return m
```

## Rules
1. **Deterministic:** same parameters + seed → same geometry hash (positions rounded to 0.1 mm,
   indices and swatches). Draws only from `ctx.rng(seed)` (PCG32 + SplitMix64 + FNV-1a of R4, the
   same as Seedworks); never `random`, time or global state.
2. **Pure Python geometry:** `build` returns a `tk_assets.Mesh`; it never imports `bpy`. Blender is
   only the exporter and renderer ([ADR-0002](adr/0002-pure-python-geometry.md)).
3. **LODs by detail, not by decimation:** `ctx.detail(lod0, lod1, lod2)` picks facet counts and
   `ctx.keep(n)` drops small parts at lower LODs; the layout stays the same because the stream
   is the same.
4. **Closed parts:** every primitive is watertight with outward normals unless created with
   `Mesh.quad` (open cards) and the asset declares `open_parts_ok`.
5. **Variants:** `<asset>.variants.yaml` lists the published variants `a`–`d` (seed and
   parameters). It is written in the JSON subset of YAML, so Blender's Python reads it without a
   YAML library ([ADR-0003](adr/0003-variants-json-yaml.md)).

## Building blocks
`Mesh.box`, `prism` (faceted cylinder, frustum or cone), `lathe`, `extrude`, `blob` (jittered
low-poly lump), `quad`; `shapes.cyl` (between two points), `block`, `slab` (corner coordinates),
`gable`, `wall_with_opening`, `lobes`, `plank_row`, `heightfield`, `ground_base`, `centre_base`.

## Checks (run on every variant by `make ci`)
No degenerate faces or loose vertices; closed parts watertight with outward normals; pivot rule;
modules on the 2 m grid; triangle budgets per LOD; every swatch exists in the palette; geometry
hash equal to `tests/hashes.json` both in CPython and inside Blender; exported glb: one mesh, one
material with the atlas sampled *nearest*, UVs inside a palette cell, triangle count and height
equal to the manifest; Khronos gltf-validator 0/0.
