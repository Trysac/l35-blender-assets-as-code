import data from "./generated/catalog.json";
import { KITS, SNIPPET, filterAssets, stats, type Asset, type Catalog, type Filter } from "./catalog";

const catalog = data as unknown as Catalog;
const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const base = import.meta.env.BASE_URL;
const filter: Filter = { kit: "all", kind: "all", q: "" };

// ------------------------------------------------------------------ theme
const THEMES = ["system", "light", "dark"] as const;
let theme: (typeof THEMES)[number] = "system";
try {
  const saved = localStorage.getItem("tk-theme");
  theme = THEMES.find((t) => t === saved) ?? "system";
} catch { /* private mode */ }
function applyTheme() {
  if (theme === "system") delete document.documentElement.dataset.theme;
  else document.documentElement.dataset.theme = theme;
  $("theme").textContent = `Theme: ${theme}`;
  try { localStorage.setItem("tk-theme", theme); } catch { /* ignore */ }
}
$("theme").addEventListener("click", () => { theme = THEMES[(THEMES.indexOf(theme) + 1) % THEMES.length]!; applyTheme(); });
applyTheme();

// ------------------------------------------------------------------ scenes
const SCENE_TEXT: Record<string, string> = {
  town: "Town square: village modules placed on a procedurally generated floor plan",
  forest: "Forest clearing: a procedural cave map planted with the nature kit",
  camp: "Camp: a procedural trail lined with camp props",
};
function showScene(name: string) {
  const img = $<HTMLImageElement>("cover");
  img.src = `${base}assets/scenes/${name}.webp`;
  img.alt = SCENE_TEXT[name] ?? name;
  const s = catalog.scenes.find((x) => x.name === name);
  $("cover-cap").textContent = `${SCENE_TEXT[name] ?? name}${s ? ` · ${s.placements} placements` : ""}`;
  document.querySelectorAll<HTMLButtonElement>("#scene-tabs button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.scene === name)));
}
$("scene-tabs").replaceChildren(...catalog.scenes.map((s) => {
  const b = document.createElement("button");
  b.type = "button";
  b.className = "chip";
  b.dataset.scene = s.name;
  b.textContent = s.name[0]!.toUpperCase() + s.name.slice(1);
  b.addEventListener("click", () => showScene(s.name));
  return b;
}));
if (catalog.scenes.length) showScene(catalog.scenes[0]!.name);

// ------------------------------------------------------------------ filters + grid
function chips(id: string, key: "kit" | "kind", options: [string, string][]) {
  $(id).replaceChildren(...options.map(([value, label]) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "chip";
    b.textContent = label;
    b.setAttribute("aria-pressed", String(filter[key] === value));
    b.addEventListener("click", () => {
      filter[key] = value;
      $(id).querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      renderGrid();
    });
    return b;
  }));
}
chips("kits", "kit", [["all", "All kits"], ...Object.entries(KITS)]);
chips("kinds", "kind", [["all", "All"], ["prop", "Props"], ["module", "Modules"]]);
$<HTMLInputElement>("q").addEventListener("input", (e) => { filter.q = (e.target as HTMLInputElement).value; renderGrid(); });

function renderGrid() {
  const list = filterAssets(catalog.assets, filter);
  const s = stats(list);
  $("count").textContent = `${s.assets} assets · ${s.variants} variants · ${s.tris} triangles on average`;
  const empty = $("empty");
  empty.hidden = list.length > 0;
  empty.textContent = list.length ? "" : `No assets match these filters${filter.q ? ` and “${filter.q}”` : ""}. Try another word, or choose All kits and All.`;
  $("grid").replaceChildren(...list.map((a) => {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button";
    b.className = "card";
    const img = document.createElement("img");
    img.src = `${base}assets/thumbs/${a.variants[0]!.id}.webp`;
    img.alt = "";
    img.width = 256;
    img.height = 256;
    img.loading = "lazy";
    img.decoding = "async";
    const t = document.createElement("span");
    t.className = "title";
    t.textContent = a.title;
    const meta = document.createElement("span");
    meta.className = "meta";
    meta.textContent = `${KITS[a.kit]} · ${a.kind} · ${a.variants.length} variants · ${a.variants[0]!.tris[0]} triangles`;
    b.append(img, t, meta);
    b.addEventListener("click", () => void openViewer(a));
    li.append(b);
    return li;
  }));
}
renderGrid();

// ------------------------------------------------------------------ viewer
let mvLoaded: Promise<unknown> | null = null;
async function openViewer(a: Asset, variant = 0) {
  const dlg = $<HTMLDialogElement>("viewer");
  $("v-title").textContent = `${a.title} — ${a.asset}`;
  mvLoaded ??= import("@google/model-viewer");
  await mvLoaded;
  const v = a.variants[variant]!;
  const mv = document.createElement("model-viewer");
  mv.setAttribute("src", `${base}assets/glb/${v.id}.glb`);
  mv.setAttribute("alt", `${a.title}, variant ${v.variant}`);
  mv.setAttribute("camera-controls", "");
  mv.setAttribute("auto-rotate", "");
  mv.setAttribute("shadow-intensity", "0.7");
  mv.setAttribute("camera-orbit", "45deg 60deg auto");
  $("mv-slot").replaceChildren(mv);
  $("variants").replaceChildren(...a.variants.map((x, k) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "chip";
    b.textContent = `Variant ${x.variant}`;
    b.setAttribute("aria-pressed", String(k === variant));
    b.addEventListener("click", () => void openViewer(a, k));
    return b;
  }));
  const facts: [string, string][] = [
    ["Kit", `${KITS[a.kit]} (${a.kit}) · ${a.kind}`],
    ["Seed", String(v.seed)],
    ["Parameters", Object.entries(v.params).map(([k, x]) => `${k}=${x}`).join(", ")],
    ["Triangles", v.tris.map((t, k) => `LOD${k} ${t}`).join(" · ")],
    ["Size", `${v.bounds.map((x) => x.toFixed(2)).join(" × ")} m`],
    ["Geometry hash", v.hash],
  ];
  $("facts").replaceChildren(...facts.flatMap(([k, x]) => {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = x;
    return [dt, dd];
  }));
  const dl = $<HTMLAnchorElement>("download");
  dl.href = `${base}assets/glb/${v.id}.glb`;
  dl.textContent = `Download ${v.id}.glb`;
  if (!dlg.open) dlg.showModal();
}

$("snippet").textContent = SNIPPET;
{
  const all = stats(catalog.assets);
  $("intro").textContent = `${all.assets} free low-poly assets and ${all.variants} seeded variants for Godot, Unity and Unreal. Each one is rebuilt from a Python script and a seed. Models CC0, free for any use.`;
}
$("ver").textContent = `v${catalog.version} · Blender ${catalog.blender}`;
