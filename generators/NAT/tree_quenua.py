"""NAT_tree_quenua — stylised high-altitude tree: twisted multi-stem trunk, flat wide canopy."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(4.5, 3.0, 6.0)
    stems: int = rng_field(3, 2, 4)
    canopy_w: float = rng_field(1.0, 0.8, 1.3, "canopy width / height")


META = AssetMeta(id="NAT_tree_quenua", kit="NAT", kind="prop", size="large", tags=("tree", "nature", "highland"), collision="capsule", title="Highland tree (stylised)")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    tops = []
    for s in range(p.stems):
        a = 2 * math.pi * s / p.stems + rng.uniform(-0.3, 0.3)
        mid = (math.cos(a) * 0.18, math.sin(a) * 0.18, p.height_m * 0.35)
        top = (math.cos(a + 0.6) * p.height_m * 0.2, math.sin(a + 0.6) * p.height_m * 0.2, p.height_m * 0.62)
        sides = ctx.detail(5, 4, 3)
        cyl(m, (math.cos(a) * 0.05, math.sin(a) * 0.05, 0.0), mid, p.height_m * 0.04, sides, "quenua_bark", r1=p.height_m * 0.032, name=f"stem{s}a")
        cyl(m, mid, top, p.height_m * 0.032, sides, "quenua_bark", r1=p.height_m * 0.018, name=f"stem{s}b")
        tops.append(top)
    r = p.height_m * 0.5 * p.canopy_w
    n = ctx.detail(5, 3, 2)
    lobes(m, rng, (0.0, 0.0, p.height_m * 0.78), r, n, ["quenua_leaf", "leaf_dark"], detail=ctx.detail(1, 0, 0), squash=0.5)
    ground_base(m)
    return m
