"""CMP_backpack — canvas backpack with a bedroll."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    colour: int = rng_field(0, 0, 2)


META = AssetMeta(id="CMP_backpack", kit="CMP", kind="prop", size="small", tags=('camp', 'prop'), collision="box", title="Backpack")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    c = ["cloth_green", "cloth_ochre", "cloth_blue"][p.colour]
    block(m, (0.0, 0.0, 0.25), (0.38, 0.22, 0.5), {"side": c, "top": c}, name="body")
    block(m, (0.0, -0.13, 0.2), (0.28, 0.06, 0.22), c, name="pocket")
    block(m, (0.0, 0.0, 0.48), (0.4, 0.24, 0.08), "wood_dark", name="flap")
    cyl(m, (-0.25, 0.02, 0.56), (0.25, 0.02, 0.56), 0.07, 6, {"side": "cloth_red", "top": "cloth_red", "bottom": "cloth_red"}, name="bedroll")
    ground_base(m)
    centre_base(m)
    return m
