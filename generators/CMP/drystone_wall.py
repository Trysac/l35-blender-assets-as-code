"""CMP_drystone_wall — 2 m dry-stone wall of stacked irregular stones."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    courses: int = rng_field(3, 2, 4)


META = AssetMeta(id="CMP_drystone_wall", kit="CMP", kind="module", size="module", tags=("camp", "module"), collision="box", title="Dry-stone wall")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    n = ctx.detail(p.courses, 1)
    h = 1.0 / n
    for c in range(n):
        cols = 4 if c % 2 == 0 else 3
        x = 0.0
        widths = [rng.uniform(0.8, 1.2) for _ in range(cols)]
        total = sum(widths)
        for k in range(cols):
            w = 2.0 * widths[k] / total
            inset = 0.0 if c == 0 else rng.uniform(0.0, 0.04)
            slab(m, x, inset, c * h, x + w - (0.0 if k == cols - 1 else 0.015), 0.6 - inset, (c + 1) * h - rng.uniform(0.0, 0.03), ["stone_light", "stone_mid", "stone_dark"][(c + k) % 3], f"st{c}_{k}")
            x += w
    ground_base(m)
    return m
