"""CMP_steps — 2 m wide timber steps climbing 0.5 m over 2 m (to a platform)."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    steps: int = rng_field(3, 2, 4)


META = AssetMeta(id="CMP_steps", kit="CMP", kind="module", size="module", tags=("camp", "module"), collision="box", title="Wooden steps")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    n = ctx.detail(p.steps, 1)
    rise, run = 0.56 / n, 2.0 / n
    for k in range(n):
        y0 = k * run
        slab(m, 0.0, y0, 0.0, 2.0, y0 + run, (k + 1) * rise, {"side": "wood_dark", "top": ["wood_light", "wood_mid"][k % 2]}, f"step{k}")
    ground_base(m)
    return m
