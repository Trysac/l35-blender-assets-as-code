"""CMP_crate_large — large reinforced supply crate with a stencil mark."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    length_m: float = rng_field(1.0, 0.8, 1.3)


META = AssetMeta(id="CMP_crate_large", kit="CMP", kind="prop", size="medium", tags=('camp', 'prop'), collision="box", title="Large crate")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    l, w, h = p.length_m, 0.7, 0.7
    block(m, (0.0, 0.0, h / 2), (l, w, h), {"side": "wood_mid", "top": "wood_light"}, name="body")
    for x in (-l / 2 + 0.05, l / 2 - 0.05):
        block(m, (x, 0.0, h / 2), (0.1, w + 0.02, h + 0.02), "wood_dark", name=f"frame{x}")
    if ctx.keep(1):
        cyl(m, (-l / 2 + 0.1, -w / 2 - 0.01, 0.08), (l / 2 - 0.1, -w / 2 - 0.01, h - 0.08), 0.03, 4, "wood_dark", name="brace")
        block(m, (0.0, -w / 2 - 0.012, h * 0.7), (0.3, 0.005, 0.12), "ink", name="mark")
    ground_base(m)
    centre_base(m)
    return m
