# Code review — resolutions

Reviewer: independent agent, read-only, probe scripts outside the repository. Verdict: ship after
fixing CR-1 and CR-2. All published variants were probed at every LOD: no non-planar n-gons, no
zero-length edges, no swatch outside the palette, scenes reference only published variants.

| ID | Sev | Finding | Resolution |
|---|---|---|---|
| CR-1 | High | `NAT_rock_flat` re-centred after dropping its chip at LOD1: the rock jumped ~0.43 m between LODs | Fixed generically: `registry.Asset.build` records the XY centring offsets of LOD0 (`shapes.centre_base`, `centre_xy`) and replays them on lower LODs; every LOD is still grounded at z = 0. Test `test_lower_lods_keep_the_layout` |
| CR-2 | High | `blob()` drew per-vertex jitter from the parent stream, so later draws depended on the LOD | Fixed: `blob` and `lobes` use child streams seeded by a fixed number of parent draws; `lobes` plans the LOD0 cluster and `emit=` keeps the largest lobes (or one cluster blob). Hashes regenerated |
| CR-3 | Med | LOD1/2 skipped pivot, grid and loose-vertex checks | Fixed: `checks.lod_checks` (all checks; the prop contact centre only at LOD0, because lower LODs inherit its anchor) in `cli.py check`, `run.py` and `test_pack` |
| CR-4 | Med | Inverted inner shell, non-planar n-gons and sliver fan triangles passed | Fixed: volume per connected shell, 0.1 mm planarity tolerance, area per exported fan triangle; negative tests in `test_mesh.py`. Accepted: no self-intersection test (lathe profiles are authored constants, reviewed in the previews) |
| CR-5 | Med | Zips not reproducible across OS (`create_system`, missing `external_attr`) | Fixed: Unix host and 0644 on every entry. Documented: deflate bytes depend on the zlib build, so `make eval` packs twice and compares `SHA256SUMS.txt` |
| CR-6 | Med | Release ignored `checks` and file hashes; source zip read the working tree; `.split()` on paths | Fixed: `verify_manifest` refuses to package; engine and source files come from `HEAD` blobs (`git ls-tree -z`, `git cat-file`) |
| CR-7 | Med | `build --variant b` rewrote the manifest with only "b" | Fixed: partial builds (`--only` or `--variant`) merge into the existing manifest |
| CR-8 | Low | Tone-row UVs on texel boundaries | Fixed: UVs at texel centres (+0.5 px) |
| CR-9 | Low | Missing sampler defaulted to sampler 0; normalized or sparse UVs misread; docstring | Fixed (a, c, d). Accepted (b): the per-face swatch is covered by the geometry hash and the previews |
| CR-10 | Low | Godot smoke picked the zip by string sort | Fixed: zip name from `tk_assets.__version__` |
| CR-11 | Low | Atlas rewritten on every run (zlib churn) | Fixed: written only when the decoded pixels differ |
| CR-12 | Low | Stored theme not validated | Fixed: unknown values fall back to `system` |

Test gaps closed: LOD layout and pivot test, CR-4 negative tests, all checks on every LOD in
`test_pack`. Still open (accepted): unit tests for `validate.py`, `release.py` and
`godot_smoke.py`; every `make ci` runs them end to end (Khronos validator, release gate, Godot
import of 192 models and 3 scenes).
