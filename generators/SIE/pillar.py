"""SIE_pillar — timber porch pillar on a stone base with a carved corbel."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(3.0, 2.6, 3.0)


META = AssetMeta(id="SIE_pillar", kit="SIE", kind="module", size="module", tags=('village', 'module'), collision="box", title="Porch pillar")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    slab(m, 0.0, 0.0, 0.0, 0.4, 0.4, 0.35, "stone_light", "base")
    cyl(m, (0.2, 0.2, 0.35), (0.2, 0.2, p.height_m - 0.2), 0.11, ctx.detail(8, 4), "wood_mid", name="shaft", phase=22.5)
    slab(m, 0.0, 0.1, p.height_m - 0.2, 0.4, 0.3, p.height_m, "wood_dark", "corbel")
    return m
