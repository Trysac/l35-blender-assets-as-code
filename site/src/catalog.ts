export interface Variant { id: string; variant: string; seed: number; params: Record<string, unknown>; tris: number[]; bounds: number[]; hash: string }
export interface Asset { asset: string; title: string; kit: "NAT" | "SIE" | "CMP"; kind: "prop" | "module"; size: string; tags: string[]; variants: Variant[] }
export interface Catalog { version: string; blender: string; assets: Asset[]; scenes: { name: string; placements: number }[] }

export const KITS: Record<string, string> = { NAT: "Nature", SIE: "Highland village", CMP: "Camp" };

export interface Filter { kit: string; kind: string; q: string }

/** Assets matching the filter (kit, prop/module, free text over id, title and tags). */
export function filterAssets(assets: Asset[], f: Filter): Asset[] {
  const q = f.q.trim().toLowerCase();
  return assets.filter((a) =>
    (f.kit === "all" || a.kit === f.kit) &&
    (f.kind === "all" || a.kind === f.kind) &&
    (!q || a.asset.toLowerCase().includes(q) || a.title.toLowerCase().includes(q) || a.tags.some((t) => t.includes(q))));
}

export function stats(assets: Asset[]): { assets: number; variants: number; tris: number } {
  const variants = assets.reduce((n, a) => n + a.variants.length, 0);
  const tris = assets.reduce((n, a) => n + a.variants.reduce((m, v) => m + (v.tris[0] ?? 0), 0), 0);
  return { assets: assets.length, variants, tris: variants ? Math.round(tris / variants) : 0 };
}

/** The 12-line snippet shown on the page: the real generator contract. */
export const SNIPPET = `@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(6.0, 3.0, 9.0)
    tiers: int = rng_field(4, 2, 5)

META = AssetMeta(id="NAT_tree_pine", kit="NAT", kind="prop", size="large")

def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)              # PCG32 of R4, never Python's random
    m = Mesh()
    m.prism(p.height_m * 0.045, p.height_m * 0.3, 6, "wood_bark")
    ...                               # stacked cone tiers, jittered by rng
    return m`;
