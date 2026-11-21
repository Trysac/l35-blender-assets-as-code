"""NAT_rock_large — large mossy boulder cluster."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import centre_base, cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    size_m: float = rng_field(1.8, 1.2, 2.6)
    moss: int = rng_field(1, 0, 1)


META = AssetMeta(id="NAT_rock_large", kit="NAT", kind="prop", size="large", tags=("rock", "nature"), collision="capsule", title="Large rock")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    d = ctx.detail(2, 1, 0)
    m.blob((p.size_m, p.size_m * 0.8, p.size_m * 0.7), "stone_mid", rng, detail=d, jitter=0.14, name="main")
    m.blob((p.size_m * 0.6, p.size_m * 0.5, p.size_m * 0.5), "stone_dark", rng, Xf(at=(-p.size_m * 0.8, p.size_m * 0.3, 0.0)), detail=ctx.detail(1, 0, 0), name="b")
    if ctx.keep(1):
        m.blob((p.size_m * 0.35, p.size_m * 0.3, p.size_m * 0.25), "stone_light", rng, Xf(at=(p.size_m * 0.9, -p.size_m * 0.5, 0.0)), detail=0, name="c")
    if p.moss and ctx.keep(1):
        m.blob((p.size_m * 0.55, p.size_m * 0.45, p.size_m * 0.12), "moss", rng, Xf(at=(0.0, 0.0, p.size_m * 1.18)), detail=0, jitter=0.1, name="moss")
    ground_base(m)
    centre_base(m)
    return m
