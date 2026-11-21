"""SIE_basket — woven straw basket, optionally full of bread."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    radius_m: float = rng_field(0.25, 0.15, 0.35)
    full: int = rng_field(1, 0, 1)


META = AssetMeta(id="SIE_basket", kit="SIE", kind="prop", size="small", tags=('village', 'prop'), collision="box", title="Basket")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    r = p.radius_m
    m.lathe([(r * 0.7, 0.0), (r, r * 0.6), (r * 1.05, r * 0.65), (r * 0.9, r * 0.65), (r * 0.6, r * 0.12), (0.0, r * 0.12)], 8, ["straw", "straw", "straw", "straw", "straw"], name="basket")
    if p.full:
        for k in range(3):
            a = 2 * math.pi * k / 3 + rng.uniform(-0.2, 0.2)
            m.blob((r * 0.35, r * 0.25, r * 0.18), "food_bread", rng, Xf(at=(r * 0.4 * math.cos(a), r * 0.4 * math.sin(a), r * 0.45)), detail=0, name=f"bread{k}")
    ground_base(m)
    centre_base(m)
    return m
