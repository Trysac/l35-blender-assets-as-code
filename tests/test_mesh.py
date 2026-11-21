import math

import pytest

from tk_assets import Mesh, Xf, checks
from tk_assets.rng import Pcg32
from tk_assets.shapes import block, centre_base, cyl, gable, ground_base, heightfield, lobes, slab, wall_with_opening


def closed_ok(m):
    return checks.closed_parts(m, allow_open=False) == [] and checks.degenerate_faces(m) == []


def test_box_prism_cone_lathe_are_watertight():
    m = Mesh()
    m.box((1, 2, 3), "stone_mid")
    m.prism(0.5, 1.0, 6, "wood_mid", Xf(at=(3, 0, 0)))
    m.prism(0.5, 1.0, 5, "wood_mid", Xf(at=(6, 0, 0)), top_scale=0.0)
    m.lathe([(0.0, 0.0), (1.0, 0.5), (0.5, 1.0), (0.0, 1.5)], 7, "stone_mid", Xf(at=(9, 0, 0)))
    m.lathe([(1.0, 0.0), (1.0, 1.0)], 4, "stone_mid", Xf(at=(12, 0, 0)))
    m.box((1, 1, 1), "stone_mid", Xf(at=(20, 0, 0)), base_z=False)
    assert closed_ok(m)
    assert m.tris() > 0


def test_extrude_gable_heightfield_wall_are_watertight():
    m = Mesh()
    m.extrude([(0, 0), (1, 0), (0.5, 1)], 0.5, "adobe_mid")
    m.extrude([(0, 0), (0.5, 1), (1, 0)], 0.5, "adobe_mid", Xf(at=(3, 0, 0)))  # clockwise input is fixed
    gable(m, 2.0, 2.0, 1.0, "tile_red", Xf(at=(5, 0, 0)))
    heightfield(m, 3, 3, 2.0, 2.0, lambda x, y: 0.3 + 0.05 * x, lambda i, j: "grass_mid", "soil")
    wall_with_opening(m, 0.0, 2.0, 0.3, 3.0, 0.5, 1.5, 0.5, 2.0, "adobe_mid")
    assert closed_ok(m)


def test_mirroring_transform_keeps_outward_normals():
    m = Mesh()
    m.box((1, 1, 1), "stone_mid", Xf(scale=(-1, 1, 1)))
    assert closed_ok(m)
    o = Mesh()
    o.merge(m, Xf(scale=(1, -1, 1), rot=(10, 20, 30)))
    assert closed_ok(o)


def test_blob_lobes_cyl_are_closed_and_deterministic():
    def make():
        m = Mesh()
        r = Pcg32.for_asset(7, "test")
        m.blob((1, 1, 1), "stone_mid", r, detail=2)
        lobes(m, r, (0, 0, 2), 1.0, 3, ["leaf_mid"])
        cyl(m, (0, 0, 0), (1, 1, 2), 0.2, 5, "wood_mid", r1=0.1)
        block(m, (0, 0, 1), (1, 1, 1), "wood_mid", rot_z=15)
        slab(m, 0, 0, 0, 1, 1, 1, "wood_mid")
        return m

    a, b = make(), make()
    assert closed_ok(a)
    assert a.geometry_hash() == b.geometry_hash()


def test_quad_is_open_and_flagged_unless_allowed():
    m = Mesh()
    m.quad([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], "leaf_mid")
    assert checks.closed_parts(m, allow_open=True) == []
    assert checks.closed_parts(m, allow_open=False)


def test_queries_compact_translate_ground_centre():
    m = Mesh()
    m.box((2, 2, 1), "stone_mid", Xf(at=(5, 5, 3)))
    m.verts.append((99, 99, 99))
    m.compact()
    assert len(m.verts) == 8
    ground_base(m)
    centre_base(m)
    (x0, y0, z0), (x1, y1, z1) = m.bounds()
    assert (round(x0, 6), round(y0, 6), z0, z1) == (-1.0, -1.0, 0.0, 1.0)


def test_inverted_part_and_degenerate_face_are_detected():
    m = Mesh()
    m.box((1, 1, 1), "stone_mid")
    for f in m.faces:
        f.verts = tuple(reversed(f.verts))
    assert any("inward" in p for p in checks.closed_parts(m, False))
    d = Mesh()
    d._add([(0, 0, 0), (1, 0, 0), (2, 0, 0)], [((0, 1, 2), "black")], None, "flat", closed=False)
    assert checks.degenerate_faces(d)
    r = Mesh()
    r._add([(0, 0, 0), (1, 0, 0)], [((0, 0, 1), "black")], None, "rep", closed=False)
    assert "repeats" in checks.degenerate_faces(r)[0]
    assert checks.loose_vertices(Mesh(verts=[(0, 0, 0)])) == ["1 loose vertices"]
    h = Mesh()
    h.box((1, 1, 1), "stone_mid")
    h.faces.pop()
    assert any("watertight" in p for p in checks.closed_parts(h, False))


def test_primitive_argument_errors():
    with pytest.raises(ValueError):
        Mesh().prism(1, 1, 2, "x")
    with pytest.raises(ValueError):
        Mesh().lathe([(1, 0)], 4, "x")


def test_xf_rotation_is_right_handed():
    p = Xf(rot=(0, 0, 90)).apply((1, 0, 0))
    assert math.isclose(p[0], 0, abs_tol=1e-12) and math.isclose(p[1], 1)
    q = Xf(rot=(90, 0, 0)).apply((0, 1, 0))
    assert math.isclose(q[2], 1)
    r = Xf(rot=(0, 90, 0)).apply((0, 0, 1))
    assert math.isclose(r[0], 1)


def test_inner_inverted_shell_non_planar_and_sliver_faces_are_detected():
    """Code review CR-4: classes the first version of the checks let through."""
    m = Mesh()
    m.box((2, 2, 2), "stone_mid")
    inner = m.box((1, 1, 1), "stone_mid", Xf(at=(0, 0, 0.5)))
    for f in m.faces:
        if f.part == inner:
            f.verts, f.part = tuple(reversed(f.verts)), 0
    assert any("inward" in p for p in checks.closed_parts(m, False))
    b = Mesh()
    b.box((1, 1, 1), "stone_mid")
    top = max(range(len(b.verts)), key=lambda i: (b.verts[i][2], b.verts[i][0], b.verts[i][1]))
    x, y, z = b.verts[top]
    b.verts[top] = (x, y, z + 0.4)
    assert any("not planar" in p for p in checks.degenerate_faces(b))
    s = Mesh()
    s.prism(0.5, 1.0, 6, "stone_mid", top_scale=1e-9)
    assert any("zero-area" in p or "zero area" in p for p in checks.degenerate_faces(s))
