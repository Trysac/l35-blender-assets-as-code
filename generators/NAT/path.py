"""NAT_path — grass tile crossed by a dirt path along Y."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    width_cells: int = rng_field(2, 1, 2, "path width in quarter-tiles")

META = AssetMeta(id="NAT_path", kit="NAT", kind="module", size="module", tags=("terrain", "module"), collision="box", title="Terrain tile, path")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    n = 4
    lo = 2 - p.width_cells // 2 - (p.width_cells % 2)
    hi = lo + p.width_cells
    stones = [rng.chance(25) for _ in range(16)]
    m = Mesh()

    def sw(i, j):
        if lo <= i < hi:
            return "stone_light" if stones[j * 4 + i] and ctx.lod == 0 else "path_dirt"
        return "grass_mid"

    heightfield(m, n, n, 2.0, 2.0, lambda x, y: 0.28 if (lo * 0.5 < x < hi * 0.5) else 0.3, sw, "soil")
    return m
