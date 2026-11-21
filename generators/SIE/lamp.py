"""SIE_lamp — iron lantern on a timber post."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(2.6, 2.0, 3.2)


META = AssetMeta(id="SIE_lamp", kit="SIE", kind="prop", size="medium", tags=('village', 'prop'), collision="capsule", title="Street lantern")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    m.prism(0.18, 0.3, 6, "stone_mid", name="base")
    cyl(m, (0.0, 0.0, 0.3), (0.0, 0.0, p.height_m), 0.06, ctx.detail(6, 4), "wood_dark", name="post")
    cyl(m, (0.0, 0.0, p.height_m - 0.15), (0.45, 0.0, p.height_m - 0.15), 0.03, 4, "iron", name="arm")
    m.prism(0.1, 0.25, 4, {"side": "glow_warm", "top": "iron", "bottom": "iron"}, Xf(at=(0.45, 0.0, p.height_m - 0.55)), top_scale=1.2, phase_deg=45, name="cage")
    m.prism(0.15, 0.12, 4, "iron", Xf(at=(0.45, 0.0, p.height_m - 0.3)), top_scale=0.0, phase_deg=45, name="cap")
    ground_base(m)
    centre_base(m)
    return m
