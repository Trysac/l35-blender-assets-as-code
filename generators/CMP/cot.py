"""CMP_cot — folding camp cot with a blanket."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    blanket: int = rng_field(1, 0, 1)


META = AssetMeta(id="CMP_cot", kit="CMP", kind="prop", size="medium", tags=('camp', 'prop'), collision="box", title="Camp cot")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    l, w, h = 1.9, 0.7, 0.42
    for sx in (-1, 1):
        cyl(m, (-l / 2, sx * w / 2, h), (l / 2, sx * w / 2, h), 0.025, 4, "wood_mid", name=f"rail{sx}")
        for x in (-l / 2 + 0.1, l / 2 - 0.1):
            cyl(m, (x, sx * w / 2, h), (x + 0.08, -sx * w / 2, 0.0), 0.02, 4, "wood_dark", name=f"leg{sx}{x}")
    block(m, (0.0, 0.0, h + 0.03), (l - 0.04, w - 0.04, 0.03), "canvas", name="bed")
    if p.blanket and ctx.keep(1):
        block(m, (0.25, 0.0, h + 0.07), (1.1, w + 0.06, 0.05), "cloth_red", name="blanket")
    ground_base(m)
    centre_base(m)
    return m
