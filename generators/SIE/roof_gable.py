"""SIE_roof_gable — 2 m triangular adobe gable that closes a pitched roof end."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    rise: float = rng_field(1.0, 0.8, 1.2)
    vent: int = rng_field(1, 0, 1)


META = AssetMeta(id="SIE_roof_gable", kit="SIE", kind="module", size="module", tags=('village', 'module', 'roof'), collision="box", title="Gable end")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    m.extrude([(0.0, 0.0), (2.0, 0.0), (1.0, p.rise)], 0.3, {"side": "adobe_dark", "front": "adobe_mid", "back": "adobe_mid"}, Xf(at=(0.0, 0.15, 0.0)), name="gable")
    if p.vent and ctx.keep(0):
        slab(m, 0.9, 0.0, p.rise * 0.35, 1.1, 0.02, p.rise * 0.35 + 0.2, "ink", "vent")
    return m
