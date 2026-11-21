"""CMP_platform — 2 x 2 m raised timber deck on four posts."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(0.5, 0.3, 1.0)


META = AssetMeta(id="CMP_platform", kit="CMP", kind="module", size="module", tags=("camp", "module"), collision="box", title="Wooden platform")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    for x in (0.1, 1.9):
        for y in (0.1, 1.9):
            slab(m, x - 0.08, y - 0.08, 0.0, x + 0.08, y + 0.08, p.height_m, "wood_bark", f"post{x}{y}")
    for y in (0.15, 1.85):
        slab(m, 0.0, y - 0.06, p.height_m - 0.14, 2.0, y + 0.06, p.height_m - 0.02, "wood_dark", f"joist{y}")
    plank_row(m, 0.0, 2.0, 0.0, 2.0, p.height_m + 0.06, 0.08, ctx.detail(8, 3), ["wood_light", "wood_mid"])
    ground_base(m)
    return m
