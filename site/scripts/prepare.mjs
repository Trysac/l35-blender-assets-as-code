// Copies the built pack into the gallery (public/assets) and writes src/generated/catalog.json
// from dist/manifest.json (L35 §4: id, kit, kind, tags, tris, previews, downloads).
import { cpSync, existsSync, mkdirSync, readFileSync, writeFileSync, rmSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const site = join(dirname(fileURLToPath(import.meta.url)), "..");
const dist = join(site, "..", "dist");
const manifestPath = join(dist, "manifest.json");
const gen = join(site, "src", "generated");
mkdirSync(gen, { recursive: true });
if (!existsSync(manifestPath)) {
  console.warn("dist/manifest.json missing: run `python tools/cli.py build` (writing an empty catalog)");
  writeFileSync(join(gen, "catalog.json"), JSON.stringify({ version: "0.0.0", assets: [], scenes: [] }));
  process.exit(0);
}
const m = JSON.parse(readFileSync(manifestPath, "utf8"));
const pub = join(site, "public", "assets");
rmSync(pub, { recursive: true, force: true });
for (const d of ["thumbs", "glb"]) mkdirSync(join(pub, d), { recursive: true });
const byAsset = new Map();
for (const e of m.assets) {
  cpSync(join(dist, "thumbs", `${e.id}.webp`), join(pub, "thumbs", `${e.id}.webp`));
  cpSync(join(dist, "glb", `${e.id}.glb`), join(pub, "glb", `${e.id}.glb`));
  const a = byAsset.get(e.asset) ?? { asset: e.asset, title: e.title, kit: e.kit, kind: e.kind, size: e.size_class, tags: e.tags, variants: [] };
  a.variants.push({ id: e.id, variant: e.variant, seed: e.seed, params: e.params, tris: e.tris, bounds: e.bounds_m, hash: e.geometry_hash.slice(0, 12) });
  byAsset.set(e.asset, a);
}
const scenes = [];
for (const s of ["town", "forest", "camp"]) {
  if (!existsSync(join(dist, "scenes", `${s}.glb`))) continue;
  mkdirSync(join(pub, "scenes"), { recursive: true });
  cpSync(join(dist, "scenes", `${s}.glb`), join(pub, "scenes", `${s}.glb`));
  cpSync(join(dist, "scenes", `${s}.webp`), join(pub, "scenes", `${s}.webp`));
  const doc = JSON.parse(readFileSync(join(dist, "scenes", `${s}.scene.json`), "utf8"));
  scenes.push({ name: s, placements: doc.placements.length });
}
const catalog = { version: m.version, blender: m.assets[0]?.blender_version ?? "", assets: [...byAsset.values()], scenes };
writeFileSync(join(gen, "catalog.json"), JSON.stringify(catalog));
console.log(`catalog: ${catalog.assets.length} assets, ${m.assets.length} variants, ${scenes.length} scenes`);
