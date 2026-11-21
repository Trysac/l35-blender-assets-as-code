# ADR-0011 — Faces sample a tone row of the palette cell

- Status: accepted · Date: 2026-11-21

## Context
R5 §2: the UVs of each face fall in the centre of a cell. Each cell is a vertical gradient that would
otherwise be unused.

## Decision
The UV sits at the horizontal centre of the cell and on one of three rows chosen from the face
normal (top 4 px, side 8 px, bottom 12 px), always at least 3 px from the cell edge. Validation
checks the 3 px margin on every exported UV.

## Consequences
A soft top-light shading baked into the colour, no bleeding, still one draw call per batch.
