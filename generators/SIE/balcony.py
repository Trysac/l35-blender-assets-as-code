"""SIE_balcony — 2 m timber balcony, 0.9 m deep, with brackets and a rail."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    balusters: int = rng_field(7, 5, 9)


META = AssetMeta(id="SIE_balcony", kit="SIE", kind="module", size="module", tags=('village', 'module'), collision="box", title="Balcony")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    z = 0.6
    for x in (0.25, 1.75):
        cyl(m, (x, 0.07, 0.0), (x, 0.8, z), 0.05, 4, "wood_dark", name=f"brace{x}")
    plank_row(m, 0.0, 2.0, 0.0, 0.9, z + 0.08, 0.08, ctx.detail(5, 2), ["wood_mid", "wood_light"])
    n = ctx.detail(p.balusters, 3)
    for i in range(n):
        x = 0.06 + i * 1.88 / (n - 1)
        slab(m, x - 0.03, 0.8, z + 0.08, x + 0.03, 0.86, z + 1.0, "wood_dark", f"baluster{i}")
    slab(m, 0.0, 0.78, z + 1.0, 2.0, 0.9, z + 1.08, "wood_mid", "rail")
    ground_base(m)
    return m
