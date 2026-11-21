"""CMP_firewood — stack of split logs."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    rows: int = rng_field(3, 2, 4)


META = AssetMeta(id="CMP_firewood", kit="CMP", kind="prop", size="medium", tags=('camp', 'prop'), collision="box", title="Firewood stack")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    sides = ctx.detail(6, 4)
    for r in range(ctx.detail(p.rows, 2)):
        n = p.rows + 1 - r
        for k in range(n):
            y = (k - (n - 1) / 2) * 0.2
            z = 0.09 + r * 0.16
            cyl(m, (-0.5 + rng.uniform(-0.05, 0.05), y, z), (0.5 + rng.uniform(-0.05, 0.05), y, z), 0.085, sides, {"side": "wood_bark", "top": "wood_light", "bottom": "wood_light"}, name=f"log{r}_{k}")
    ground_base(m)
    centre_base(m)
    return m
