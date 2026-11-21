# Architecture and spec review — resolutions

Reviewer: independent agent, read-only, at `87ec721`. Verdict: product largely conforming (64
assets, 192 variants, pure-Python geometry with a thin Blender adapter); protocol §9 closure not
ready at that commit.

| ID | Sev | Finding | Resolution |
|---|---|---|---|
| AR-1 | High | No tag, no `docs/reviews/`, no development report | Fixed: this folder, `docs/development-report.md`, tag `v1.0.0` after the green gate |
| AR-2 | High | The only CI record was a ruff failure | Fixed: green `ci`, `e2e` and `eval` recorded in `devlog/ci.jsonl`, evidence in `evidence/2026-11-21/` |
| AR-3 | High | `sessions.jsonl` and `phases.jsonl` empty | Fixed: session (ccusage) and phases recorded; cost per asset in the development report |
| AR-4 | Medium | README and `portfolio.yaml` cite missing evidence | Fixed: dated evidence committed |
| AR-5 | Medium | CLI without `export` and `preview` | Fixed: both commands in `tools/cli.py` (ADR-0013) |
| AR-6 | Medium | API names, `tri_budget` and no bevel without an ADR | Recorded in ADR-0013 |
| AR-7 | Medium | Forest from `cave.cellular` without an ADR | Recorded in ADR-0013 |
| AR-8 | Medium | Unreal Data Asset template (u801) not tracked | needs-miguel: `odd/tasks/b4-engines.md` T7, handoff item 12 |
| AR-9 | Medium | Latest-stable Blender run marked dropped | needs-miguel: `odd/tasks/b5-release.md` T8, handoff item 10 |
| AR-10 | Low | `grid_fit` lets any span up to 1 m pass; storey height not checked | Accepted: thin edge elements (walls, fences, balconies) sit on grid lines; storey height is fixed by `Context.floor_h` and visible in the scenes |
| AR-11 | Low | Reference to the missing `tools/apng.py` | Fixed |
| AR-12 | Low | Test count drift (226 vs 229) | Fixed: README states 230 pytest from the gate |
| AR-13 | Low | No tag filter in the gallery | Accepted for v1.0.0: search matches tags; tag chips on the roadmap |
| AR-14 | Low | Resonar `project-release.v1` absent | needs-miguel: `odd/tasks/b5-release.md` T10, handoff item 11 |
| AR-15 | Low | `tk_assets/blender.py` outside coverage | Accepted: every build runs it, then the Khronos validator and the Godot import check its output |
| AR-16 | Info | Deferred items correctly recorded | — |
