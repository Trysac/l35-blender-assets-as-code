import dataclasses
import json

import pytest
from conftest import ROOT

from tk_assets import AssetMeta, Context, Mesh, Params, Xf, checks, rng_field
from tk_assets.palette import GRID, SIZE, TONE_ROWS, Palette, tone_for_normal, uv_inside_swatch


@pytest.mark.parametrize("name", ["default", "autumn", "night"])
def test_palettes_load_and_uvs_stay_inside_cells(name):
    p = Palette.load(ROOT / "palette" / f"{name}.json")
    for s in p.swatches:
        for tone in TONE_ROWS:
            u, v = p.uv(s.name, tone)
            assert uv_inside_swatch(u, v) == s.index


def test_every_palette_has_the_same_names():
    def names(n):
        return [s["name"] for s in json.loads((ROOT / "palette" / f"{n}.json").read_text())["swatches"]]

    assert names("autumn") == names("default") == names("night")
    for needed in ("stone_light", "wood_dark", "leaf_mid", "tile_red", "water"):
        assert needed in names("default")


def test_atlas_png_and_errors():
    p = Palette.load(ROOT / "palette" / "default.json")
    png = p.atlas_png()
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    assert int.from_bytes(png[16:20], "big") == SIZE == 16 * GRID
    assert uv_inside_swatch(0.0, 1.0) is None
    assert uv_inside_swatch(2.0, 0.5) is None
    with pytest.raises(KeyError):
        p.index("nope")
    assert p.has("water") and not p.has("nope")
    assert len(p.rgb("water")) == 3
    with pytest.raises(ValueError):
        Palette("x", p.swatches[:10])
    with pytest.raises(ValueError):
        Palette("x", [p.swatches[0]] * 256)


def test_tone_for_normal():
    assert (tone_for_normal(1.0), tone_for_normal(0.0), tone_for_normal(-1.0)) == ("top", "side", "bottom")


@dataclasses.dataclass(frozen=True)
class _P(Params):
    a: int = rng_field(1, 0, 3)
    b: float = rng_field(0.5, 0.0, 1.0)


def test_params_validate_ranges_and_types():
    assert _P().as_dict() == {"a": 1, "b": 0.5}
    with pytest.raises(ValueError):
        _P(a=4)
    with pytest.raises(TypeError):
        _P(a=1.5)
    with pytest.raises(TypeError):
        _P(b="x")


def test_asset_meta_rules_and_context():
    m = AssetMeta(id="NAT_x", kit="NAT", kind="prop", size="small")
    assert m.mesh_name == "SM_NAT_x" and m.budget == (300, None, None)
    for bad in ({"kind": "thing", "size": "small"}, {"kind": "prop", "size": "module"}, {"kind": "module", "size": "small"}, {"kind": "prop", "size": "huge"}):
        with pytest.raises(ValueError):
            AssetMeta(id="NAT_x", kit="NAT", **bad)
    with pytest.raises(ValueError):
        AssetMeta(id="SIE_x", kit="NAT", kind="prop", size="small")
    c = Context("NAT_x", lod=2)
    assert c.detail(8, 6) == 6 and c.detail(8) == 8 and c.detail(8, 6, 4) == 4
    assert not c.keep(1) and c.keep(2)
    assert c.rng(5).next_u32() == Context("NAT_x").rng(5).next_u32()


def test_pivot_grid_and_budget_checks():
    prop = AssetMeta(id="NAT_p", kit="NAT", kind="prop", size="small")
    mod = AssetMeta(id="NAT_m", kit="NAT", kind="module", size="module")
    off = Mesh()
    off.box((1, 1, 1), "stone_mid", Xf(at=(3, 0, 0)))
    assert "centre of its base" in checks.pivot(off, prop)[0]
    floating = Mesh()
    floating.box((1, 1, 1), "stone_mid", Xf(at=(0, 0, 1)))
    assert "base is at" in checks.pivot(floating, prop)[0]
    centred = Mesh()
    centred.box((2, 2, 1), "stone_mid")
    assert "corner" in checks.pivot(centred, mod)[0]
    bad = Mesh()
    bad.box((1.5, 2, 1), "stone_mid", Xf(at=(0.75, 1.0, 0)))
    assert "neither a multiple" in checks.grid_fit(bad, mod)[0]
    ok = Mesh()
    ok.box((2, 0.3, 3), "stone_mid", Xf(at=(1.0, 0.15, 0)))
    assert checks.grid_fit(ok, mod) == [] and checks.pivot(ok, mod) == []
    assert checks.grid_fit(ok, prop) == []
    assert checks.budget(400, 300, "LOD0") and checks.budget(10, None, "LOD2") == []
