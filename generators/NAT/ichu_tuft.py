"""NAT_ichu_tuft — clump of dry highland grass (stylised)."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import centre_base, cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(0.7, 0.4, 1.0)
    blades: int = rng_field(11, 7, 15)


META = AssetMeta(id="NAT_ichu_tuft", kit="NAT", kind="prop", size="small", tags=("grass", "nature", "highland"), collision="box", title="Dry grass tuft")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    for k in range(p.blades):
        a = 2 * math.pi * k / p.blades + rng.uniform(-0.2, 0.2)
        tilt = rng.uniform(8, 28)
        h = p.height_m * rng.uniform(0.75, 1.05)
        sw = "grass_dry" if k % 3 else "straw"
        m.prism(0.035, h, 3, sw, Xf(at=(math.cos(a) * 0.06, math.sin(a) * 0.06, 0.0), rot=(0.0, tilt, math.degrees(a))), top_scale=0.0, phase_deg=rng.uniform(0, 120), name=f"blade{k}")
    ground_base(m)
    centre_base(m)
    return m
