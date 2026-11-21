# Threat model (STRIDE)

**Assets:** integrity of the published models and zips, the build machine, visitors of the gallery.

| STRIDE | Threat | Mitigation | Status |
|---|---|---|---|
| Tampering | Malicious content inside a .blend run by Blender | no .blend versioned; `--factory-startup`; auto-run of embedded scripts disabled | done |
| Tampering | Compromised Blender/Godot download | official URLs pinned with SHA-256/SHA-512 | done |
| Tampering | A zip differs from what was validated | reproducible zips (fixed timestamps) + `SHA256SUMS.txt`; determinism eval | done |
| Info disclosure | Secrets in the repository or zips | gitleaks in pre-push; zips built from an allow-list | done |
| DoS | Huge or malformed models crash engines | budgets, Khronos validator 0/0, Godot import test | done (Unity/Unreal pending) |
| XSS / clickjacking | Gallery | no inline script, `textContent` only, strict CSP, `frame-ancestors 'none'` | done |
| Supply chain | npm/pip dependencies | lockfile, `npm audit` (high) and `pip check` in `make ci`; none shipped except model-viewer in the bundle | done |

Not applicable: no users, accounts, server or model calls at runtime.
