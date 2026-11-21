"""Geometry checks of R5 §6 that need no Blender: degenerate faces, loose vertices, watertight and
outward-facing closed parts, pivot, budgets and modular grid fit. Each check returns a list of
human-readable problems (empty = pass)."""

from __future__ import annotations

import math
from collections import Counter

from .mesh import Mesh
from .meta import AssetMeta

EPS_AREA = 1e-7  # m²
GRID_TOL = 0.0005  # 0.5 mm (R5 §5)
PLANAR_TOL = 0.0001  # 0.1 mm: n-gons must be flat


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def face_normal(m: Mesh, idx: tuple[int, ...]) -> tuple[float, float, float]:
    """Newell normal (not normalised; length = 2 × area)."""
    nx = ny = nz = 0.0
    for i, a in enumerate(idx):
        p, q = m.verts[a], m.verts[idx[(i + 1) % len(idx)]]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    return (nx, ny, nz)


def unit_normal(m: Mesh, idx: tuple[int, ...]) -> tuple[float, float, float]:
    n = face_normal(m, idx)
    length = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
    return (n[0] / length, n[1] / length, n[2] / length) if length else (0.0, 0.0, 0.0)


def degenerate_faces(m: Mesh) -> list[str]:
    bad = []
    for k, f in enumerate(m.faces):
        if len(set(f.verts)) < 3:
            bad.append(f"face {k} repeats vertices")
            continue
        n = face_normal(m, f.verts)
        if math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) / 2 < EPS_AREA:
            bad.append(f"face {k} has zero area")
            continue
        v = f.verts
        p0 = m.verts[v[0]]
        for t in range(1, len(v) - 1):  # the fan triangles an exporter writes (code review CR-4)
            c = _cross(_sub(m.verts[v[t]], p0), _sub(m.verts[v[t + 1]], p0))
            if math.sqrt(c[0] ** 2 + c[1] ** 2 + c[2] ** 2) / 2 < EPS_AREA:
                bad.append(f"face {k} triangulates into a zero-area triangle")
                break
        if len(v) > 3:
            u = unit_normal(m, v)
            d0 = sum(u[i] * p0[i] for i in range(3))
            off = max(abs(sum(u[i] * m.verts[j][i] for i in range(3)) - d0) for j in v)
            if off > PLANAR_TOL:
                bad.append(f"face {k} is not planar ({off * 1000:.2f} mm)")
    return bad


def loose_vertices(m: Mesh) -> list[str]:
    used = {i for f in m.faces for i in f.verts}
    loose = [i for i in range(len(m.verts)) if i not in used]
    return [f"{len(loose)} loose vertices"] if loose else []


def closed_parts(m: Mesh, allow_open: bool) -> list[str]:
    """Every closed part must be watertight with consistent winding (each directed edge used once
    and its reverse once) and enclose a positive volume (normals outward)."""
    problems = []
    by_part: dict[int, list] = {}
    for f in m.faces:
        by_part.setdefault(f.part, []).append(f)
    for pid, faces in by_part.items():
        part = m.parts[pid]
        if not part.closed:
            if not allow_open:
                problems.append(f"part '{part.name}' is open but the asset does not declare open parts")
            continue
        edges = Counter()
        for f in faces:
            v = f.verts
            for i in range(len(v)):
                edges[(v[i], v[(i + 1) % len(v)])] += 1
        for (a, b), c in edges.items():
            if c != 1 or edges.get((b, a), 0) != 1:
                problems.append(f"part '{part.name}' is not watertight/consistent at edge {a}-{b}")
                break
        for shell in _shells(faces):  # per connected shell: an inverted inner shell fails (CR-4)
            vol = 0.0
            for f in shell:
                v = f.verts
                p0 = m.verts[v[0]]
                for k in range(1, len(v) - 1):
                    p1, p2 = m.verts[v[k]], m.verts[v[k + 1]]
                    vol += (p0[0] * (p1[1] * p2[2] - p1[2] * p2[1]) - p0[1] * (p1[0] * p2[2] - p1[2] * p2[0]) + p0[2] * (p1[0] * p2[1] - p1[1] * p2[0])) / 6
            if vol <= 0:
                problems.append(f"part '{part.name}' has inward normals (volume {vol:.6f})")
                break
    return problems


