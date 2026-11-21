"""CMP_crate_small — slatted wooden crate."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    size_m: float = rng_field(0.5, 0.35, 0.6)


META = AssetMeta(id="CMP_crate_small", kit="CMP", kind="prop", size="small", tags=('camp', 'prop'), collision="box", title="Small crate")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    s = p.size_m
    block(m, (0.0, 0.0, s / 2), (s * 0.94, s * 0.94, s * 0.94), {"side": "wood_mid", "top": "wood_light"}, name="body")
    for z in (0.08, s - 0.08):
        block(m, (0.0, 0.0, z), (s, s, 0.06), "wood_dark", name=f"band{z}")
    for sx in (-1, 1):
        for sy in (-1, 1):
            block(m, (sx * (s / 2 - 0.03), sy * (s / 2 - 0.03), s / 2), (0.06, 0.06, s), "wood_dark", name=f"corner{sx}{sy}")
    ground_base(m)
    centre_base(m)
    return m
