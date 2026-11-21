"""Reusable low-poly parts built on tk_assets.mesh (pure Python, deterministic)."""

from __future__ import annotations

import contextvars
import math

from .mesh import Mesh, Xf

# Pivot anchoring across LODs (code review CR-1). While LOD0 is built, every XY centring translation
# (centre_base, centre_xy) is recorded; lower LODs replay the same translations in the
# same order, so dropping a small part or using fewer facets never moves the body of the asset.
_ANCHORS: contextvars.ContextVar[tuple[str, list] | None] = contextvars.ContextVar("anchors", default=None)


def anchoring(mode: str, record: list):
    """Context token for ``registry``: mode "record" (LOD0) or "replay" (LOD1+)."""
    return _ANCHORS.set((mode, record))


def end_anchoring(token) -> None:
    _ANCHORS.reset(token)


def _anchored(target: Mesh, offset) -> None:
    state = _ANCHORS.get()
    if state is not None:
        mode, rec = state
        if mode == "record":
            rec.append(offset)
        elif rec:
            offset = rec.pop(0)
    if any(abs(c) > 1e-12 for c in offset):
        target.translate(offset)


def cyl(m: Mesh, p0, p1, radius: float, sides: int, swatch, r1: float | None = None, name: str = "cyl", phase: float = 0.0) -> int:
    """Faceted cylinder (or frustum when r1 is given) from point p0 to point p1."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / length)))) if length else 0.0
    yaw = math.degrees(math.atan2(dy, dx))
    top = 1.0 if r1 is None else r1 / radius
    return m.prism(radius, length, sides, swatch, Xf(at=tuple(p0), rot=(0.0, pitch, yaw)), top_scale=top, phase_deg=phase, name=name)


def block(m: Mesh, centre, size, swatch, rot_z: float = 0.0, name: str = "block") -> int:
    """Box given by its centre (x, y, z-centre) and full size."""
    return m.box(size, swatch, Xf(at=(centre[0], centre[1], centre[2] - size[2] / 2), rot=(0.0, 0.0, rot_z)), name=name)


def slab(m: Mesh, x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, swatch, name: str = "slab") -> int:
    """Axis-aligned box from min corner to max corner (modules use corner coordinates)."""
    return m.box((x1 - x0, y1 - y0, z1 - z0), swatch, Xf(at=((x0 + x1) / 2, (y0 + y1) / 2, z0)), name=name)


def gable(m: Mesh, width: float, depth: float, rise: float, swatch, xf: Xf | None = None, overhang: float = 0.0, name: str = "gable") -> int:
    """Triangular prism roof volume: ridge along Y, eaves along X, base at z=0."""
    w = width / 2 + overhang
    return m.extrude([(-w, 0.0), (w, 0.0), (0.0, rise)], depth, swatch, xf, name=name)


def wall_with_opening(
    m: Mesh, x0: float, x1: float, thickness: float, height: float, hole_x0: float, hole_x1: float, hole_z0: float, hole_z1: float, swatch, name: str = "wall"
) -> None:
    """Wall along X (y from 0 to thickness) with a rectangular opening, made of up to 4 boxes."""
    if hole_x0 > x0:
        slab(m, x0, 0.0, 0.0, hole_x0, thickness, height, swatch, name + "_l")
    if hole_x1 < x1:
        slab(m, hole_x1, 0.0, 0.0, x1, thickness, height, swatch, name + "_r")
    if hole_z0 > 0:
        slab(m, hole_x0, 0.0, 0.0, hole_x1, thickness, hole_z0, swatch, name + "_b")
    if hole_z1 < height:
        slab(m, hole_x0, 0.0, hole_z1, hole_x1, thickness, height, swatch, name + "_t")


def lobes(
    m: Mesh, rng, centre, radius: float, count: int, swatches: list[str], detail: int = 1, squash: float = 0.8, name: str = "lobe", emit: int | None = None
) -> None:
    """Cluster of jittered blobs (foliage canopies, bushes).

    ``count`` is the LOD0 layout; ``emit`` (default: all) keeps only the largest lobes, and
    ``emit=1`` replaces the cluster by one blob of the cluster radius. The layout is drawn from a
    child stream, so the parent stream advances by two draws at every LOD (code review CR-2).
    """
    sub = type(rng)(rng.next_u32(), rng.next_u32())
    plan = []
    for k in range(count):
        a = 2 * math.pi * k / max(1, count) + sub.uniform(-0.4, 0.4)
        d = radius * (0.45 if count > 1 else 0.0) * sub.uniform(0.7, 1.1)
        r = radius * sub.uniform(0.62, 0.8) if count > 1 else radius
        z = centre[2] + sub.uniform(-0.15, 0.25) * radius
        plan.append((k, a, d, r, z, sub.next_u32(), sub.next_u32()))
    emit = count if emit is None else max(1, min(emit, count))
    if emit == 1 and count > 1:
        plan = [(-1, 0.0, 0.0, radius, centre[2], plan[0][5], plan[0][6])]  # named "<name>all"
    elif emit < count:
        plan = sorted(sorted(plan, key=lambda t: (-t[3], t[0]))[:emit])
    for k, a, d, r, z, s0, s1 in plan:
        m.blob(
            (r, r, r * squash),
            swatches[max(k, 0) % len(swatches)],
            type(rng)(s0, s1),
            Xf(at=(centre[0] + d * math.cos(a), centre[1] + d * math.sin(a), z - r * squash)),
            detail=detail,
            name=f"{name}{k}" if k >= 0 else f"{name}all",
        )


def plank_row(
    m: Mesh, x0: float, x1: float, y0: float, y1: float, z: float, thick: float, n: int, swatches: list[str], gap: float = 0.02, name: str = "plank"
) -> None:
    """n planks across X between y0 and y1, top at z."""
    w = (x1 - x0 - gap * (n - 1)) / n
    for i in range(n):
        a = x0 + i * (w + gap)
        slab(m, a, y0, z - thick, a + w, y1, z, swatches[i % len(swatches)], f"{name}{i}")


def ground_base(m: Mesh, mesh_after_build: Mesh | None = None) -> None:
    """Moves a mesh so its lowest point sits exactly on z = 0 (pivot at the base)."""
    target = mesh_after_build or m
    z0 = min(v[2] for v in target.verts)
    if abs(z0) > 1e-9:
        target.translate((0.0, 0.0, -z0))  # every LOD touches the ground; only XY is anchored


def centre_base(m: Mesh) -> None:
    """Moves a prop so the centre of its ground contact is at x = y = 0."""
    from .checks import base_centre

    cx, cy = base_centre(m)
    _anchored(m, (-cx, -cy, 0.0))


def centre_xy(m: Mesh) -> None:
    (x0, y0, _), (x1, y1, _) = m.bounds()
    _anchored(m, (-(x0 + x1) / 2, -(y0 + y1) / 2, 0.0))


def heightfield(m: Mesh, nx: int, ny: int, sx: float, sy: float, height, top_swatch, side_swatch: str, name: str = "terrain") -> int:
    """Closed terrain block on [0,sx]x[0,sy]: an (nx x ny) top grid with height(x, y) and flat
    vertical sides down to z = 0. `top_swatch(i, j)` picks the swatch of each top cell. Top cells
    are split into two triangles (non-planar)."""
    v = []
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x, y = sx * i / nx, sy * j / ny
            row.append(len(v))
            v.append((x, y, height(x, y)))
        grid.append(row)
    b = len(v)
    v += [(0.0, 0.0, 0.0), (sx, 0.0, 0.0), (sx, sy, 0.0), (0.0, sy, 0.0)]
    faces = []
    for j in range(ny):
        for i in range(nx):
            a, c, d, e = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            sw = top_swatch(i, j)
            faces.append(((a, c, d), sw))
            faces.append(((a, d, e), sw))
    south = [grid[0][i] for i in range(nx + 1)]
    east = [grid[j][nx] for j in range(ny + 1)]
    north = [grid[ny][i] for i in range(nx, -1, -1)]
    west = [grid[j][0] for j in range(ny, -1, -1)]
    faces.append((tuple([b + 0, b + 1] + list(reversed(south))), side_swatch))
    faces.append((tuple([b + 1, b + 2] + list(reversed(east))), side_swatch))
    faces.append((tuple([b + 2, b + 3] + list(reversed(north))), side_swatch))
    faces.append((tuple([b + 3, b + 0] + list(reversed(west))), side_swatch))
    faces.append(((b + 0, b + 3, b + 2, b + 1), side_swatch))
    return m._add(v, faces, Xf(), name)
