# ADR-0007 — Static previews + WebP thumbnails; interactive viewer instead of turntable files

- Status: accepted · Date: 2026-11-21

## Context
R5 §4 asks for `previews/<id>.png` and `previews/<id>_turn.webp` (24-frame turntable). Blender
cannot write animated WebP, and 4 608 extra renders would multiply the build time on a low-power
laptop.

## Decision
512 px Workbench preview (PNG) + 256 px WebP thumbnail per variant; the gallery shows every variant
in `<model-viewer>` with auto-rotate (an interactive turntable). `tools/run.py --turntable` can still
render the 24 frames when needed.

## Consequences
The build stays under 40 s; the README uses static contact sheets instead of a GIF (video/GIF work
is phase F7).
