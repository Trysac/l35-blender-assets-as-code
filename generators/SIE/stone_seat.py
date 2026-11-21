"""SIE_stone_seat — stone bench built against a wall (poyo)."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    length_m: float = rng_field(1.2, 0.8, 1.8)


META = AssetMeta(id="SIE_stone_seat", kit="SIE", kind="prop", size="small", tags=('village', 'prop'), collision="box", title="Stone seat")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    n = max(2, int(p.length_m / 0.4))
    for i in range(n):
        x = -p.length_m / 2 + (i + 0.5) * p.length_m / n
        block(m, (x, 0.0, 0.2), (p.length_m / n - 0.02, 0.45, 0.4), ["stone_light", "stone_mid"][i % 2], rot_z=rng.uniform(-2, 2), name=f"block{i}")
    block(m, (0.0, 0.0, 0.43), (p.length_m + 0.06, 0.5, 0.06), "stone_light", name="top")
    ground_base(m)
    centre_base(m)
    return m
