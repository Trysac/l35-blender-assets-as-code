"""SIE_well — round stone well with a timber frame and bucket."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    radius_m: float = rng_field(0.8, 0.6, 1.0)
    roof: int = rng_field(1, 0, 1)


META = AssetMeta(id="SIE_well", kit="SIE", kind="prop", size="large", tags=('village', 'prop'), collision="capsule", title="Well")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    r = p.radius_m
    sides = ctx.detail(10, 7, 6)
    m.lathe([(r, 0.0), (r, 0.8), (r * 0.82, 0.8), (r * 0.82, 0.7), (0.0, 0.7)], sides, ["stone_mid", "stone_light", "stone_light", "water_deep"], name="ring")
    for x in (-r * 0.9, r * 0.9):
        block(m, (x, 0.0, 1.0), (0.12, 0.12, 2.0 if p.roof else 1.6), "wood_dark", name=f"post{x}")
    cyl(m, (-r * 0.95, 0.0, 1.45), (r * 0.95, 0.0, 1.45), 0.06, 5, "wood_mid", name="axle")
    m.prism(0.12, 0.2, 6, "wood_mid", Xf(at=(0.0, 0.0, 0.95)), top_scale=1.15, name="bucket")
    cyl(m, (0.0, 0.0, 1.15), (0.0, 0.0, 1.42), 0.006, 3, "rope", name="rope")
    if p.roof and ctx.keep(1):
        gable(m, r * 2.4, 0.9, 0.5, {"side": "tile_red", "front": "wood_dark", "back": "wood_dark"}, Xf(at=(0.0, 0.0, 2.0)))
    ground_base(m)
    centre_base(m)
    return m
