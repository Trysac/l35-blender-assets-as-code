"""NAT_bush_round — round leafy bush."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import centre_base, cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    radius_m: float = rng_field(0.7, 0.4, 1.1)
    lobes: int = rng_field(4, 3, 6)


META = AssetMeta(id="NAT_bush_round", kit="NAT", kind="prop", size="medium", tags=("bush", "nature"), collision="capsule", title="Round bush")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    lobes(m, rng, (0.0, 0.0, p.radius_m * 0.9), p.radius_m, ctx.detail(p.lobes, max(2, p.lobes - 2), 1), ["leaf_mid", "leaf_dark", "leaf_light"], detail=ctx.detail(1, 0, 0), squash=0.75)
    ground_base(m)
    centre_base(m)
    return m
