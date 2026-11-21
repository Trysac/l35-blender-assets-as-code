"""CMP_lantern — camping lantern with a warm glass chimney."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(0.3, 0.22, 0.4)


META = AssetMeta(id="CMP_lantern", kit="CMP", kind="prop", size="small", tags=('camp', 'prop'), collision="capsule", title="Lantern")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    h = p.height_m
    m.prism(h * 0.3, h * 0.12, 6, "metal_dark", name="base")
    m.prism(h * 0.2, h * 0.5, 6, {"side": "glow_warm", "top": "glow_warm", "bottom": "glow_warm"}, Xf(at=(0.0, 0.0, h * 0.12)), top_scale=0.85, name="glass")
    m.prism(h * 0.26, h * 0.18, 6, "metal_dark", Xf(at=(0.0, 0.0, h * 0.62)), top_scale=0.3, name="top")
    cyl(m, (0.0, -h * 0.15, h * 0.85), (0.0, h * 0.15, h * 0.85), 0.006, 3, "metal_light", name="handle")
    ground_base(m)
    centre_base(m)
    return m
