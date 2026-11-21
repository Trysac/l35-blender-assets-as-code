"""NAT_rock_medium — two-piece faceted boulder."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import centre_base, cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    size_m: float = rng_field(0.9, 0.6, 1.3)


META = AssetMeta(id="NAT_rock_medium", kit="NAT", kind="prop", size="medium", tags=("rock", "nature"), collision="capsule", title="Medium rock")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    d = ctx.detail(1, 0, 0)
    m.blob((p.size_m, p.size_m * 0.85, p.size_m * 0.75), "stone_mid", rng, detail=d, jitter=0.16, name="main")
    if ctx.keep(1):
        m.blob((p.size_m * 0.45, p.size_m * 0.4, p.size_m * 0.35), "stone_light", rng, Xf(at=(p.size_m * 0.75, p.size_m * 0.2, 0.0)), detail=0, name="side")
    ground_base(m)
    centre_base(m)
    return m
