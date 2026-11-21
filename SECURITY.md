# Security policy

- The build executes only the repository's own Python inside Blender with `--factory-startup` and
  `--offline-mode`; auto-execution of scripts embedded in .blend files is disabled and no .blend
  file is versioned (L35 §8). The build makes no network requests.
- Downloaded tools (Blender, Godot) are pinned and verified by SHA-256/SHA-512 before extraction.
  The deploy tool (wrangler) is pinned in `site/package-lock.json` and run from `node_modules`.
- Release zips contain models, textures, JSON and Markdown; the engine zips add the committed
  importer scripts (`.cs`, `.py`) and the source zip carries the generator code. Nothing is an
  executable binary. Engine scripts and source files are read from the commit at `HEAD`, never from
  the working tree, and every zip has a SHA-256 in `SHA256SUMS.txt`.
- `tools/release.py` refuses to package when a variant failed its checks or a file no longer
  matches the SHA-256 recorded in the manifest.
- The gallery is static, without inline scripts, with a strict CSP and no third-party requests.
  Styles allow `'unsafe-inline'` because `<model-viewer>` injects its own styles (accepted risk).
- `gitleaks` runs in the pre-push gate (`make ci`); no secrets are needed to build.

Report vulnerabilities privately to the repository owner. Threat model:
[docs/security/threat-model.md](docs/security/threat-model.md); review:
[docs/reviews/security.md](docs/reviews/security.md).
