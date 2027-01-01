# Trysac Low-Poly Sampler

**Every asset is a Python script — regenerate, recolour, extend.**

[![validate](https://img.shields.io/badge/gltf--validator-0%20errors%20·%200%20warnings-3f6f4a)](docs/evaluation/methodology.md)
[![godot](https://img.shields.io/badge/Godot%204.7-import%20ok-3f6f4a)](tools/godot_smoke.py)
[![determinism](https://img.shields.io/badge/two%20builds-identical%20bytes-3f6f4a)](evidence/)
[![license](https://img.shields.io/badge/models-CC0%20·%20code%20MIT-blue)](LICENSE-ASSETS)

[Leer en español](README.es.md) · [Gallery](https://lowpoly.josemiguelgomez.dev) · [Style guide](docs/style-guide.md) · [Generator contract](docs/generator-contract.md) · [Recipes for agents](docs/recipes/)

![Town square composed from a Seedworks floorplan](docs/img/scene-town.webp)

<img src="docs/img/gallery-light.png" alt="Gallery, light theme" width="49%"> <img src="docs/img/gallery-dark.png" alt="Gallery, dark theme" width="49%">

<img src="docs/img/gallery-mobile-light.png" alt="Gallery on a phone, light theme" width="24%"> <img src="docs/img/gallery-mobile-dark.png" alt="Gallery on a phone, dark theme" width="24%">

| ![](docs/img/sheet-nat.webp) | ![](docs/img/sheet-sie.webp) | ![](docs/img/sheet-cmp.webp) |
|---|---|---|
| `NAT` nature (22) | `SIE` highland village (26) | `CMP` camp (16) |

## What's in the pack
- **64 assets, 192 published variants**: 24 environment modules on a 2 m grid (3 m per storey)
  and 40 props, in three kits that combine.
- Per variant: `glb` (glTF 2.0, Y up) per LOD, `fbx` with LOD0–LOD2 and `UCX_` collision,
  a 512 px preview and a WebP thumbnail, and an entry in `manifest.json` (`asset-manifest.v1`:
  parameters, seed, geometry hash, triangles per LOD, bounds, pivot, collision, SHA-256 of every
  file, provenance `procedural-code`).
- One material and one 256 × 256 **palette atlas** for the whole pack: swap the atlas and the
  pack is recoloured (default, autumn and night palettes included).
- Three **sample scenes** built from [Seedworks](https://github.com/Trysac/l34-procgen-core)
  layouts — a town from `building.floorplan`, a forest clearing from `cave.cellular`, a camp along a
  `path.td_route` trail — exported as glb, Godot `.tscn` and a placement JSON for Unity/Unreal.
- Zips per engine: Godot 4 (3.5 MB), Unity 6 URP (4.6 MB), Unreal 5 (4.6 MB), source (0.2 MB).

## Every asset is a Python script
```python
@dataclass(frozen=True)
class P(Params):
    height_m: float = rng_field(6.0, 3.0, 9.0)
    tiers: int = rng_field(4, 2, 5)

META = AssetMeta(id="NAT_tree_pine", kit="NAT", kind="prop", size="large")

def build(p: P, seed: int, ctx) -> Mesh:
    rng = ctx.rng(seed)                   # PCG32 of R4 (same as Seedworks), never `random`
    m = Mesh()
    m.prism(p.height_m * 0.045, p.height_m * 0.3, ctx.detail(6, 4, 3), "wood_bark")
    ...                                   # stacked cone tiers jittered by rng; fewer facets per LOD
    return m
```
A variant is a name, a seed and a few numbers (`generators/NAT/tree_pine.variants.yaml`). The
geometry is built in pure Python, so it is **deterministic and hashable**: CPython 3.14 and
Blender's Python 3.11 produce the same 192 hashes, and two clean builds produce byte-identical glb
files.

## Key metrics
<!-- metrics:start -->
| Metric | Value | Evidence |
|---|---|---|
| Published variants passing geometry, UV, pivot, grid and budget checks | 192/192 | `make ci` |
| Khronos glTF validator | 286 files, 0 errors, 0 warnings, 0 infos | `make validate` |
| Real engine import (Godot 4.7.2, headless) | 192 models + 3 scenes, 0 errors | `make godot` |
| Real engine import (Unity 6000.3.27f1, URP) | 192 models + `town` (205 placements), all correct | `evidence/2027-01-01/unity-6000.3.json` |
| Real engine import (Unreal Engine 5.8.4) | 192 models + `town` (205 placements), all correct | `evidence/2027-01-01/unreal-5.8.json` |
| Determinism (two clean builds) | identical geometry hashes and glb bytes | `evidence/*/determinism.json` |
| Tests | 230 pytest (99 % of `tk_assets`) + 3 vitest + 4 Playwright (axe WCAG 2.2 AA) | `devlog/ci.jsonl` |
| Full build (192 variants, exports, previews) | ≈ 36 s on a 4-core laptop CPU, no GPU | `devlog/ci.jsonl` |
| Pack size | 4.9 MB of glb zipped (budget 25 MB) | `make validate` |
<!-- metrics:end -->

## Quick start
```bash
node tools/task.mjs setup        # Blender 4.5 LTS + Godot 4.7 portable in .tools/ (checksums), venv, site deps
node tools/task.mjs build        # = make build: 192 variants + 3 scenes into dist/
node tools/task.mjs ci           # = make ci: lint, pytest, build, validate, release, Godot import, site, security
python tools/cli.py build NAT_tree_pine --variant b   # one asset
cd site && npm run dev           # gallery on http://127.0.0.1:23500
```

## Import
- **Godot 4:** copy `TrysacSampler/` from the Godot zip into `res://`; open `Scenes/town.tscn`.
- **Unity 6 URP:** copy `TrysacSampler/` into `Assets/`; the editor importer sets collisions, LOD
  groups and the palette material; *Trysac → Build Sampler Prefabs*.
- **Unreal 5:** run `import_trysac_sampler.py` from the editor (FBX + LODs + UCX, Nanite off).
Both importers are verified in Unity 6000.3 (URP) and Unreal Engine 5.8 (`evidence/2027-01-01/`).
The published zips up to v1.0.4 still carry the earlier importers; use `engines/` from `main` until
the next release.

## How it is built
```mermaid
flowchart LR
  gen["generators/*.py<br/>params + seed"] --> mesh["tk_assets.Mesh<br/>pure Python, hashed"]
  mesh --> checks["checks: watertight · normals · pivot · 2 m grid · budgets · UVs"]
  checks --> bl["Blender 4.5 (headless)<br/>palette UVs · UCX · glb/fbx · Workbench previews"]
  bl --> val["validate.py + Khronos gltf-validator"]
  val --> rel["zips per engine · manifest.json"]
  l34["Seedworks layouts (L34)"] --> comp["compose: town · forest · camp"] --> rel
  rel --> godot["Godot 4.7 import test"]
  rel --> site["gallery (model-viewer)"]
```
How long it took, what failed and what it cost: [development report](docs/development-report.md).

## Licence
Models, textures, palettes, previews and scenes: **CC0 1.0** ([LICENSE-ASSETS](LICENSE-ASSETS)).
Code: **MIT** ([LICENSE](LICENSE)). No third-party models, textures or kitbash; no AI mesh
generators. The geometry is generated by Python scripts written with AI coding agents.

*This free sampler shows the art standard of the Trysac Kits for Unity and Unreal: the same
pipeline, with the full art and finished games.*

## How to verify

```sh
make setup   # Blender 4.5.16 and Godot in .tools/ (pinned, hash-checked), Python venv, site deps
make ci      # ruff, pytest (230), build 192 variants, compose, validate, release zips, Godot smoke,
             # gallery checks and tests, devlog, gitleaks, audit (about 1.5 min once set up)
```

Result on 2026-12-16 (Windows, main PC): all steps ok. Unity 6 and Unreal 5.8 imports are not part
of this check (they need the engines); they were verified by hand on 2027-01-01.
