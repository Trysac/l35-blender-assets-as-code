"""CMP_map_table — trestle table with an unrolled map and a lantern."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    length_m: float = rng_field(1.4, 1.0, 1.8)


META = AssetMeta(id="CMP_map_table", kit="CMP", kind="prop", size="medium", tags=('camp', 'prop'), collision="box", title="Map table")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    l, w = p.length_m, 0.75
    for x in (-l / 2 + 0.2, l / 2 - 0.2):
        cyl(m, (x, -w / 2 + 0.05, 0.0), (x, 0.0, 0.72), 0.03, 4, "wood_dark", name=f"a{x}")
        cyl(m, (x, w / 2 - 0.05, 0.0), (x, 0.0, 0.72), 0.03, 4, "wood_dark", name=f"b{x}")
    block(m, (0.0, 0.0, 0.76), (l, w, 0.05), {"side": "wood_mid", "top": "wood_light"}, name="top")
    block(m, (0.05, 0.0, 0.79), (l * 0.55, w * 0.6, 0.01), "paper", name="map")
    if ctx.keep(1):
        block(m, (0.05, 0.05, 0.8), (l * 0.12, w * 0.1, 0.005), "ink", name="route")
        m.prism(0.05, 0.16, 6, "glow_warm", Xf(at=(-l / 2 + 0.15, 0.2, 0.785)), name="lamp")
    ground_base(m)
    centre_base(m)
    return m
