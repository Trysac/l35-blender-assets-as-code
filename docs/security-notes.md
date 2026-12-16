# Security notes (2026-12-16 closure)

| Scanner | Result |
|---|---|
| gitleaks (full history, 22 commits) | no leaks |
| osv-scanner (`requirements-dev.txt`, `site/package-lock.json`) | 1 high found: `ws` 8.21.0 (GHSA-37g9-w4hg-h9qr, dev only, pulled by wrangler/miniflare). Fixed with `overrides` in `site/package.json` to `ws` 8.23.3; `npm audit` clean |
| `make ci` audit step | npm: 0 high, `pip check` ok |
| semgrep (p/security-audit, p/python, p/typescript) | 2 findings, justified below |
| trivy | not run: not installed on this PC (Miguel's item) |

## Justified
- semgrep `detect-child-process` in `tools/task.mjs` and `scripts/deploy.mjs`: developer task runner and deploy script; the command is always a literal chosen in the script, no external input reaches it, and neither is shipped with the asset packs or the gallery.
- `make help` was broken by a literal line break inside the awk `printf` (the Makefile failed with "missing separator"); fixed to `\n`. Every target of `make` was affected.

Employer-term scan: only `utp` and non-Miguel emails were checked. All 22 commits use `jmgomezsac@gmail.com`.
