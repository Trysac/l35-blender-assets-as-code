"""SIE_wall_plain — 2 m adobe wall, 3 m high, on a stone plinth with a timber band."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    plinth_tone: int = rng_field(0, 0, 1)
    plaster: int = rng_field(0, 0, 1, "0 bare adobe, 1 whitewashed")


META = AssetMeta(id="SIE_wall_plain", kit="SIE", kind="module", size="module", tags=('village', 'module'), collision="box", title="Wall")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    t = 0.3
    stone = ["stone_light", "stone_mid"][p.plinth_tone]
    slab(m, 0.0, 0.0, 0.0, 2.0, t, 0.45, stone, "plinth")
    body = "plaster_white" if p.plaster else "adobe_mid"
    slab(m, 0.0, 0.0, 0.45, 2.0, t, 2.8, {"side": body, "top": "adobe_dark"}, "body")
    slab(m, 0.0, 0.0, 2.8, 2.0, t, 3.0, "wood_dark", "band")
    return m
