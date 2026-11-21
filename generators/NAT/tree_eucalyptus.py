"""NAT_tree_eucalyptus — stylised eucalyptus: tall pale trunk, high narrow canopy."""
from dataclasses import dataclass
import math

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field
from tk_assets.shapes import cyl, slab, lobes, plank_row, ground_base, heightfield, block


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(9.0, 6.0, 12.0)
    lean_deg: float = rng_field(4.0, 0.0, 10.0)
    clusters: int = rng_field(4, 3, 5)


META = AssetMeta(id="NAT_tree_eucalyptus", kit="NAT", kind="prop", size="large", tags=("tree", "nature"), collision="capsule", title="Eucalyptus (stylised)")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    lean = math.radians(p.lean_deg)
    top = (math.sin(lean) * p.height_m * 0.7, 0.0, p.height_m * 0.72)
    cyl(m, (0, 0, 0), top, p.height_m * 0.03, ctx.detail(6, 5, 4), "eucalyptus_bark", r1=p.height_m * 0.016, name="trunk")
    for k in range(2 if ctx.keep(1) else 0):
        a = rng.uniform(0, 2 * math.pi)
        z = p.height_m * rng.uniform(0.45, 0.6)
        b0 = (top[0] * z / top[2], 0.0, z)
        b1 = (b0[0] + math.cos(a) * p.height_m * 0.16, math.sin(a) * p.height_m * 0.16, z + p.height_m * 0.14)
        cyl(m, b0, b1, p.height_m * 0.012, 4, "eucalyptus_bark", r1=p.height_m * 0.007, name=f"branch{k}")
    n = ctx.detail(p.clusters, max(2, p.clusters - 1), 2)
    lobes(m, rng, (top[0], 0.0, p.height_m * 0.78), p.height_m * 0.26, n, ["eucalyptus_leaf", "leaf_mid"], detail=ctx.detail(1, 0, 0), squash=1.25)
    ground_base(m)
    return m
