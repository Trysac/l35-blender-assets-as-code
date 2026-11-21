"""SIE_roof_ridge — 2 m ridge cap: two short slopes meeting at the top."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    rise: float = rng_field(0.5, 0.4, 0.6)


META = AssetMeta(id="SIE_roof_ridge", kit="SIE", kind="module", size="module", tags=('village', 'module', 'roof'), collision="box", title="Roof ridge")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    slab(m, 0.0, 0.0, 0.0, 2.0, 2.0, 0.05, "tile_dark", "base")
    gable(m, 2.0, 2.0, p.rise, {"side": "tile_red", "front": "tile_dark", "back": "tile_dark"}, Xf(at=(1.0, 1.0, 0.05), rot=(0.0, 0.0, 90.0)))
    if ctx.keep(0):
        for i in range(4):
            cyl(m, (i * 0.5 + 0.02, 1.0, 0.05 + p.rise), (i * 0.5 + 0.48, 1.0, 0.05 + p.rise), 0.07, 5, "tile_red", name=f"cap{i}")
    return m
