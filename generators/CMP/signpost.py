"""CMP_signpost — trail signpost with arrow boards."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    boards: int = rng_field(2, 1, 3)


META = AssetMeta(id="CMP_signpost", kit="CMP", kind="prop", size="medium", tags=('camp', 'prop'), collision="box", title="Signpost")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    cyl(m, (0.0, 0.0, 0.0), (0.0, 0.0, 2.2), 0.06, ctx.detail(6, 4), {"side": "wood_bark", "top": "wood_light"}, name="post")
    for k in range(ctx.detail(p.boards, 1)):
        z = 1.9 - k * 0.32
        ang = rng.uniform(-60, 60) + k * 70
        b = Mesh()
        b.extrude([(0.0, -0.1), (0.62, -0.1), (0.75, 0.0), (0.62, 0.1), (0.0, 0.1)], 0.04, {"side": "wood_mid", "front": "wood_light", "back": "wood_light"})
        m.merge(b, Xf(at=(0.0, 0.0, z), rot=(0.0, 0.0, ang)))
    ground_base(m)
    centre_base(m)
    return m
