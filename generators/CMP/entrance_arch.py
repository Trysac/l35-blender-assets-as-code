"""CMP_entrance_arch — 2 m camp entrance: two log posts, a crossbar and a hanging board."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(2.8, 2.4, 3.2)


META = AssetMeta(id="CMP_entrance_arch", kit="CMP", kind="module", size="module", tags=("camp", "module"), collision="box", title="Entrance arch")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    sides = ctx.detail(6, 4)
    for x in (0.18, 1.82):
        cyl(m, (x, 0.2, 0.0), (x, 0.2, p.height_m), 0.12, sides, {"side": "wood_bark", "top": "wood_light", "bottom": "wood_bark"}, name=f"post{x}")
    slab(m, 0.0, 0.0, p.height_m - 0.3, 2.0, 0.4, p.height_m - 0.1, "wood_mid", "beam")
    if ctx.keep(0):
        for x in (0.6, 1.4):
            cyl(m, (x, 0.2, p.height_m - 0.3), (x, 0.2, p.height_m - 0.6), 0.008, 3, "rope", name=f"rope{x}")
        slab(m, 0.5, 0.17, p.height_m - 0.95, 1.5, 0.23, p.height_m - 0.6, {"side": "wood_light", "top": "wood_mid"}, "board")
    ground_base(m)
    return m
