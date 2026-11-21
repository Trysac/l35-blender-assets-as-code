"""SIE_roof_slope — 2 x 2 m clay-tile roof slope rising 1 m towards +Y."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, plank_row, slab, wall_with_opening


@dataclass(frozen=True)
class P(Params):
    rows: int = rng_field(5, 3, 6)


META = AssetMeta(id="SIE_roof_slope", kit="SIE", kind="module", size="module", tags=('village', 'module', 'roof'), collision="box", title="Roof slope")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    def tiles(y0, y1, z0, z1, rows):
        for r in range(rows):
            a = y0 + (y1 - y0) * r / rows
            b = y0 + (y1 - y0) * (r + 1) / rows
            za = z0 + (z1 - z0) * r / rows
            zb = z0 + (z1 - z0) * (r + 1) / rows
            ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
            length = math.hypot(b - a, zb - za) + 0.06
            m.box((2.0, length, 0.08), {"side": "tile_dark", "top": ["tile_red", "tile_dark"][r % 2]},
                  Xf(at=(1.0, (a + b) / 2, (za + zb) / 2), rot=(ang, 0.0, 0.0)), name=f"row{r}")
    tiles(0.0, 2.0, 0.08, 1.08, ctx.detail(p.rows, 2))
    ground_base(m)
    (x0, y0, _), (x1, y1, _) = m.bounds()
    m.translate((-x0, -y0, 0.0))
    sx = 2.0 / (x1 - x0)
    sy = 2.0 / (y1 - y0)
    m.verts = [(x * sx, y * sy, z) for x, y, z in m.verts]
    return m
