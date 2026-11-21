"""NAT_rock_small — small faceted rock."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    size_m: float = rng_field(0.4, 0.2, 0.6)
    stone: int = rng_field(1, 0, 2, "0 light, 1 mid, 2 dark")


META = AssetMeta(id="NAT_rock_small", kit="NAT", kind="prop", size="small", tags=("rock", "nature"), collision="box", title="Small rock")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    sw = ["stone_light", "stone_mid", "stone_dark"][p.stone]
    m.blob((p.size_m, p.size_m * 0.8, p.size_m * 0.6), sw, rng, detail=0, jitter=0.18)
    ground_base(m)
    return m
