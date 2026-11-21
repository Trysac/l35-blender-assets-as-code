# ADR-0006 — Local gates instead of GitHub Actions

- Status: accepted · Date: 2026-11-21

## Context
L35 §6 planned a public CI with a cached Blender tarball; the protocol forbids workflows (no
minutes) and asks for `make ci` with a pre-push hook.

## Decision
`tools/task.mjs` (behind `make`) runs ruff, pytest with a coverage gate, the Blender build, the
validator (including Khronos), the release zips, the Godot import, the site checks, gitleaks and
the audits; `make e2e` runs Playwright + axe + Lighthouse; `make eval` builds twice and compares
hashes and glb bytes. Each run appends to `devlog/ci.jsonl`.

## Consequences
Full gate in about 1.5 minutes on the laptop; Unity/Unreal imports remain on the engine runner.
