# Evaluation methodology

| Check | Command | Baseline |
|---|---|---|
| Geometry checks on every variant | `python tools/cli.py check` | 192/192 |
| pytest (tk_assets, pack, hashes, compose) | `make test` | 226 passed, coverage >= 85 % (98 %) |
| Hashes inside Blender equal `tests/hashes.json` | `make build` | 0 mismatches |
| Exported glb (structure, UV interior, tris, height, SHA-256) | `make validate` | 0 problems |
| Khronos gltf-validator | `make validate` | 0 errors, 0 warnings |
| Godot 4.7 headless import | `make godot` | 192 models, 3 scenes, 0 errors |
| Determinism (two clean builds) | `make eval` | identical geometry hashes and glb bytes |
| Gallery accessibility and quality | `make e2e` | axe 0 violations (light/dark), Lighthouse >= 95 |

Style quality (R5 §7: >= 4/5 on 10 random captures) is a human review (`needs-miguel`).
