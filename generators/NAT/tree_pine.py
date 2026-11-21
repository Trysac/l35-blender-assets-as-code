"""NAT_tree_pine — stylised pine: faceted trunk and stacked cone tiers."""
from dataclasses import dataclass

from tk_assets import AssetMeta, Mesh, Params, Xf, rng_field


@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(6.0, 3.0, 9.0, "total height")
    tiers: int = rng_field(4, 2, 5, "number of cone tiers")
    sides: int = rng_field(7, 5, 9, "facets of trunk and tiers")
    spread: float = rng_field(0.38, 0.25, 0.5, "canopy radius / height")


META = AssetMeta(id="NAT_tree_pine", kit="NAT", kind="prop", size="large", tags=("tree", "nature", "conifer"),
                 collision="capsule", title="Pine")


def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)
    m = Mesh()
    trunk_h = p.height_m * 0.3
    sides = ctx.detail(p.sides, max(4, p.sides - 2), 4)
    m.prism(p.height_m * 0.045, trunk_h + 0.3, ctx.detail(6, 4, 3), "wood_bark", top_scale=0.7, name="trunk")
    base = trunk_h
    tier_h = (p.height_m - base) / (p.tiers * 0.72 + 0.28)
    tiers = ctx.detail(p.tiers, max(2, p.tiers - 1), 2)
    tier_h = (p.height_m - base) / (tiers * 0.72 + 0.28)
    for t in range(tiers):
        k = 1.0 - t / (tiers + 0.6)
        r = p.height_m * p.spread * k * rng.uniform(0.92, 1.06)
        z = base + t * tier_h * 0.72
        sw = "pine_dark" if t % 2 == 0 else "pine_mid"
        m.prism(r, tier_h, sides, {"side": sw, "bottom": "pine_dark"}, Xf(at=(rng.jitter(0, 0.04), rng.jitter(0, 0.04), z)),
                top_scale=0.0, phase_deg=rng.uniform(0, 360 / p.sides), name=f"tier{t}")
    return m
