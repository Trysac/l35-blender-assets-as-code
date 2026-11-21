import { describe, expect, it } from "vitest";
import { filterAssets, stats, KITS, SNIPPET, type Asset } from "../src/catalog";
import data from "../src/generated/catalog.json";

const assets = (data as unknown as { assets: Asset[] }).assets;

describe("catalog", () => {
  it("lists the 64 assets of the three kits", () => {
    expect(assets).toHaveLength(64);
    expect(new Set(assets.map((a) => a.kit))).toEqual(new Set(Object.keys(KITS)));
    expect(stats(assets).variants).toBe(192);
  });
  it("filters by kit, kind and text", () => {
    expect(filterAssets(assets, { kit: "NAT", kind: "all", q: "" })).toHaveLength(22);
    expect(filterAssets(assets, { kit: "all", kind: "module", q: "" })).toHaveLength(24);
    expect(filterAssets(assets, { kit: "all", kind: "all", q: "tree" }).every((a) => a.asset.includes("tree") || a.tags.includes("tree") || a.title.toLowerCase().includes("tree"))).toBe(true);
    expect(filterAssets(assets, { kit: "CMP", kind: "prop", q: "zzz" })).toHaveLength(0);
  });
  it("shows a real snippet of 12+ lines", () => {
    expect(SNIPPET.split("\n").length).toBeGreaterThanOrEqual(12);
    expect(stats([])).toEqual({ assets: 0, variants: 0, tris: 0 });
  });
});
