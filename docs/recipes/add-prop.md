# Recipe for agents: add a prop (example: `CMP_bucket`)

Each step has a check; do not skip ahead.

1. **Pick the kit and budget class.** A bucket is a `small` prop of `CMP` (≤ 300 triangles, no LODs).
2. **Write `generators/CMP/bucket.py`** following [the contract](../generator-contract.md):
   `P` with `rng_field` ranges, `META` (id `CMP_bucket`, kind `prop`, size `small`, collision
   `capsule`), `build` that draws only from `ctx.rng(seed)`, uses palette swatch names (open
   `palette/default.json`) and ends with `ground_base(m)` (and `centre_base(m)` if several parts).
   Start from a similar asset (`CMP_pot`, `SIE_cantaro`).
3. **Write `generators/CMP/bucket.variants.yaml`** with 2–4 variants: `{"a": {"seed": 951,
   "params": {}}, "b": {...}}` (JSON-style YAML). *Check:* `python tools/cli.py check` → all pass.
4. **Look at it.** `python tools/cli.py build CMP_bucket` then open
   `dist/previews/SM_CMP_bucket_a.png`. Adjust proportions until it matches the style guide
   silhouette at 20 m. *Check:* reviewer agrees it fits the pack.
5. **Record the geometry.** `python tools/cli.py hashes` and commit `tests/hashes.json` with the
   generator (a hash change must always be explicit).
6. **Full gate.** `make ci` (pytest counts change: `test_pack_contents_match_the_sheet` lists the
   expected counts per kit — update it on purpose). *Check:* green.
7. **Style review** by Miguel (≥ 4/5 on the preview) before the next release.
