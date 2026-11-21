# ADR-0003 — `variants.yaml` written in the JSON subset of YAML

- Status: accepted · Date: 2026-11-21

## Context
R5 §3.4 asks for `variants.yaml` per asset. The Python bundled with Blender has no YAML library and
the contract forbids third-party add-ons and downloads during the build.

## Decision
Variant files keep the `.variants.yaml` name and are valid YAML 1.2 written in its JSON subset;
they are parsed with `json` everywhere.

## Consequences
No dependency inside Blender; editors still highlight them as YAML; comments are not allowed.
