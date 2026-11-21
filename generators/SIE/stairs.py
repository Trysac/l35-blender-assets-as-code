"""SIE_stairs — straight stone stair, 2 m wide and 4 m long, climbing one 3 m storey."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    steps: int = rng_field(12, 10, 14)


META = AssetMeta(id="SIE_stairs", kit="SIE", kind="module", size="module", tags=('village', 'module'), collision="box", title="Stairs")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    n = ctx.detail(p.steps, p.steps // 2)
    rise, run = 3.0 / n, 4.0 / n
    for k in range(n):
        slab(m, 0.0, k * run, 0.0, 2.0, (k + 1) * run, (k + 1) * rise, {"side": "stone_mid", "top": ["stone_light", "stone_mid"][k % 2]}, f"step{k}")
    return m
