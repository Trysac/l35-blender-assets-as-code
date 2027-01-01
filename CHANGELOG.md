# Changelog

## [Unreleased]
Engine importers and one gallery build dependency. Models and hashes unchanged.
### Fixed
- Unity importer: sample scenes placed objects with the wrong axes (5 of 205 right in `town`), and the
  material used the built-in shader under URP.
- Unreal importer: LODs and collision hull were merged into LOD 0 in 78 models, no model had collision,
  and the palette material was not created. Running it twice no longer adds a material slot.
- Gallery tooling: `ws` pinned to 8.23.4 (GHSA-25qv-j4h4-x525, GHSA-8862-65x6-997w).
### Added
- Evidence of both imports in real engines (`evidence/2027-01-01/`).
### Known limits
- `SM_NAT_terrain_ramp_a` LOD0 has two zero-area triangles in its side skirt (invisible).
- The capsule hull of 23 assets can stand up to 1.13 m away from the visible surface.

## [1.0.3] — 2026-11-22
Gallery CSP only. Assets, scripts and hashes unchanged.
### Fixed
- The gallery CSP (`site/public/_headers`) allows Cloudflare Web Analytics, the cookieless beacon that Cloudflare Pages
  injects into every page: `script-src` adds `https://static.cloudflareinsights.com` and `connect-src` adds
  `https://cloudflareinsights.com`. Nothing else is loosened. The released v1.0.2 gallery was redeployed with only
  `_headers` replaced (no Blender 4.5 rebuild).

## [1.0.2] — 2026-11-22
Gallery deployed. Assets, scripts and hashes unchanged.
### Added
- Live gallery at https://lowpoly.josemiguelgomez.dev (Cloudflare Pages project `lowpoly-sampler`),
  linked from `portfolio.yaml` and the repository homepage.

## [1.0.1] — 2026-11-21
UI/UX audit of the gallery ([report](docs/reviews/ux-audit-2026-11-21.md)). Assets, scripts and
hashes unchanged.
### Fixed
- Accessible names match the visible text on the 64 cards and the theme button; e2e axe now
  includes `wcag21a` and checks the open 3D viewer.
- The code sample takes keyboard focus; every control is at least 44 × 44 px.
- Scene switcher uses toggle buttons instead of tabs without tab behaviour.
### Added
- Value proposition and "Browse the assets" button; empty state for searches with no match.
### Changed
- Two-column grid on phones; plain-language scene captions and counts; README gallery captures
  in light and dark, desktop and mobile.

## [1.0.0] — 2026-11-21
### Added
- `tk_assets` 1.0.0: PCG32 of R4 (same vectors as Seedworks), pure-Python low-poly mesh builder,
  primitives and shapes, palette atlas (default, autumn, night), generator contract, checks,
  sample-scene composition from L34 layouts.
- 64 assets / 192 variants: NAT (6 modules, 16 props), SIE (14 modules, 12 props), CMP
  (4 modules, 12 props), with LODs, UCX collision, previews and thumbnails.
- Pipeline: Blender 4.5 LTS headless build, glb/fbx export, `asset-manifest.v1`, validator with
  Khronos gltf-validator, release zips per engine, Godot 4.7 headless import test, determinism
  evaluation (two builds, identical bytes).
- Sample scenes: town, forest, camp (glb, Godot `.tscn`, placement JSON).
- Engine integrations: Godot package, Unity 6 URP editor importer, Unreal 5 Python import script.
- Gallery: filters, lazy `<model-viewer>`, variant explorer, scene covers.

### Changed after the independent reviews
- Lower LODs keep the LOD0 layout and pivot; every geometry check runs on every LOD, including
  per-shell volume, n-gon planarity and per-triangle area (docs/reviews/code.md).
- Release zips are packed from `HEAD`, refuse variants that failed their checks and are
  byte-identical when packed twice; `cli.py export` and `preview` commands; wrangler pinned.

### Public API (`tk_assets`)
`Mesh`, `Xf`, `Params`, `rng_field`, `AssetMeta`, `Context`, `Pcg32`; `tk_assets.shapes`;
`tk_assets.checks`; `tk_assets.registry.discover`; `tk_assets.compose`.
