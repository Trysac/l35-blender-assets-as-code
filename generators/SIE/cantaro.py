"""SIE_cantaro — large clay water jug (lathe)."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(0.6, 0.4, 0.8)
    glaze: int = rng_field(0, 0, 1)


META = AssetMeta(id="SIE_cantaro", kit="SIE", kind="prop", size="small", tags=('village', 'prop'), collision="box", title="Clay jug")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    h = p.height_m
    sw = "terracotta" if p.glaze == 0 else "ceramic_cream"
    prof = [(0.1 * h, 0.0), (0.28 * h, 0.12 * h), (0.36 * h, 0.4 * h), (0.3 * h, 0.66 * h), (0.12 * h, 0.82 * h), (0.11 * h, 0.95 * h), (0.15 * h, 1.0 * h), (0.0, 0.97 * h)]
    m.lathe(prof, 9, [sw, sw, sw, sw, sw, sw, "soil_dark"], name="body")
    if ctx.keep(0):
        cyl(m, (0.28 * h, 0.0, 0.62 * h), (0.36 * h, 0.0, 0.42 * h), 0.03 * h, 4, sw, name="handle")
    ground_base(m)
    centre_base(m)
    return m
