"""SIE_bench — timber bench on two stone blocks."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    length_m: float = rng_field(1.6, 1.0, 2.2)


META = AssetMeta(id="SIE_bench", kit="SIE", kind="prop", size="medium", tags=('village', 'prop'), collision="box", title="Bench")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    for x in (-p.length_m * 0.35, p.length_m * 0.35):
        block(m, (x, 0.0, 0.2), (0.3, 0.38, 0.4), "stone_light", rot_z=rng.uniform(-4, 4), name=f"leg{x}")
    block(m, (0.0, 0.0, 0.45), (p.length_m, 0.42, 0.1), {"side": "wood_dark", "top": "wood_mid"}, name="seat")
    if ctx.keep(1):
        block(m, (0.0, 0.18, 0.75), (p.length_m, 0.06, 0.3), "wood_mid", name="back")
        for x in (-p.length_m * 0.4, p.length_m * 0.4):
            block(m, (x, 0.18, 0.6), (0.06, 0.06, 0.3), "wood_dark", name=f"bp{x}")
    ground_base(m)
    centre_base(m)
    return m
