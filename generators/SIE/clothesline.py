"""SIE_clothesline — two posts with a line of hanging cloths."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    span_m: float = rng_field(2.4, 1.6, 3.0)
    cloths: int = rng_field(4, 2, 5)


META = AssetMeta(id="SIE_clothesline", kit="SIE", kind="prop", size="medium", tags=('village', 'prop'), collision="box", title="Clothesline")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    s = p.span_m
    for x in (-s / 2, s / 2):
        cyl(m, (x, 0.0, 0.0), (x, 0.0, 1.9), 0.04, 4, "wood_dark", name=f"post{x}")
    cyl(m, (-s / 2, 0.0, 1.8), (s / 2, 0.0, 1.8), 0.008, 3, "rope", name="line")
    colours = ["cloth_red", "cloth_blue", "cloth_ochre", "cloth_green", "white"]
    n = ctx.detail(p.cloths, 2, 1)
    for k in range(n):
        x = -s / 2 + (k + 0.6) * s / (n + 0.2)
        w = rng.uniform(0.3, 0.5)
        h = rng.uniform(0.4, 0.7)
        block(m, (x, 0.0, 1.8 - h / 2), (w, 0.02, h), colours[k % len(colours)], name=f"cloth{k}")
    ground_base(m)
    centre_base(m)
    return m
