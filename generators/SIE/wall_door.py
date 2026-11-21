"""SIE_wall_door — 2 m adobe wall with a plank door and lintel."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    plinth_tone: int = rng_field(0, 0, 1)
    plaster: int = rng_field(0, 0, 1)


META = AssetMeta(id="SIE_wall_door", kit="SIE", kind="module", size="module", tags=('village', 'module'), collision="box", title="Wall with door")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    t = 0.3
    stone = ["stone_light", "stone_mid"][p.plinth_tone]
    slab(m, 0.0, 0.0, 0.0, 0.5, t, 0.45, stone, "plinth_l")
    slab(m, 1.5, 0.0, 0.0, 2.0, t, 0.45, stone, "plinth_r")
    body = "plaster_white" if p.plaster else "adobe_mid"
    slab(m, 0.0, 0.0, 0.45, 0.5, t, 2.8, {"side": body, "top": "adobe_dark"}, "jamb_l")
    slab(m, 1.5, 0.0, 0.45, 2.0, t, 2.8, {"side": body, "top": "adobe_dark"}, "jamb_r")
    slab(m, 0.5, 0.0, 2.25, 1.5, t, 2.8, {"side": body, "top": "adobe_dark"}, "over")
    slab(m, 0.0, 0.0, 2.8, 2.0, t, 3.0, "wood_dark", "band")
    slab(m, 0.45, 0.0, 2.15, 1.55, t, 2.25, "wood_dark", "lintel")
    slab(m, 0.5, 0.0, 0.0, 1.5, t, 0.06, "stone_mid", "step")
    n = ctx.detail(4, 2)
    w = 1.0 / n
    for i in range(n):
        slab(m, 0.5 + i * w + 0.01, 0.1, 0.06, 0.5 + (i + 1) * w - 0.01, 0.16, 2.15, "wood_mid" if i % 2 else "wood_dark", f"door{i}")
    return m
