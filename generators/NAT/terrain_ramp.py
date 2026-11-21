"""NAT_terrain_ramp — grass ramp from the 0.3 m level to the next level along +Y."""
from dataclasses import dataclass

from tk_assets import AssetMeta, Mesh, Params, rng_field
from tk_assets.shapes import heightfield


@dataclass(frozen=True)
class P(Params):
    rise_m: float = rng_field(1.0, 0.5, 1.5)

META = AssetMeta(id="NAT_terrain_ramp", kit="NAT", kind="module", size="module", tags=("terrain", "module"), collision="box", title="Terrain tile, ramp")


def build(p: P, seed: int, ctx) -> Mesh:
    n = ctx.detail(4, 2)
    m = Mesh()
    heightfield(m, n, n, 2.0, 2.0, lambda x, y: 0.3 + p.rise_m * y / 2.0, lambda i, j: "grass_mid" if i % 2 == 0 else "grass_dry", "soil")
    return m
