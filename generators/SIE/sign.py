"""SIE_sign — post with a hanging board sign."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    board_w: float = rng_field(0.7, 0.5, 1.0)


META = AssetMeta(id="SIE_sign", kit="SIE", kind="prop", size="small", tags=('village', 'prop'), collision="box", title="Hanging sign")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    cyl(m, (0.0, 0.0, 0.0), (0.0, 0.0, 2.2), 0.05, 4, "wood_dark", name="post")
    cyl(m, (0.0, 0.0, 2.1), (p.board_w + 0.1, 0.0, 2.1), 0.03, 4, "wood_dark", name="arm")
    block(m, (p.board_w / 2 + 0.1, 0.0, 1.75), (p.board_w, 0.05, 0.4), {"side": "wood_light", "top": "wood_mid"}, name="board")
    block(m, (p.board_w / 2 + 0.1, -0.03, 1.75), (p.board_w * 0.6, 0.01, 0.15), "ink", name="mark")
    ground_base(m)
    centre_base(m)
    return m
