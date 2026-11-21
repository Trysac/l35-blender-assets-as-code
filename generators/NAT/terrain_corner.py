"""NAT_terrain_corner — outer corner tile: falls on +X and +Y."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    drop_start: float = rng_field(1.2, 0.8, 1.5)

META = AssetMeta(id="NAT_terrain_corner", kit="NAT", kind="module", size="module", tags=("terrain", "module"), collision="box", title="Terrain tile, corner")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    n = ctx.detail(4, 2)
    del rng
    m = Mesh()

    def fall(c):
        if c <= p.drop_start:
            return 0.0
        t = (c - p.drop_start) / (2.0 - p.drop_start)
        return 0.24 * t * t

    def h(x, y):
        return max(0.06, 0.3 - max(fall(x), fall(y)))

    heightfield(m, n, n, 2.0, 2.0, h, lambda i, j: "grass_mid" if max(i, j) * 2.0 / n < p.drop_start else "soil", "soil")
    return m
