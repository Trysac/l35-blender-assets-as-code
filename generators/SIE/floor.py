"""SIE_floor — 2 x 2 m floor: base slab and four stone flags."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    tone: int = rng_field(0, 0, 1, "0 stone, 1 adobe brick")


META = AssetMeta(id="SIE_floor", kit="SIE", kind="module", size="module", tags=('village', 'module'), collision="box", title="Floor tile")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    slab(m, 0.0, 0.0, 0.0, 2.0, 2.0, 0.1, "stone_dark", "base")
    sw = ["stone_light", "stone_mid"] if p.tone == 0 else ["adobe_light", "adobe_mid"]
    n = ctx.detail(2, 1)
    s = 2.0 / n
    for i in range(n):
        for j in range(n):
            h = 0.15 - (rng.uniform(0.0, 0.012) if ctx.lod == 0 else 0.0)
            slab(m, i * s + 0.02, j * s + 0.02, 0.1, (i + 1) * s - 0.02, (j + 1) * s - 0.02, h, sw[(i + j) % 2], f"flag{i}{j}")
    return m
