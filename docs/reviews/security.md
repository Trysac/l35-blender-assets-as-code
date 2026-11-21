# Security review — resolutions

Reviewer: independent agent, read-only. Verdict: pass with minor fixes; no critical or high issue.
Verified controls: `--factory-startup`, script auto-run disabled, no `.blend` tracked, no network,
`eval`, pickle or `shell=True`; pinned and verified downloads; gallery without `innerHTML`; CSP
compatible with model-viewer; secrets ignored; npm lockfile.

| ID | Sev | Finding | Resolution |
|---|---|---|---|
| SR-1 | Medium | Deploy ran `npx --yes wrangler@4` (unpinned) with the Cloudflare token in its environment | Fixed: `wrangler` 4.166.0 exact in `site/devDependencies` (lockfile); deploy calls it with `npx --no-install` |
| SR-2 | Low | Engine zips swept `engines/<engine>/` with `rglob` | Fixed: committed files at `HEAD` with an extension allow-list (`.cs`, `.py`, `.md`) |
| SR-3 | Low | Source zip read working-tree bytes | Fixed: blobs from `HEAD`, NUL-separated listing |
| SR-4 | Low | Zip host and attributes depended on the OS; eval did not compare zips | Fixed: Unix host, 0644; `make eval` step `release-repro` packs twice |
| SR-5 | Low | `discover()` imports any `.py` under `generators/`, tracked or not | Accepted: generators are trusted repository code run with the user's rights; stated in the threat model |
| SR-6 | Low | pip transitive dependencies not hash-pinned | Accepted for a dev-only venv (nothing from it ships); `pip check` in the gate |
| SR-7 | Low | Broad and stale gitleaks allowlists | Fixed: `spec/` and `bench/` removed; evidence narrowed to Lighthouse reports |
| SR-8 | Info | Installed tools not re-verified after extraction | Accepted (requires local write access first) |
| SR-9 | Info | `.tscn` written from unescaped names | Fixed: names must match `^[A-Za-z0-9_]+$` |
| SR-10 | Info | model-viewer bundle references Draco/Basis decoder CDNs | Accepted: the pack ships uncompressed glb and the CSP blocks third-party fetches |

Documentation corrections applied to `SECURITY.md` and `docs/security/threat-model.md`: the source
zip contains build scripts; zips come from `HEAD`; Blender also runs with `--offline-mode`;
inline styles allowed for model-viewer; gitleaks scope; wrangler pinned; accepted risks listed.
