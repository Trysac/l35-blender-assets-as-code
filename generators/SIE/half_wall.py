"""SIE_half_wall — 2 m low adobe wall (1.2 m) with a stone cap."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(1.2, 0.8, 1.5)


META = AssetMeta(id="SIE_half_wall", kit="SIE", kind="module", size="module", tags=('village', 'module'), collision="box", title="Half wall")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    slab(m, 0.0, 0.0, 0.0, 2.0, 0.3, 0.3, "stone_mid", "plinth")
    slab(m, 0.0, 0.0, 0.3, 2.0, 0.3, p.height_m - 0.1, {"side": "adobe_mid", "top": "adobe_dark"}, "body")
    n = ctx.detail(4, 1)
    for i in range(n):
        slab(m, i * 2.0 / n, 0.0, p.height_m - 0.1, (i + 1) * 2.0 / n - (0.02 if i < n - 1 else 0.0), 0.3, p.height_m - rng.uniform(0.0, 0.02), "stone_light", f"cap{i}")
    return m
