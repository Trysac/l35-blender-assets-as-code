# Contributing

1. `node tools/task.mjs setup`.
2. Branch `feat/*`, `fix/*` or `docs/*`; conventional commits in English.
3. New asset: follow `docs/recipes/add-prop.md` or `add-module.md`.
4. Any geometry change: `python tools/cli.py hashes` and commit `tests/hashes.json` on purpose.
5. `make ci` must be green (the pre-push hook runs it).
