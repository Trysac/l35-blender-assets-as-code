"""NAT_log_fallen — fallen log with a broken branch stub."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    length_m: float = rng_field(2.4, 1.4, 3.5)
    radius_m: float = rng_field(0.22, 0.15, 0.35)


META = AssetMeta(id="NAT_log_fallen", kit="NAT", kind="prop", size="medium", tags=("wood", "nature"), collision="box", title="Fallen log")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    r = p.radius_m
    sides = ctx.detail(8, 5, 4)
    cyl(m, (-p.length_m / 2, 0.0, r), (p.length_m / 2, 0.0, r * 0.92), r, sides, {"side": "wood_bark", "top": "wood_light", "bottom": "wood_light"}, r1=r * 0.85, name="log", phase=22.5)
    if ctx.keep(1):
        x = rng.uniform(-0.2, 0.3) * p.length_m
        cyl(m, (x, 0.0, r * 1.6), (x + 0.15, rng.uniform(-0.2, 0.2), r * 2.6), r * 0.3, 4, {"side": "wood_bark", "top": "wood_light"}, r1=r * 0.18, name="stub")
    ground_base(m)
    return m
