"""NAT_terrain_flat — 2 x 2 m grass tile, 0.3 m thick, gently uneven inside, flat edges."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    bumpiness: float = rng_field(0.03, 0.0, 0.06)

META = AssetMeta(id="NAT_terrain_flat", kit="NAT", kind="module", size="module", tags=("terrain", "module"), collision="box", title="Terrain tile, flat")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    n = ctx.detail(4, 2)
    bumps = {(i, j): rng.uniform(-p.bumpiness, p.bumpiness) for i in range(5) for j in range(5)}
    m = Mesh()

    def h(x, y):
        i, j = round(x / 0.5), round(y / 0.5)
        edge = i in (0, 4) or j in (0, 4)
        return 0.3 + (0.0 if edge else bumps[(i, j)])

    heightfield(m, n, n, 2.0, 2.0, h, lambda i, j: "grass_mid" if (i + j) % 3 else "moss", "soil")
    return m
