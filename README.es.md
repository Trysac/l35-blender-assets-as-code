# Trysac Low-Poly Sampler

**Cada asset es un script de Python: regenéralo, recolóralo, extiéndelo.**

[Read in English](README.md) · [Galería](https://lowpoly.josemiguelgomez.dev) · [Guía de estilo](docs/style-guide.md) · [Contrato de generadores](docs/generator-contract.md)

![Plaza del pueblo compuesta desde una planta de Seedworks](docs/img/scene-town.webp)

<img src="docs/img/gallery-light.png" alt="Galería, tema claro" width="49%"> <img src="docs/img/gallery-dark.png" alt="Galería, tema oscuro" width="49%">

<img src="docs/img/gallery-mobile-light.png" alt="Galería en el móvil, tema claro" width="24%"> <img src="docs/img/gallery-mobile-dark.png" alt="Galería en el móvil, tema oscuro" width="24%">

## Qué contiene
- **64 assets y 192 variantes publicadas**: 24 módulos de entorno en rejilla de 2 m (3 m por
  planta) y 40 props, en tres kits combinables: naturaleza (`NAT`), pueblo de sierra (`SIE`) y
  campamento (`CMP`).
- Por variante: `glb` por LOD, `fbx` con LOD0–LOD2 y colisión `UCX_`, previsualización, miniatura
  y entrada en `manifest.json` con semilla, parámetros, hash de geometría y SHA-256 de cada archivo.
- Un único material y un **atlas de paleta** de 256 × 256: cambias el atlas y se recolorea todo.
- Tres **escenas de muestra** montadas con layouts de Seedworks (L34): pueblo, claro de bosque y
  campamento, exportadas a glb, escenas de Godot y un JSON de colocación para Unity y Unreal.

## Cifras
| Métrica | Valor |
|---|---|
| Variantes que pasan todas las validaciones | 192/192 |
| Validador glTF de Khronos | 286 archivos, 0 errores, 0 advertencias |
| Importación real en Godot 4.7.2 | 192 modelos y 3 escenas, 0 errores |
| Determinismo | dos compilaciones limpias dan bytes idénticos |
| Tamaño del pack | 4,9 MB comprimido (presupuesto 25 MB) |

## Inicio rápido
```bash
node tools/task.mjs setup   # Blender 4.5 LTS y Godot 4.7 portables en .tools/, entorno Python, galería
node tools/task.mjs ci      # = make ci: valida, compila, exporta, importa en Godot, prueba la galería
```

Licencia: modelos **CC0 1.0**, código **MIT**. Sin modelos de terceros ni generadores de mallas por
IA; la geometría la generan scripts de Python escritos con agentes de programación.
