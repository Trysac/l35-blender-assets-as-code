"""SIE_corner — 0.3 m stone corner post where two walls meet."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(3.0, 3.0, 3.0)
    stones: int = rng_field(6, 4, 8)


META = AssetMeta(id="SIE_corner", kit="SIE", kind="module", size="module", tags=('village', 'module'), collision="box", title="Corner pillar")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    n = ctx.detail(p.stones, 1)
    h = p.height_m / n
    for k in range(n):
        inset = 0.0 if k % 2 == 0 else 0.015
        slab(m, inset, inset, k * h, 0.3 - inset, 0.3 - inset, (k + 1) * h, ["stone_light", "stone_mid"][k % 2], f"stone{k}")
    return m