def _shells(faces: list) -> list[list]:
    """Groups faces into connected shells (faces sharing a vertex), in first-face order."""
    parent: dict[int, int] = {}

    def find(a: int) -> int:
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for f in faces:
        r = find(f.verts[0])
        for i in f.verts[1:]:
            parent[find(i)] = r
    groups: dict[int, list] = {}
    for f in faces:
        groups.setdefault(find(f.verts[0]), []).append(f)
    return list(groups.values())


def base_centre(m: Mesh, band: float = 0.03) -> tuple[float, float]:
    """Centre of the bounding box of the vertices touching the ground (lowest `band` metres)."""
    z0 = min(v[2] for v in m.verts)
    pts = [v for v in m.verts if v[2] <= z0 + band]
    xs, ys = [v[0] for v in pts], [v[1] for v in pts]
    return ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)


def pivot(m: Mesh, meta: AssetMeta, lod: int = 0) -> list[str]:
    """Props: base at z=0 and pivot at the centre of the ground contact. Modules: corner pivot.

    Lower LODs of a prop keep the XY anchor of LOD0 (registry replays it), so only the base height
    is checked there: dropping a small part legitimately moves the contact centre."""
    (x0, y0, z0), (x1, y1, z1) = m.bounds()
    if abs(z0) > 0.002:
        return [f"base is at z={z0:.4f}, expected 0 (pivot at the base)"]
    if meta.kind == "prop" and lod == 0:
        cx, cy = base_centre(m)
        span = max(x1 - x0, y1 - y0, 0.01)
        if abs(cx) > 0.08 * span + 0.01 or abs(cy) > 0.08 * span + 0.01:
            return [f"prop pivot is not at the centre of its base (base centre {cx:.3f}, {cy:.3f})"]
    elif meta.kind != "prop":
        if abs(x0) > GRID_TOL or abs(y0) > GRID_TOL:
            return [f"module pivot must be the corner (min x,y = {x0:.4f}, {y0:.4f})"]
    return []


def grid_fit(m: Mesh, meta: AssetMeta, grid: float = 2.0) -> list[str]:
    """Modules (R5 §2/§5): along each axis the footprint is a whole number of 2 m cells (±0.5 mm)
    or at most 1 m deep (elements that sit on a grid line: walls, fences, pillars, balconies)."""
    if meta.kind != "module":
        return []
    (x0, y0, _), (x1, y1, _) = m.bounds()
    out = []
    for axis, span in (("x", x1 - x0), ("y", y1 - y0)):
        k = round(span / grid)
        on_grid = k >= 1 and abs(span - k * grid) <= GRID_TOL
        if not on_grid and span > 1.0 + GRID_TOL:
            out.append(f"module {axis} span {span:.4f} m is neither a multiple of {grid} m nor <= 1 m")
    return out


def budget(tris: int, limit: int | None, label: str) -> list[str]:
    if limit is not None and tris > limit:
        return [f"{label}: {tris} triangles over the budget of {limit}"]
    return []


def all_checks(m: Mesh, meta: AssetMeta) -> list[str]:
    return (
        degenerate_faces(m)
        + loose_vertices(m)
        + closed_parts(m, meta.open_parts_ok)
        + pivot(m, meta)
        + grid_fit(m, meta)
        + budget(m.tris(), meta.budget[0], "LOD0")
    )


def lod_checks(m: Mesh, meta: AssetMeta, lod: int) -> list[str]:
    """Checks of a lower LOD (code review CR-3): same as LOD0 except the prop contact centre."""
    found = (
        degenerate_faces(m)
        + loose_vertices(m)
        + closed_parts(m, meta.open_parts_ok)
        + pivot(m, meta, lod)
        + grid_fit(m, meta)
        + budget(m.tris(), meta.budget[lod], f"LOD{lod}")
    )
    return [f"LOD{lod}: {p}" for p in found]
