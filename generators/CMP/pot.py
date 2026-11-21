"""CMP_pot — iron cooking pot on a tripod."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    tripod: int = rng_field(1, 0, 1)


META = AssetMeta(id="CMP_pot", kit="CMP", kind="prop", size="small", tags=('camp', 'prop'), collision="capsule", title="Cooking pot")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    m.lathe([(0.12, 0.25), (0.2, 0.32), (0.21, 0.5), (0.19, 0.52), (0.0, 0.52)], 8, ["iron", "iron", "iron", "ash"], name="pot")
    if p.tripod:
        for k in range(3):
            a = 2 * math.pi * k / 3
            cyl(m, (0.55 * math.cos(a), 0.55 * math.sin(a), 0.0), (0.0, 0.0, 0.95), 0.025, 4, "wood_dark", name=f"leg{k}")
        cyl(m, (0.0, 0.0, 0.93), (0.0, 0.0, 0.52), 0.006, 3, "metal_dark", name="chain")
    else:
        m.translate((0.0, 0.0, 0.0))
    ground_base(m)
    centre_base(m)
    return m
