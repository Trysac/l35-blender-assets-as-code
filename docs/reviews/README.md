# Independent reviews (protocol §9)

Three read-only reviews ran on 2026-11-21 against `87ec721`, each by a separate agent with no
access to the others' conclusions. Every finding has a resolution in the per-review file.

| Review | Verdict | Findings | Fixed | Accepted / needs-miguel |
|---|---|---|---|---|
| [Code](code.md) | ship after CR-1, CR-2 | 12 (2 high, 5 medium, 5 low) | 12 (two with an accepted part) | parts of CR-4 and CR-9 accepted |
| [Security](security.md) | pass with minor fixes | 10 (1 medium, 6 low, 3 info) | 6 | SR-5, SR-6, SR-8, SR-10 accepted |
| [Architecture](architecture.md) | product conforming, closure not ready | 16 (3 high, 6 medium, 6 low, 1 info) | 10 | AR-10, AR-13, AR-15 accepted; AR-8, AR-9, AR-14 needs-miguel |

UI/UX audit, 2026-11-21 (v1.0.1): [ux-audit-2026-11-21.md](ux-audit-2026-11-21.md): 2 high, 5 medium, 4 low;
9 fixed, 2 low left with reasons.

The fixes landed in one commit after the reviews. `tests/hashes.json` changed on purpose (LOD
layout fix CR-2 and texel-centre UVs CR-8) and the determinism eval was re-run afterwards.
