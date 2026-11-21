# Third-party software

| Component | Used for | Licence | Shipped in the pack? |
|---|---|---|---|
| Blender 4.5 LTS | headless conversion, export (bundled glTF and FBX exporters), previews | GPL-3.0-or-later | no (tool only; outputs are not covered by the GPL) |
| Godot 4.7 | import smoke test | MIT | no |
| pytest, pytest-cov, coverage, ruff, jsonschema | tests and lint | MIT / Apache-2.0 | no |
| Vite, TypeScript, Vitest, Playwright, axe-core, gltf-validator | gallery build and tests, glTF validation | MIT / Apache-2.0 / MPL-2.0 | no |
| `@google/model-viewer` | 3D viewer in the gallery | Apache-2.0 | in the gallery bundle only |

No third-party model, texture, palette, HDRI or kitbash is used. Palettes, generators, layouts and
scenes are original. Layouts come from Seedworks (L34, same author).
