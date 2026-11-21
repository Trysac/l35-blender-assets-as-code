# ADR-0004 — Portable Blender 4.5 LTS and Godot 4.7 in `.tools/`

- Status: accepted · Date: 2026-11-21

## Context
The laptop had neither; the protocol forbids global installs.

## Decision
`tools/bootstrap.mjs` downloads the official zips and verifies them: Blender 4.5.16 LTS (SHA-256
from blender.org) and Godot 4.7.2 (SHA-512 from the release). Blender runs headless with
`--factory-startup`; scripts embedded in .blend files are disabled and no .blend is versioned.

## Consequences
The pipeline targets Blender 4.5 LTS, the minimum of R5 §7. The second run on the latest stable
Blender (R5 §7) is pending (`odd/tasks/b5-release.md`).
