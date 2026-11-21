# Roadmap

| When | Item |
|---|---|
| Now (1.0) | 64 assets, 192 variants, 3 scenes, Godot verified, gallery |
| Next | Unity 6 URP and UE 5.8 import verification on the engine runner; style review by Miguel |
| Next | Second build on the latest stable Blender (R5 §7) and hashes compared with 4.5 LTS |
| Next | Gable ends and slope roofs in the town composition; road and river modules |
| Later | Wind-ready foliage cards, more kits from the paid line (private) |
| Later | Gallery tag chips (review AR-13); optional bevel on prisms (ADR-0013) |

## Portability
Pure-Python geometry works in any Python 3.11+; only export and render need Blender. Outputs are
glTF 2.0 and FBX, usable in any engine.
