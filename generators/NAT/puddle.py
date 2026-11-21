"""NAT_puddle — shallow puddle with a muddy rim and pebbles."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    radius_m: float = rng_field(0.8, 0.4, 1.2)
    pebbles: int = rng_field(3, 0, 5)


META = AssetMeta(id="NAT_puddle", kit="NAT", kind="prop", size="small", tags=("water", "nature"), collision="box", title="Puddle")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    jit = [rng.uniform(0.82, 1.1) for _ in range(10)]
    m.lathe([(p.radius_m * 1.12, 0.0), (p.radius_m * 1.1, 0.025), (0.0, 0.025)], 10, "soil_dark", name="rim", radial_jitter=jit)
    m.lathe([(p.radius_m, 0.025), (p.radius_m, 0.04), (0.0, 0.04)], 10, "water", name="water", radial_jitter=jit)
    for k in range(p.pebbles):
        a = rng.uniform(0, 2 * math.pi)
        r = p.radius_m * 1.12 * rng.uniform(0.95, 1.05)
        m.blob((0.07, 0.06, 0.04), "stone_mid", rng, Xf(at=(r * math.cos(a), r * math.sin(a), 0.0)), detail=0, name=f"pebble{k}")
    ground_base(m)
    return m
