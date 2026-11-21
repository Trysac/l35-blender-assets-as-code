"""SIE_corral_gate — timber gate between two posts."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    width_m: float = rng_field(1.8, 1.2, 2.4)
    open_deg: float = rng_field(0.0, 0.0, 60.0)


META = AssetMeta(id="SIE_corral_gate", kit="SIE", kind="prop", size="medium", tags=('village', 'prop'), collision="box", title="Corral gate")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    w = p.width_m
    for x in (-w / 2 - 0.08, w / 2 + 0.08):
        block(m, (x, 0.0, 0.7), (0.14, 0.14, 1.4), "wood_bark", name=f"post{x}")
    g = Mesh()
    for k in range(ctx.detail(4, 2)):
        z = 0.25 + k * 0.3
        slab(g, 0.0, -0.03, z, w, 0.03, z + 0.1, "wood_mid", f"rail{k}")
    slab(g, 0.05, -0.04, 0.2, 0.15, 0.04, 1.2, "wood_dark", "stile_l")
    slab(g, w - 0.15, -0.04, 0.2, w - 0.05, 0.04, 1.2, "wood_dark", "stile_r")
    cyl(g, (0.1, 0.0, 0.25), (w - 0.1, 0.0, 1.15), 0.035, 4, "wood_dark", name="brace")
    m.merge(g, Xf(at=(-w / 2, 0.0, 0.0), rot=(0.0, 0.0, p.open_deg)))
    ground_base(m)
    centre_base(m)
    return m
