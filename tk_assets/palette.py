"""The single 256-swatch palette atlas (R5 §2): T_Palette_256.png, 16 x 16 cells of 16 px, each a
vertical gradient from hex_top to hex_bottom. Faces sample a cell at a tone row chosen from the face
normal (up-facing faces light, sides mid, down-facing dark), always 4 px inside the cell, so no
colour bleeds into a neighbour and swapping the atlas recolours the whole pack.
"""

from __future__ import annotations

import json
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path

CELL = 16
GRID = 16
SIZE = CELL * GRID
TONE_ROWS = {"top": 4, "side": 8, "bottom": 12}  # pixel row inside the cell (from its top)
MARGIN = 3  # validation: UVs must stay this far inside the cell


@dataclass(frozen=True)
class Swatch:
    index: int
    name: str
    hex_top: str
    hex_bottom: str


class Palette:
    def __init__(self, name: str, swatches: list[Swatch]) -> None:
        if len(swatches) != GRID * GRID:
            raise ValueError(f"palette {name}: expected 256 swatches, got {len(swatches)}")
        self.name = name
        self.swatches = swatches
        self._by_name = {s.name: s for s in swatches}
        if len(self._by_name) != len(swatches):
            raise ValueError(f"palette {name}: duplicate swatch names")

    @classmethod
    def load(cls, path: str | Path) -> Palette:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(d["name"], [Swatch(i, s["name"], s["hex_top"], s["hex_bottom"]) for i, s in enumerate(d["swatches"])])

    def index(self, name: str) -> int:
        try:
            return self._by_name[name].index
        except KeyError:
            raise KeyError(f"unknown swatch '{name}' in palette {self.name}") from None

    def has(self, name: str) -> bool:
        return name in self._by_name

    def uv(self, name: str, tone: str = "side") -> tuple[float, float]:
        """UV (Blender/glTF convention, v up) of a swatch at a tone row."""
        k = self.index(name)
        col, row = k % GRID, k // GRID
        px = col * CELL + CELL / 2 + 0.5  # texel centres, so NEAREST picks the same texel everywhere (CR-8)
        py = row * CELL + TONE_ROWS[tone] + 0.5
        return (px / SIZE, 1.0 - py / SIZE)

    def rgb(self, name: str, tone: str = "side") -> tuple[int, int, int]:
        s = self._by_name[name]
        t = (TONE_ROWS[tone] + 0.5) / CELL
        a, b = _hex(s.hex_top), _hex(s.hex_bottom)
        return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))  # type: ignore[return-value]

    def atlas_png(self) -> bytes:
        rows = []
        for y in range(SIZE):
            row = bytearray([0])
            r, ty = divmod(y, CELL)
            t = (ty + 0.5) / CELL
            for x in range(SIZE):
                s = self.swatches[r * GRID + x // CELL]
                a, b = _hex(s.hex_top), _hex(s.hex_bottom)
                row += bytes(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
            rows.append(bytes(row))
        return _png(SIZE, SIZE, b"".join(rows))


def tone_for_normal(nz: float) -> str:
    if nz > 0.5:
        return "top"
    if nz < -0.5:
        return "bottom"
    return "side"


def uv_inside_swatch(u: float, v: float) -> int | None:
    """Swatch index whose interior (MARGIN px) contains the UV, or None (bleeding risk)."""
    px, py = u * SIZE, (1.0 - v) * SIZE
    col, row = int(px // CELL), int(py // CELL)
    if not (0 <= col < GRID and 0 <= row < GRID):
        return None
    lx, ly = px - col * CELL, py - row * CELL
    if MARGIN <= lx <= CELL - MARGIN and MARGIN <= ly <= CELL - MARGIN:
        return row * GRID + col
    return None


def _hex(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _png(w: int, h: int, raw: bytes) -> bytes:
    def chunk(t: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + t + data + struct.pack(">I", zlib.crc32(t + data) & 0xFFFFFFFF)

    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
