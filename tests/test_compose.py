import json

import pytest
from conftest import ROOT

from tk_assets import registry
from tk_assets.compose import SCENES, TILE_OFFSET, cell_corner, compose, decode_layer, edge, scene_json, tile

IDS = {a.id: {v.name for v in a.variants} for a in registry.discover()}


@pytest.mark.parametrize("name", sorted(SCENES))
def test_scenes_use_only_published_variants(name):
    placements = compose(name, ROOT / "layouts")
    assert len(placements) > 50
    for p in placements:
        assert p.asset in IDS, p.asset
        assert p.variant in IDS[p.asset], (p.asset, p.variant)
        assert p.rot_z in (0, 90, 180, 270)
    doc = scene_json(name, placements)
    assert doc["schema"] == "scene-layout.v1" and len(doc["placements"]) == len(placements)
    assert json.loads(json.dumps(doc)) == doc


def test_town_has_walls_doors_roof_and_props():
    ps = compose("town", ROOT / "layouts")
    assets = {p.asset for p in ps}
    assert {"SIE_wall_door", "SIE_floor", "SIE_roof_ridge", "SIE_corner", "SIE_well"} <= assets


def test_layouts_are_r4_results():
    for name in SCENES:
        layout = json.loads((ROOT / "layouts" / f"{name}.layout.json").read_text())
        assert layout["schema"] == "procgen-result.v1" and layout["status"] == "ok"


def test_grid_mapping_and_rotated_tiles_stay_on_their_cell():
    assert cell_corner(0, 0) == (0.0, -2.0)
    assert cell_corner(3, 1) == (6.0, -4.0)
    for rot, (ox, oy) in TILE_OFFSET.items():
        p = tile("NAT_path", "a", 2, 2, rot=rot)
        assert (p.x, p.y) == (4.0 + ox, -6.0 + oy)
    south = edge("SIE_wall_plain", "a", 1, 1, 2, 0.0)
    north = edge("SIE_wall_plain", "a", 1, 1, 0, 0.0)
    east = edge("SIE_wall_plain", "a", 1, 1, 1, 0.0)
    west = edge("SIE_wall_plain", "a", 1, 1, 3, 0.0)
    assert (south.x, south.y, south.rot_z) == (2.0, -4.0, 0)
    assert (north.x, north.y, north.rot_z) == (4.0, -2.0, 180)
    assert (east.x, east.y, east.rot_z) == (4.0, -4.0, 90)
    assert (west.x, west.y, west.rot_z) == (2.0, -2.0, 270)


def test_decode_layer_errors():
    import base64

    layer = {"encoding": "u8-rle-base64", "data": base64.b64encode(bytes([3, 1, 2, 0])).decode()}
    assert decode_layer(layer, 5) == [1, 1, 1, 0, 0]
    with pytest.raises(ValueError):
        decode_layer(layer, 6)
    u16 = {"encoding": "u16le-rle-base64", "data": base64.b64encode(bytes([2, 2, 1])).decode()}
    assert decode_layer(u16, 2) == [258, 258]


def test_layout_not_ok_is_rejected(tmp_path):
    (tmp_path / "town.layout.json").write_text('{"status": "contradiction"}')
    with pytest.raises(ValueError):
        compose("town", tmp_path)
