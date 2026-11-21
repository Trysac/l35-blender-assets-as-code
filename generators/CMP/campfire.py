"""CMP_campfire — stone ring, crossed logs and low-poly flames."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    stones: int = rng_field(8, 6, 10)
    lit: int = rng_field(1, 0, 1)


META = AssetMeta(id="CMP_campfire", kit="CMP", kind="prop", size="medium", tags=('camp', 'prop'), collision="capsule", title="Campfire")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    n = ctx.detail(p.stones, p.stones // 2 + 1, 4)
    for k in range(n):
        a = 2 * math.pi * k / n
        m.blob((0.12, 0.1, 0.09), ["stone_mid", "stone_dark"][k % 2], rng, Xf(at=(0.45 * math.cos(a), 0.45 * math.sin(a), 0.0)), detail=0, name=f"stone{k}")
    for k in range(3):
        a = math.pi * k / 3 + rng.uniform(-0.2, 0.2)
        cyl(m, (-0.3 * math.cos(a), -0.3 * math.sin(a), 0.06), (0.3 * math.cos(a), 0.3 * math.sin(a), 0.12 + 0.05 * k), 0.05, 5, {"side": "wood_bark", "top": "ash", "bottom": "ash"}, name=f"log{k}")
    if p.lit:
        m.prism(0.18, 0.5, 5, "fire_outer", Xf(at=(0.0, 0.0, 0.08)), top_scale=0.0, phase_deg=rng.uniform(0, 72), name="flame")
        m.prism(0.1, 0.35, 4, "fire_core", Xf(at=(0.04, 0.02, 0.08)), top_scale=0.0, name="core")
    else:
        m.blob((0.2, 0.2, 0.05), "ash", rng, Xf(at=(0.0, 0.0, 0.0)), detail=0, name="ash")
    ground_base(m)
    centre_base(m)
    return m
