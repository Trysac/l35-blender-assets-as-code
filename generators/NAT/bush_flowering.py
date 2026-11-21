"""NAT_bush_flowering — bush dotted with flowers."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import centre_base, cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    radius_m: float = rng_field(0.6, 0.4, 0.9)
    flowers: int = rng_field(9, 4, 14)
    colour: int = rng_field(0, 0, 2, "0 red, 1 yellow, 2 purple")


META = AssetMeta(id="NAT_bush_flowering", kit="NAT", kind="prop", size="medium", tags=("bush", "flowers", "nature"), collision="capsule", title="Flowering bush")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    lobes(m, rng, (0.0, 0.0, p.radius_m * 0.85), p.radius_m, ctx.detail(4, 2, 1), ["leaf_mid", "leaf_dark"], detail=ctx.detail(1, 0, 0), squash=0.7)
    colour = ["flower_red", "flower_yellow", "flower_purple"][p.colour]
    n = ctx.detail(p.flowers, p.flowers // 2, 0)
    for k in range(p.flowers):
        a = rng.uniform(0, 2 * math.pi)
        el = rng.uniform(0.2, 1.2)
        r = p.radius_m * 0.95
        if k >= n:
            continue
        c = (r * math.cos(a) * math.cos(el), r * math.sin(a) * math.cos(el), p.radius_m * 0.85 + r * 0.7 * math.sin(el))
        m.prism(0.07, 0.04, 5, {"side": colour, "top": "flower_yellow" if p.colour != 1 else "white", "bottom": colour}, Xf(at=c, rot=(0, math.degrees(math.pi / 2 - el), math.degrees(a))), name=f"flower{k}")
    ground_base(m)
    centre_base(m)
    return m
