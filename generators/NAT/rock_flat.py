"""NAT_rock_flat — flat slab rock, good for paths and seats."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import centre_base, cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    size_m: float = rng_field(1.1, 0.7, 1.6)


META = AssetMeta(id="NAT_rock_flat", kit="NAT", kind="prop", size="medium", tags=("rock", "nature"), collision="capsule", title="Flat rock")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    m.blob((p.size_m, p.size_m * 0.7, p.size_m * 0.22), "stone_light", rng, detail=ctx.detail(1, 0, 0), jitter=0.12, name="slab")
    if ctx.keep(0):
        m.blob((p.size_m * 0.35, p.size_m * 0.3, p.size_m * 0.12), "stone_mid", rng, Xf(at=(p.size_m * 0.8, -p.size_m * 0.4, 0.0)), detail=0, name="chip")
    ground_base(m)
    centre_base(m)
    return m
