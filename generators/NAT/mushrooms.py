"""NAT_mushrooms — a cluster of toadstools."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    count: int = rng_field(3, 1, 5)
    scale: float = rng_field(1.0, 0.6, 1.6)


META = AssetMeta(id="NAT_mushrooms", kit="NAT", kind="prop", size="small", tags=("mushroom", "nature"), collision="box", title="Mushrooms")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    for k in range(p.count):
        a = 2 * math.pi * k / p.count + rng.uniform(-0.4, 0.4)
        d = 0.0 if k == 0 else 0.09 * p.scale
        x, y = d * math.cos(a), d * math.sin(a)
        h = p.scale * rng.uniform(0.08, 0.16) * (1.3 if k == 0 else 1.0)
        r = h * 0.75
        m.prism(r * 0.25, h, 5, "mushroom_stem", Xf(at=(x, y, 0.0)), top_scale=0.8, name=f"stem{k}")
        m.lathe([(r * 0.3, h * 0.95), (r, h * 1.02), (r * 0.7, h * 1.35), (0.0, h * 1.5)], 6, "mushroom_cap", Xf(at=(x, y, 0.0)), name=f"cap{k}")
    ground_base(m)
    return m
