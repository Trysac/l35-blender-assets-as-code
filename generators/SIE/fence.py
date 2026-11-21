"""SIE_fence — 2 m village fence: stone footing, timber posts and rails."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    rails: int = rng_field(2, 1, 3)


META = AssetMeta(id="SIE_fence", kit="SIE", kind="module", size="module", tags=('village', 'module'), collision="box", title="Fence")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    slab(m, 0.0, 0.0, 0.0, 2.0, 0.25, 0.3, "stone_mid", "footing")
    for x in (0.0, 0.94, 1.88):
        slab(m, x, 0.06, 0.3, x + 0.12, 0.19, 1.2, "wood_dark", f"post{x}")
    for r in range(ctx.detail(p.rails, 1)):
        z = 0.55 + r * 0.55 / max(1, p.rails)
        slab(m, 0.0, 0.08, z, 2.0, 0.17, z + 0.08, "wood_mid", f"rail{r}")
    return m
