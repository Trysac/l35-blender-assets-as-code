# ADR-0013 — Spec deviations recorded after the architecture review

- Status: accepted · Date: 2026-11-21

## Context
The independent architecture review (docs/reviews/architecture.md, AR-5 to AR-9, AR-14) found
choices that differ from L35 §3/§5 and R5 §3/§7/§13 with no record.

## Decision
- **API names.** The L35 §3 names map to: `uv_to_palette` → `Palette.uv`, `make_lods` →
  `Asset.lods`, `make_collision` → `tk_assets.blender.collision_mesh`, `apply_and_clean` →
  `Mesh.compact` plus the geometry checks. No alias layer: one name per concept keeps the
  generator contract short (docs/generator-contract.md).
- **Budgets.** R5 §3's per-asset `tri_budget` tuple is replaced by a size class (`small`, `medium`,
  `large`, `module`) whose budgets live in `tk_assets.meta.BUDGETS`; a generator cannot exceed its
  class silently.
- **No bevel.** The prism has no bevel option: one-segment bevels triple the triangle count of small
  props and read as noise at the target camera distance. It can be added later as an opt-in.
- **Forest scene.** The forest uses an L34 `cave.cellular` layer (floor cells become clearings,
  wall cells trees and rocks). It is the only L34 generator that yields an organic open area;
  `floorplan` and `td_route` remain the town and camp sources.
- **CLI.** `export` (build without previews) and `preview` (one asset with previews) are thin
  aliases of `build` in `tools/cli.py`.
- **Latest stable Blender** (R5 §7), the **Unreal per-kit Data Asset template** (u801) and the
  **Resonar `project-release.v1` payload** (R5 §13) need Miguel's runner or accounts: they are
  `needs-miguel` rows (odd/tasks/b4-engines.md T7, b5-release.md T8 and T10), not dropped.

## Consequences
The spec and the code can be compared one-to-one through this record; the handoff lists the three
pending items.
