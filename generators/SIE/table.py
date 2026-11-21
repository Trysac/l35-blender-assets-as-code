"""SIE_table — rustic timber table."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    length_m: float = rng_field(1.4, 0.9, 2.0)


META = AssetMeta(id="SIE_table", kit="SIE", kind="prop", size="medium", tags=('village', 'prop'), collision="box", title="Table")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    w = 0.8
    for sx in (-1, 1):
        for sy in (-1, 1):
            block(m, (sx * (p.length_m / 2 - 0.1), sy * (w / 2 - 0.1), 0.36), (0.09, 0.09, 0.72), "wood_dark", name=f"leg{sx}{sy}")
    plank = ctx.detail(4, 1)
    for i in range(plank):
        y0 = -w / 2 + i * w / plank
        block(m, (0.0, y0 + w / plank / 2, 0.76), (p.length_m, w / plank - 0.015, 0.06), {"side": "wood_mid", "top": ["wood_light", "wood_mid"][i % 2]}, name=f"top{i}")
    ground_base(m)
    centre_base(m)
    return m
