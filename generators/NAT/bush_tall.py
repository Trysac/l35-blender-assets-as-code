"""NAT_bush_tall — upright shrub of stacked lobes."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(1.6, 1.0, 2.4)
    tiers: int = rng_field(3, 2, 4)


META = AssetMeta(id="NAT_bush_tall", kit="NAT", kind="prop", size="medium", tags=("bush", "nature"), collision="capsule", title="Tall shrub")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    tiers = ctx.detail(p.tiers, max(1, p.tiers - 1), 1)
    for t in range(tiers):
        r = p.height_m * 0.28 * (1.0 - t * 0.18)
        z = p.height_m * (0.2 + 0.6 * t / max(1, tiers))
        m.blob((r, r, r * 1.1), ["leaf_dark", "leaf_mid", "leaf_light"][t % 3], rng, Xf(at=(rng.jitter(0, 0.06), rng.jitter(0, 0.06), z - r * 0.5)), detail=ctx.detail(1, 0, 0), name=f"tier{t}")
    cyl(m, (0, 0, 0), (0, 0, p.height_m * 0.3), 0.05, 4, "wood_dark", name="stem")
    ground_base(m)
    return m
