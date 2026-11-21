# B4 — Engines and release

Objective: packages per engine, verified imports, release zips.
Branch: `main`
Delivery: dist/release
Runner: `node tools/task.mjs release`

## Specs
- S1 L35 §5 packages per engine
- S2 R5 §6/§7 engine imports

## Tasks
| ID | Task | Specs | Route | Status | Commit |
|---|---|---|---|---|---|
| T1 | Release zips (godot, unity, unreal, source) + SHA256SUMS | S1 | inline | done | 5aec426 |
| T2 | Godot 4.7 headless import test | S2 | inline | done (192 models, 3 scenes, 0 errors) | 5aec426 |
| T3 | Unity 6 URP import verification | S2 | user | needs-miguel (engine runner, handoff item 6) | |
| T4 | UE 5.8 import verification | S2 | user | needs-miguel (engine runner, handoff item 7) | |
| T5 | Unitypackage and Fab packaging | S1 | user | needs-miguel (requires Unity/UE on the runner) | |
| T6 | Gallery deploy on Cloudflare Pages | S1 | user | needs-miguel (token + domain, handoff item 8) | |
| T7 | Unreal per-kit Data Asset template (u801) | S1 | user | needs-miguel (UE 5.8 on the runner, handoff item 12) | |
