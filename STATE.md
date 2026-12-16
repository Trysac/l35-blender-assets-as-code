# Trysac Low-Poly Sampler — state

## Estado: CERRADO EN CÓDIGO (2026-12-16)

## Falta (Miguel)
- [ ] Revisión de estilo de 10 capturas aleatorias (objetivo >= 4/5) y referencias de silueta — `odd/tasks/b5-release.md` T5, T6 — juicio visual de Miguel
- [ ] Importar en Unity 6 URP y Unreal 5.8 — `odd/tasks/b4-engines.md` T3, T4 — requiere los motores, que no están en este PC
- [ ] Cloudflare token y dominio para la galería — `make deploy` con `CLOUDFLARE_*` y `PORTFOLIO_DOMAIN` — credenciales y dominio de Miguel
- [ ] Fichas de tienda (itch.io, Fab, Asset Store) — `odd/tasks/b5-release.md` T7 — cuentas de Miguel
- [ ] Última Blender estable, payload de Resonar y plantilla Data Asset de Unreal — `odd/tasks/b5-release.md` T8, T10 — requiere Blender más nuevo y Unreal
- [ ] Visibilidad: el repo es PÚBLICO y se deja así — `portfolio.yaml` ya dice `visibility: public` con `links.repo`; STATE.md decía 'private repository' (obsoleto) — cualquier cambio es decisión de Miguel
- [ ] Revisión independiente (diff-reviewer) — la lanza el agente padre — un subagente no puede lanzar otros
- [ ] CI Linux — ejecutar `make ci` en Linux — este PC no tiene WSL con Ubuntu
- [ ] trivy — instalar y ejecutar `trivy fs .` — no está instalado en este PC
- [ ] Lista de términos del empleador en el historial — buscar con la lista del `.env` del portafolio (no se lee) — solo Miguel la tiene (aquí solo se comprobó `utp` y emails distintos de Miguel)


Last update: 2026-11-22 (v1.0.3: gallery CSP allows Cloudflare Web Analytics; v1.0.2: gallery live at https://lowpoly.josemiguelgomez.dev)
Phase: F6 — v1.0.0 built and validated; waiting on Miguel for style review, engines and publishing

## Waiting on Miguel
- Style review of 10 random captures, target >= 4/5 (since 2026-11-21; ref odd/tasks/b5-release.md T5)
- Silhouette references for R5 §8 (since 2026-11-21; ref odd/tasks/b5-release.md T6)
- Unity 6 URP and UE 5.8 import on the engine runner (since 2026-11-21; ref odd/tasks/b4-engines.md T3, T4)
- Cloudflare token + domain to deploy the gallery (since 2026-11-21; ref odd/tasks/b4-engines.md T6)
- Repository visibility and store listings (itch.io, Fab, Asset Store) (since 2026-11-21; ref odd/tasks/b5-release.md T7)
- Latest stable Blender run, Resonar release payload, Unreal Data Asset template (since 2026-11-21; ref odd/tasks/b5-release.md T8, T10; b4-engines.md T7)

## Blocked
none

## Next step
- Miguel: docs/handoff/miguel-checklist.md (reviews first, then engines and publishing).

## Blocks
| Block | Content | Status | Verify |
|---|---|---|---|
| B1 | tk_assets, palette, checks, pipeline, validation | done | `node tools/task.mjs test` |
| B2 | NAT kit: 22 assets | done (66 variants) | `python tools/cli.py check` |
| B3 | SIE and CMP kits: 42 assets | done (126 variants) | `python tools/cli.py check` |
| B4 | Engine exporters, Godot import test, release zips | done (Unity/Unreal verification needs-miguel) | `node tools/task.mjs godot` |
| B5 | Sample scenes, gallery, docs, reviews, v1.0.0 | done | `node tools/task.mjs ci` |
