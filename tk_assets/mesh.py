"""Pure-Python low-poly mesh builder (no bpy): the geometry of every asset is built here, so it is
deterministic, hashable and testable with pytest outside Blender. Blender only converts the result,
builds LODs, exports and renders (tk_assets.blender).

Conventions (R5 §2): metres, Z up, faces counter-clockwise seen from outside, one palette swatch per
face. A mesh is a list of *parts*; each part is closed (watertight) unless declared open.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field

Vec = tuple[float, float, float]


@dataclass
class Face:
    verts: tuple[int, ...]
    swatch: str
    part: int


@dataclass
class Part:
    name: str
    closed: bool = True


@dataclass
class Xf:
    """Transform applied to local coordinates: scale, then rotate X, Y, Z (degrees), then move."""

    at: Vec = (0.0, 0.0, 0.0)
    rot: Vec = (0.0, 0.0, 0.0)
    scale: Vec = (1.0, 1.0, 1.0)

    def apply(self, p: Vec) -> Vec:
        x, y, z = p[0] * self.scale[0], p[1] * self.scale[1], p[2] * self.scale[2]
        rx, ry, rz = (math.radians(a) for a in self.rot)
        if rx:
            c, s = math.cos(rx), math.sin(rx)
            y, z = y * c - z * s, y * s + z * c
        if ry:
            c, s = math.cos(ry), math.sin(ry)
            x, z = x * c + z * s, -x * s + z * c
        if rz:
            c, s = math.cos(rz), math.sin(rz)
            x, y = x * c - y * s, x * s + y * c
        return (x + self.at[0], y + self.at[1], z + self.at[2])

    def flips(self) -> bool:
        """True when the transform mirrors (odd number of negative scale factors)."""
        return (self.scale[0] * self.scale[1] * self.scale[2]) < 0


def _sw(swatch: str | dict, key: str) -> str:
    if isinstance(swatch, str):
        return swatch
    return swatch.get(key, swatch.get("side", next(iter(swatch.values()))))


@dataclass
class Mesh:
    verts: list[Vec] = field(default_factory=list)
    faces: list[Face] = field(default_factory=list)
    parts: list[Part] = field(default_factory=list)

    # ------------------------------------------------------------------ core
    def _part(self, name: str, closed: bool) -> int:
        self.parts.append(Part(name, closed))
        return len(self.parts) - 1

    def _add(self, local_verts: list[Vec], faces: list[tuple[tuple[int, ...], str]], xf: Xf | None, name: str, closed: bool = True) -> int:
        xf = xf or Xf()
        pid = self._part(name, closed)
        base = len(self.verts)
        self.verts.extend(xf.apply(v) for v in local_verts)
        flip = xf.flips()
        for idx, sw in faces:
            ids = tuple(base + i for i in (reversed(idx) if flip else idx))
            self.faces.append(Face(ids, sw, pid))
        return pid

    def merge(self, other: Mesh, xf: Xf | None = None) -> None:
        xf = xf or Xf()
        flip = xf.flips()
        base, pbase = len(self.verts), len(self.parts)
        self.verts.extend(xf.apply(v) for v in other.verts)
        self.parts.extend(Part(p.name, p.closed) for p in other.parts)
        for f in other.faces:
            ids = tuple(base + i for i in (reversed(f.verts) if flip else f.verts))
            self.faces.append(Face(ids, f.swatch, pbase + f.part))

    # ------------------------------------------------------------------ primitives
    def box(self, size: Vec, swatch: str | dict, xf: Xf | None = None, name: str = "box", base_z: bool = True) -> int:
        """Axis-aligned box centred in X/Y, bottom at z=0 (or centred when base_z=False)."""
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2]
        z0, z1 = (0.0, sz) if base_z else (-sz / 2, sz / 2)
        v = [(-sx, -sy, z0), (sx, -sy, z0), (sx, sy, z0), (-sx, sy, z0), (-sx, -sy, z1), (sx, -sy, z1), (sx, sy, z1), (-sx, sy, z1)]
        f = [
            ((0, 3, 2, 1), _sw(swatch, "bottom")),
            ((4, 5, 6, 7), _sw(swatch, "top")),
            ((0, 1, 5, 4), _sw(swatch, "side")),
            ((1, 2, 6, 5), _sw(swatch, "side")),
            ((2, 3, 7, 6), _sw(swatch, "side")),
            ((3, 0, 4, 7), _sw(swatch, "side")),
        ]
        return self._add(v, f, xf, name)

    def prism(
        self,
        radius: float,
        height: float,
        sides: int,
        swatch: str | dict,
        xf: Xf | None = None,
        top_scale: float = 1.0,
        phase_deg: float = 0.0,
        name: str = "prism",
    ) -> int:
        """Faceted cylinder/frustum/cone standing on z=0. top_scale=0 makes a cone (apex)."""
        if sides < 3:
            raise ValueError("a prism needs at least 3 sides")
        ring = [
            (math.cos(math.radians(phase_deg) + 2 * math.pi * i / sides), math.sin(math.radians(phase_deg) + 2 * math.pi * i / sides)) for i in range(sides)
        ]
        v: list[Vec] = [(radius * c, radius * s, 0.0) for c, s in ring]
        f: list[tuple[tuple[int, ...], str]] = [(tuple(reversed(range(sides))), _sw(swatch, "bottom"))]
        if top_scale <= 0:
            v.append((0.0, 0.0, height))
            apex = sides
            for i in range(sides):
                f.append(((i, (i + 1) % sides, apex), _sw(swatch, "side")))
        else:
            r2 = radius * top_scale
            v.extend((r2 * c, r2 * s, height) for c, s in ring)
            f.append((tuple(range(sides, 2 * sides)), _sw(swatch, "top")))
            for i in range(sides):
                j = (i + 1) % sides
                f.append(((i, j, sides + j, sides + i), _sw(swatch, "side")))
        return self._add(v, f, xf, name)

    def lathe(
        self,
        profile: list[tuple[float, float]],
        sides: int,
        swatch: str | list[str],
        xf: Xf | None = None,
        phase_deg: float = 0.0,
        name: str = "lathe",
        radial_jitter: list[float] | None = None,
    ) -> int:
        """Revolves (r, z) points around Z. Ends with r == 0 become poles; other ends are capped.
        `swatch` may be one name or one name per profile segment. `radial_jitter` scales each
        angular column (len == sides) for organic silhouettes."""
        n = len(profile)
        if n < 2:
            raise ValueError("profile needs at least 2 points")
        sws = [swatch] * (n - 1) if isinstance(swatch, str) else swatch
        jit = radial_jitter or [1.0] * sides
        v: list[Vec] = []
        index: list[list[int]] = []
        for r, z in profile:
            if r == 0:
                index.append([len(v)] * sides)
                v.append((0.0, 0.0, z))
            else:
                row = []
                for i in range(sides):
                    a = math.radians(phase_deg) + 2 * math.pi * i / sides
                    row.append(len(v))
                    v.append((r * jit[i] * math.cos(a), r * jit[i] * math.sin(a), z))
                index.append(row)
        f: list[tuple[tuple[int, ...], str]] = []
        for k in range(n - 1):
            lo, hi = index[k], index[k + 1]
            for i in range(sides):
                j = (i + 1) % sides
                quad = [lo[i], lo[j], hi[j], hi[i]]
                # drop repeated pole indices to keep valid triangles
                poly = []
                for q in quad:
                    if not poly or poly[-1] != q:
                        poly.append(q)
                if len(poly) > 1 and poly[0] == poly[-1]:
                    poly.pop()
                if len(poly) >= 3:
                    f.append((tuple(poly), sws[k]))
        if profile[0][0] != 0:
            f.append((tuple(reversed(index[0])), sws[0]))
        if profile[-1][0] != 0:
            f.append((tuple(index[-1]), sws[-1]))
        return self._add(v, f, xf, name)

    def extrude(self, polygon: list[tuple[float, float]], depth: float, swatch: str | dict, xf: Xf | None = None, name: str = "extrude") -> int:
        """Extrudes a convex or simple CCW polygon (x, z) in the XZ plane along +Y by `depth`
        (centred on y = 0). Good for profiles: roof gables, arches, signs."""
        n = len(polygon)
        if _area2d(polygon) < 0:
            polygon = list(reversed(polygon))
        d = depth / 2
        v: list[Vec] = [(x, d, z) for x, z in polygon] + [(x, -d, z) for x, z in polygon]
        f: list[tuple[tuple[int, ...], str]] = [
            (tuple(range(n, 2 * n)), _sw(swatch, "front")),  # -Y face, CCW seen from -Y
            (tuple(reversed(range(n))), _sw(swatch, "back")),  # +Y face
        ]
        for i in range(n):
            j = (i + 1) % n
            f.append(((i, j, n + j, n + i), _sw(swatch, "side")))
        return self._add(v, f, xf, name)

    def blob(self, radii: Vec, swatch: str, rng, xf: Xf | None = None, detail: int = 1, jitter: float = 0.12, name: str = "blob") -> int:
        """Low-poly rock/foliage lump: a lathe sphere (6, 8 or 10 sides) with per-vertex jitter.

        The jitter comes from a child stream seeded by two draws of ``rng``, so the parent stream
        advances by the same amount at every ``detail`` and LODs keep the layout (ADR-0002).
        """
        rng = type(rng)(rng.next_u32(), rng.next_u32())
        sides = 6 if detail == 0 else 8 if detail == 1 else 10
        rings = 3 if detail == 0 else 4 if detail == 1 else 5
        prof = [(0.0, -1.0)]
        for k in range(1, rings):
            a = math.pi * k / rings
            prof.append((math.sin(a), -math.cos(a)))
        prof.append((0.0, 1.0))
        pid = self.lathe(prof, sides, swatch, Xf(), name=name, phase_deg=rng.uniform(0, 360 / sides))
        idxs = sorted({i for f in self.faces if f.part == pid for i in f.verts})
        xf = xf or Xf()
        for i in idxs:
            x, y, z = self.verts[i]
            k = 1.0 + rng.uniform(-jitter, jitter)
            local = (x * radii[0] * k, y * radii[1] * k, (z + 1.0) * radii[2] * (1.0 + rng.uniform(-jitter, jitter) * 0.5))
            self.verts[i] = xf.apply(local)
        self.triangulate(pid)  # jittered quads are not planar
        return pid

    def triangulate(self, pid: int) -> None:
        """Splits the faces of one part into triangles (fan), e.g. after non-planar jitter."""
        out: list[Face] = []
        for f in self.faces:
            if f.part != pid or len(f.verts) == 3:
                out.append(f)
                continue
            v = f.verts
            for k in range(1, len(v) - 1):
                out.append(Face((v[0], v[k], v[k + 1]), f.swatch, f.part))
        self.faces = out

    def quad(self, corners: list[Vec], swatch: str, xf: Xf | None = None, name: str = "quad", double_sided: bool = True) -> int:
        """An open card (leaves, cloth, water). Declared open: excluded from manifold checks."""
        n = len(corners)
        f = [(tuple(range(n)), swatch)]
        if double_sided:
            f.append((tuple(reversed(range(n))), swatch))
        return self._add(list(corners), f, xf, name, closed=False)

    # ------------------------------------------------------------------ queries
    def tris(self) -> int:
        return sum(len(f.verts) - 2 for f in self.faces)

    def bounds(self) -> tuple[Vec, Vec]:
        xs, ys, zs = zip(*self.verts, strict=True)
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    def translate(self, d: Vec) -> None:
        self.verts = [(x + d[0], y + d[1], z + d[2]) for x, y, z in self.verts]

    def compact(self) -> None:
        """Drops unreferenced vertices (keeps order)."""
        used = sorted({i for f in self.faces for i in f.verts})
        remap = {old: new for new, old in enumerate(used)}
        self.verts = [self.verts[i] for i in used]
        for f in self.faces:
            f.verts = tuple(remap[i] for i in f.verts)

    def geometry_hash(self) -> str:
        """SHA-256 of positions rounded to 0.1 mm, face indices and swatches (R5 §3.1)."""
        h = hashlib.sha256()
        for x, y, z in self.verts:
            h.update(f"{round(x * 10000)},{round(y * 10000)},{round(z * 10000)};".encode())
        for f in self.faces:
            h.update(("f" + ",".join(map(str, f.verts)) + ":" + f.swatch + ";").encode())
        return h.hexdigest()


def _area2d(poly: list[tuple[float, float]]) -> float:
    a = 0.0
    for i, (x1, y1) in enumerate(poly):
        x2, y2 = poly[(i + 1) % len(poly)]
        a += x1 * y2 - x2 * y1
    return a / 2
