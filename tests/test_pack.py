"""The whole pack: 64 assets, published variants all valid, deterministic and recorded in
tests/hashes.json (a hash change must be committed explicitly, L35 §7)."""

import json

import pytest
from conftest import ROOT

from tk_assets import checks, registry

ASSETS = registry.discover()
CASES = [(a, v) for a in ASSETS for v in a.variants]
SWATCHES = {s["name"] for s in json.loads((ROOT / "palette" / "default.json").read_text())["swatches"]}


def test_pack_contents_match_the_sheet():
    kinds = {}
    for a in ASSETS:
        kinds[(a.meta.kit, a.meta.kind)] = kinds.get((a.meta.kit, a.meta.kind), 0) + 1
    assert kinds == {
        ("NAT", "module"): 6,
        ("NAT", "prop"): 16,
        ("SIE", "module"): 14,
        ("SIE", "prop"): 12,
        ("CMP", "module"): 4,
        ("CMP", "prop"): 12,
    }
    assert len(ASSETS) == 64
    assert 128 <= len(CASES) <= 256
    assert all(2 <= len(a.variants) <= 4 for a in ASSETS)


@pytest.mark.parametrize(("asset", "variant"), CASES, ids=[f"{a.id}-{v.name}" for a, v in CASES])
def test_variant_passes_all_checks(asset, variant):
    lods = asset.lods(variant)
    assert checks.all_checks(lods[0], asset.meta) == []
    for k, m in enumerate(lods[1:], start=1):
        assert checks.closed_parts(m, asset.meta.open_parts_ok) == []
        assert checks.degenerate_faces(m) == []
        assert checks.budget(m.tris(), asset.meta.budget[k], "LOD") == []
        assert m.tris() <= 0.6 * lods[k - 1].tris()
    assert {f.swatch for m in lods for f in m.faces} <= SWATCHES


def test_hashes_are_recorded_and_stable():
    recorded = json.loads((ROOT / "tests" / "hashes.json").read_text())
    current = {f"{a.id}/{v.name}": [m.geometry_hash() for m in a.lods(v)] for a, v in CASES}
    assert current == recorded, "geometry changed: run `python tools/cli.py hashes` and commit tests/hashes.json"


def test_registry_errors(tmp_path):
    with pytest.raises(KeyError):
        ASSETS[0].variant("zz")
    bad = tmp_path / "x.variants.yaml"
    bad.write_text('{"a": {"seed": -1}}')
    with pytest.raises(ValueError):
        registry.load_variants(bad)
    bad.write_text("{}")
    with pytest.raises(ValueError):
        registry.load_variants(bad)
    assert registry.discover(only="NAT_tree_pine")[0].id == "NAT_tree_pine"
