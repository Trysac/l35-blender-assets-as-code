"""CMP_tent — ridge tent with guy ropes."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    length_m: float = rng_field(2.4, 1.8, 3.0)
    colour: int = rng_field(0, 0, 3)


META = AssetMeta(id="CMP_tent", kit="CMP", kind="prop", size="large", tags=('camp', 'prop'), collision="box", title="Tent")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    c = ["canvas", "cloth_ochre", "cloth_green", "cloth_red"][p.colour]
    gable(m, 2.0, p.length_m, 1.4, {"side": c, "front": c, "back": c}, Xf(at=(0.0, 0.0, 0.0)))
    if ctx.keep(1):
        m.extrude([(-0.35, 0.0), (0.35, 0.0), (0.0, 0.95)], 0.02, "ink", Xf(at=(0.0, -p.length_m / 2 - 0.011, 0.0)), name="door")
        for y in (-p.length_m / 2 - 0.05, p.length_m / 2 + 0.05):
            cyl(m, (0.0, y, 0.0), (0.0, y, 1.45), 0.025, 4, "wood_dark", name=f"pole{y}")
    if ctx.keep(0):
        for sx in (-1, 1):
            for y in (-p.length_m / 3, p.length_m / 3):
                cyl(m, (sx * 0.6, y, 0.55), (sx * 1.3, y, 0.0), 0.008, 3, "rope", name=f"guy{sx}{y}")
    ground_base(m)
    centre_base(m)
    return m
