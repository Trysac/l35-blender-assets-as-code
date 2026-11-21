"""SIE_wheelbarrow — timber wheelbarrow with a solid wheel."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    load: int = rng_field(0, 0, 2, "0 empty, 1 soil, 2 stones")


META = AssetMeta(id="SIE_wheelbarrow", kit="SIE", kind="prop", size="medium", tags=('village', 'prop'), collision="box", title="Wheelbarrow")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    cyl(m, (0.62, -0.06, 0.22), (0.62, 0.06, 0.22), 0.22, ctx.detail(10, 6), {"side": "wood_dark", "top": "wood_mid", "bottom": "wood_mid"}, name="wheel")
    m.box((0.8, 0.6, 0.32), {"side": "wood_mid", "top": "wood_dark", "bottom": "wood_dark"}, Xf(at=(0.1, 0.0, 0.32), rot=(0.0, -6.0, 0.0)), name="tray")
    for y in (-0.22, 0.22):
        cyl(m, (0.55, y * 0.6, 0.24), (-0.75, y, 0.45), 0.03, 4, "wood_dark", name=f"handle{y}")
        block(m, (-0.35, y * 0.9, 0.16), (0.05, 0.05, 0.32), "wood_dark", name=f"leg{y}")
    if p.load == 1:
        m.blob((0.32, 0.24, 0.1), "soil", rng, Xf(at=(0.1, 0.0, 0.6)), detail=0, name="soil")
    elif p.load == 2:
        for k in range(ctx.detail(3, 1)):
            m.blob((0.12, 0.1, 0.08), "stone_mid", rng, Xf(at=(rng.uniform(-0.15, 0.3), rng.uniform(-0.15, 0.15), 0.62)), detail=0, name=f"st{k}")
    ground_base(m)
    centre_base(m)
    return m
