# Threat model (STRIDE)

**Assets:** integrity of the published models and zips, the build machine, visitors of the gallery.

| STRIDE | Threat | Mitigation | Status |
|---|---|---|---|
| Tampering | Malicious content inside a .blend run by Blender | no .blend versioned; `--factory-startup --offline-mode`; auto-run of embedded scripts disabled | done |
| Tampering | Compromised Blender/Godot download | official URLs pinned with SHA-256/SHA-512 | done |
| Tampering | A zip differs from what was validated | release gated on manifest checks + file SHA-256; fixed timestamps and Unix attributes; `SHA256SUMS.txt`; `make eval` packs twice and compares | done |
| Tampering | Uncommitted or untracked files shipped | engine and source zips read blobs from `HEAD` (allow-listed extensions for engines) | done |
| Tampering | Crafted scene JSON injects nodes into `.tscn` | names validated against `^[A-Za-z0-9_]+$` before writing | done |
| Info disclosure | Secrets in the repository or zips | gitleaks in pre-push (narrow allowlist: placeholders, Lighthouse reports) | done |
| DoS | Huge or malformed models crash engines | budgets, Khronos validator 0/0, Godot import test | done (Unity/Unreal pending) |
| XSS / clickjacking | Gallery | no inline script, `textContent` only, strict CSP, `frame-ancestors 'none'`; styles `'unsafe-inline'` for model-viewer | done (accepted: inline styles) |
| Supply chain | npm/pip dependencies | lockfile, `npm audit` (high) and `pip check` in `make ci`; wrangler pinned; only model-viewer ships in the bundle | done |

Accepted risks (see [docs/reviews/security.md](../reviews/security.md)): SR-5 the generators are
trusted code run by Blender with full user rights (no sandbox; only repository code is executed);
SR-6 the release zips are not signed (SHA-256 sums only; signing would need a key Miguel holds).

Not applicable: no users, accounts, server or model calls at runtime.
