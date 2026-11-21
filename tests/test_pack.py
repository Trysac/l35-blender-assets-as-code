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
        assert checks.lod_checks(m, asset.meta, k) == []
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


def _centroid(m, name):
    pid = next(i for i, p in enumerate(m.parts) if p.name == name)
    vs = {i for f in m.faces if f.part == pid for i in f.verts}
    return [sum(m.verts[i][c] for i in vs) / len(vs) for c in range(3)]


@pytest.mark.parametrize(("asset_id", "part"), [("NAT_rock_flat", "slab"), ("NAT_bush_round", "lobe0"), ("NAT_tree_quenua", "stem0a")])
def test_lower_lods_keep_the_layout(asset_id, part):
    """Code review CR-1/CR-2: dropping a part or facets never moves the body of the asset."""
    asset = next(a for a in ASSETS if a.id == asset_id)
    for v in asset.variants:
        lods = asset.lods(v)
        size = max(hi - lo for lo, hi in zip(*lods[0].bounds(), strict=True))
        c0 = _centroid(lods[0], part)
        for m in lods[1:]:
            if any(p.name == part for p in m.parts):
                assert max(abs(a - b) for a, b in zip(_centroid(m, part), c0, strict=True)) < 0.06 * size
