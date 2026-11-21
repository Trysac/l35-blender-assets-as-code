"""NAT_bridge_short — 2 x 4 m footbridge: two log beams, planks, posts and rails."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    planks: int = rng_field(10, 7, 14)
    rails: int = rng_field(1, 0, 1)

META = AssetMeta(id="NAT_bridge_short", kit="NAT", kind="module", size="module", tags=("terrain", "module"), collision="box", title="Short footbridge")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    sides = ctx.detail(6, 4)
    for x in (0.35, 1.65):
        cyl(m, (x, 0.0, 0.18), (x, 4.0, 0.18), 0.16, sides, {"side": "wood_bark", "top": "wood_light", "bottom": "wood_light"}, name=f"beam{x}")
    n = ctx.detail(p.planks, max(4, p.planks // 2))
    w = 4.0 / n
    for i in range(n):
        y0 = i * w + 0.02
        dz = rng.uniform(0.0, 0.015)
        slab(m, 0.0, y0, 0.34, 2.0, y0 + w - 0.04, 0.42 - dz, "wood_mid" if i % 2 else "wood_light", f"plank{i}")
    if p.rails:
        for x in (0.1, 1.9):
            for y in (0.15, 2.0, 3.85):
                slab(m, x - 0.06, y - 0.06, 0.42, x + 0.06, y + 0.06, 1.3, "wood_dark", f"post{x}{y}")
            slab(m, x - 0.04, 0.05, 1.2, x + 0.04, 3.95, 1.3, "wood_mid", f"rail{x}")
    ground_base(m)
    return m
