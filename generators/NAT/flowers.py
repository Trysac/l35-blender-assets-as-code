"""NAT_flowers — a small patch of wild flowers."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import centre_base, cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    count: int = rng_field(7, 4, 10)
    spread_m: float = rng_field(0.35, 0.2, 0.5)


META = AssetMeta(id="NAT_flowers", kit="NAT", kind="prop", size="small", tags=("flowers", "nature"), collision="box", title="Wild flowers")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    colours = ["flower_red", "flower_yellow", "flower_purple", "flower_white"]
    for k in range(p.count):
        a = rng.uniform(0, 2 * math.pi)
        d = p.spread_m * math.sqrt(rng.uniform(0, 1))
        x, y = d * math.cos(a), d * math.sin(a)
        h = rng.uniform(0.18, 0.35)
        cyl(m, (x, y, 0.0), (x, y, h), 0.012, 3, "leaf_mid", name=f"stem{k}")
        c = rng.choice(colours)
        m.prism(0.05, 0.03, 5, {"side": c, "top": "flower_yellow" if c != "flower_yellow" else "white", "bottom": c}, Xf(at=(x, y, h)), phase_deg=rng.uniform(0, 72), name=f"head{k}")
    ground_base(m)
    centre_base(m)
    return m
