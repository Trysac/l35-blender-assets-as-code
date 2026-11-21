"""CMP_barrel — staved barrel with iron hoops."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(0.9, 0.6, 1.1)
    lying: int = rng_field(0, 0, 1)


META = AssetMeta(id="CMP_barrel", kit="CMP", kind="prop", size="medium", tags=('camp', 'prop'), collision="capsule", title="Barrel")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    h = p.height_m
    r = h * 0.33
    sides = ctx.detail(10, 6, 5)
    b = Mesh()
    b.lathe([(r * 0.86, 0.0), (r, h * 0.25), (r * 1.06, h * 0.5), (r, h * 0.75), (r * 0.86, h)], sides, ["wood_mid"] * 4, name="staves")
    for z in (0.12, 0.88):
        k = 0.9 if z < 0.2 or z > 0.8 else 1.06
        b.prism(r * k * 1.03, h * 0.05, sides, "iron", Xf(at=(0.0, 0.0, h * z - h * 0.025)), name=f"hoop{z}")
    m.merge(b, Xf(rot=(0.0, 90.0, 0.0), at=(0.0, 0.0, r * 1.06)) if p.lying else None)
    ground_base(m)
    centre_base(m)
    return m
