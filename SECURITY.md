# Security policy

- The build executes only the repository's own Python inside Blender with `--factory-startup`;
  auto-execution of scripts embedded in .blend files is disabled and no .blend file is versioned
  (L35 §8). No network access during the build.
- Downloaded tools (Blender, Godot) are pinned and verified by SHA-256/SHA-512 before extraction.
- Release zips contain only models, textures, JSON, Markdown and engine scripts (no executables),
  each with a SHA-256 in `SHA256SUMS.txt`.
- The gallery is static, without inline scripts, with a strict CSP and no third-party requests.
- `gitleaks` runs in the pre-push gate; no secrets are needed to build.

Report vulnerabilities privately to the repository owner. Threat model:
[docs/security/threat-model.md](docs/security/threat-model.md).
