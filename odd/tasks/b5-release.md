# B5 — Scenes, gallery, docs and release

Objective: sample scenes, gallery, documentation, reviews and v1.0.0.
Branch: `main`
Delivery: tag v1.0.0 (repository private)
Runner: `node tools/task.mjs ci`

## Specs
- S1 R5 §7 sample scenes from L34 layouts
- S2 R5 §12 README, docs, recipes, gallery
- S3 protocol §9 reviews and release

## Tasks
| ID | Task | Specs | Route | Status | Commit |
|---|---|---|---|---|---|
| T1 | Town, forest, camp from L34 layouts | S1 | inline | done | 5aec426 |
| T2 | Gallery with model-viewer, Playwright + axe + Lighthouse | S2 | inline | done | 5e23c05 |
| T3 | README EN/ES, style guide, contract, recipes, ADRs | S2 | inline | done | |
| T4 | Three independent reviews (code, security, architecture) and fixes | S3 | delegated | done (docs/reviews/) | |
| T5 | Style review >= 4/5 | S2 | user | needs-miguel (handoff item 1) | |
| T6 | Silhouette references | S2 | user | needs-miguel (handoff item 2) | |
| T7 | Repository visibility and store listings | S3 | user | needs-miguel (handoff items 5, 9) | |
| T8 | Build on the latest stable Blender and compare hashes | S3 | user | needs-miguel (runner: `BLENDER=<latest> node tools/task.mjs eval`, handoff item 10) | |
| T9 | Video "Claude Code adds a prop" and 40 s trailer | S2 | user | needs-miguel (phase F7) | |
| T10 | Resonar `project-release.v1` payload (R5 §13) | S3 | user | needs-miguel (handoff item 11) | |
