"""SIE_roof_eave — 2 m eave edge with timber rafter ends and a short tiled overhang."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    rafters: int = rng_field(4, 3, 5)


META = AssetMeta(id="SIE_roof_eave", kit="SIE", kind="module", size="module", tags=('village', 'module', 'roof'), collision="box", title="Roof eave")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    for i in range(ctx.detail(p.rafters, 2)):
        x = 0.25 + i * 1.5 / max(1, p.rafters - 1)
        slab(m, x - 0.06, 0.0, 0.0, x + 0.06, 0.8, 0.12, "wood_dark", f"rafter{i}")
    slab(m, 0.0, 0.0, 0.12, 2.0, 0.8, 0.16, "wood_mid", "board")
    for r in range(ctx.detail(3, 1)):
        slab(m, 0.0, r * 0.26, 0.16 + r * 0.04, 2.0, (r + 1) * 0.26 + 0.02, 0.24 + r * 0.04, {"side": "tile_dark", "top": ["tile_red", "tile_dark"][r % 2]}, f"tiles{r}")
    return m
