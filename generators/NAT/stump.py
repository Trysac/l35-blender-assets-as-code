"""NAT_stump — tree stump with roots."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    radius_m: float = rng_field(0.3, 0.2, 0.45)
    height_m: float = rng_field(0.45, 0.25, 0.7)
    roots: int = rng_field(4, 3, 5)


META = AssetMeta(id="NAT_stump", kit="NAT", kind="prop", size="small", tags=("wood", "nature"), collision="capsule", title="Stump")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    m.prism(p.radius_m, p.height_m, 7, {"side": "wood_bark", "top": "wood_light", "bottom": "wood_dark"}, top_scale=0.85, phase_deg=rng.uniform(0, 50), name="stump")
    for k in range(p.roots):
        a = 2 * math.pi * k / p.roots + rng.uniform(-0.3, 0.3)
        x, y = math.cos(a) * p.radius_m * 0.75, math.sin(a) * p.radius_m * 0.75
        cyl(m, (x, y, p.height_m * 0.3), (x * 1.7, y * 1.7, 0.0), p.radius_m * 0.26, 4, "wood_bark", r1=p.radius_m * 0.12, name=f"root{k}")
    ground_base(m)
    return m
