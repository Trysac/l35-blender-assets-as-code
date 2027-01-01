# ADR-0010 — Engine verification: Godot automated now, Unity and Unreal on the runner

- Status: accepted · Date: 2026-11-21

## Context
R5 §6/§7 ask for real imports in Unity 6 URP and UE 5.8 (on Miguel's runner) and a Godot smoke test.

## Decision
`tools/godot_smoke.py` imports the Godot package into a fresh project with headless Godot 4.7.2 and
instantiates every model and the three scenes (part of `make ci`). The Unity editor importer and the
Unreal Python import script are written from the engines' documented APIs and shipped in the zips,
marked unverified until the runner runs them (`needs-miguel`).

## Consequences
One engine verified automatically; two pending with exact instructions in the handoff.

## Update 2027-01-01
Both importers were run in real projects (Unity 6000.3.27f1 with URP, Unreal Engine 5.8.4). Both had
defects that the documented APIs did not show: Unity placed 200 of the 205 `town` objects wrongly and
used the built-in shader under URP; Unreal merged LODs and hull into one mesh in 78 models, and left
every model without collision or palette material. They are fixed and every model and placement now
matches the source. The engines stay outside `make ci`. Figures and known limits:
`evidence/2027-01-01/`.
