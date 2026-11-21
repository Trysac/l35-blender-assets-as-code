"""SIE_wall_window — 2 m adobe wall with a framed window and shutters."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    plinth_tone: int = rng_field(0, 0, 1)
    plaster: int = rng_field(0, 0, 1)
    shutters: int = rng_field(1, 0, 1)


META = AssetMeta(id="SIE_wall_window", kit="SIE", kind="module", size="module", tags=('village', 'module'), collision="box", title="Wall with window")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    t = 0.3
    stone = ["stone_light", "stone_mid"][p.plinth_tone]
    slab(m, 0.0, 0.0, 0.0, 2.0, t, 0.45, stone, "plinth")
    body = "plaster_white" if p.plaster else "adobe_mid"
    wall_with_opening(m, 0.0, 2.0, t, 2.35, 0.6, 1.4, 0.65, 1.55, {"side": body, "top": "adobe_dark"}, "body")
    m.merge(Mesh())
    slab(m, 0.0, 0.0, 2.35, 2.0, t, 2.8, {"side": body, "top": "adobe_dark"}, "body_top")
    slab(m, 0.0, 0.0, 2.8, 2.0, t, 3.0, "wood_dark", "band")
    slab(m, 0.55, 0.0, 1.55, 1.45, t, 1.65, "wood_dark", "lintel")
    slab(m, 0.55, 0.0, 0.55, 1.45, t, 0.65, "wood_mid", "sill")
    slab(m, 0.6, 0.12, 0.65, 1.4, 0.18, 1.55, "glow_warm" if rng.chance(30) else "ink", "glass")
    if p.shutters and ctx.keep(0):
        slab(m, 0.2, 0.0, 0.7, 0.58, 0.04, 1.5, "cloth_blue", "shutter_l")
        slab(m, 1.42, 0.0, 0.7, 1.8, 0.04, 1.5, "cloth_blue", "shutter_r")
    return m
