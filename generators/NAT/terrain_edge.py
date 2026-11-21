"""NAT_terrain_edge — grass tile whose +Y side rolls down to bare soil (terrain border)."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    drop_start: float = rng_field(1.2, 0.8, 1.5, "y where the edge starts to fall")

META = AssetMeta(id="NAT_terrain_edge", kit="NAT", kind="module", size="module", tags=("terrain", "module"), collision="box", title="Terrain tile, edge")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    n = ctx.detail(4, 2)
    jit = [rng.uniform(-0.04, 0.04) for _ in range(9)]
    m = Mesh()

    def h(x, y):
        if y <= p.drop_start:
            return 0.3
        t = (y - p.drop_start) / (2.0 - p.drop_start)
        k = 0.0 if x in (0.0, 2.0) else jit[int(round(x * 4)) % 9]
        return max(0.06, 0.3 - 0.24 * t * t + k * t)

    heightfield(m, n, n, 2.0, 2.0, h, lambda i, j: "grass_mid" if (j + 0.5) * 2.0 / n <= p.drop_start + 0.2 else "soil", "soil")
    return m
