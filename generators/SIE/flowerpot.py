"""SIE_flowerpot — terracotta pot with a flowering plant."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    size: float = rng_field(1.0, 0.7, 1.4)
    colour: int = rng_field(0, 0, 2)


META = AssetMeta(id="SIE_flowerpot", kit="SIE", kind="prop", size="small", tags=('village', 'prop'), collision="box", title="Flowerpot")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    s = p.size
    m.lathe([(0.12 * s, 0.0), (0.17 * s, 0.25 * s), (0.19 * s, 0.27 * s), (0.17 * s, 0.29 * s), (0.0, 0.29 * s)], 8, ["terracotta", "terracotta", "terracotta", "soil_dark"], name="pot")
    m.blob((0.17 * s, 0.17 * s, 0.14 * s), "leaf_mid", rng, Xf(at=(0.0, 0.0, 0.25 * s)), detail=0, name="leaves")
    c = ["flower_red", "flower_yellow", "flower_purple"][p.colour]
    for k in range(3):
        a = 2 * math.pi * k / 3 + rng.uniform(-0.3, 0.3)
        m.prism(0.04 * s, 0.03 * s, 5, c, Xf(at=(0.1 * s * math.cos(a), 0.1 * s * math.sin(a), 0.48 * s)), name=f"f{k}")
    ground_base(m)
    centre_base(m)
    return m
