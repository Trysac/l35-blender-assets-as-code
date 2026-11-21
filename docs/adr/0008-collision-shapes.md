# ADR-0008 — Collision: box or 8-sided prism

- Status: accepted · Date: 2026-11-21

## Context
R5 §4: box, capsule or convex hull (at most 64 vertices).

## Decision
`box` for boxy props and modules, an 8-sided prism (16 vertices) for round props (`capsule` in the
metadata). A real convex hull is not needed for these shapes; it can be added to
`tk_assets.blender.collision_mesh` later.

## Consequences
`UCX_SM_<id>_00` inside each FBX, convex for Unreal and Unity.
