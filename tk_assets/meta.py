"""Generator contract of R5 §3: Params (validated parameters), AssetMeta and Context."""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from typing import Any

from .rng import Pcg32

KINDS = ("prop", "module")
SIZES = ("small", "medium", "large", "module")

# R5 §5 budgets: LOD0, LOD1, LOD2 triangles (None = that LOD is not produced).
BUDGETS: dict[str, tuple[int, int | None, int | None]] = {
    "small": (300, None, None),
    "medium": (800, 400, 120),
    "large": (1500, 700, 200),
    "module": (600, 300, None),
}


def rng_field(default: Any, lo: Any, hi: Any, doc: str = "") -> Any:
    """A parameter with an inclusive validated range."""
    return field(default=default, metadata={"range": (lo, hi), "doc": doc})


@dataclass(frozen=True)
class Params:
    """Base class: subclasses declare fields with `rng_field`; ranges are checked on creation."""

    def __post_init__(self) -> None:
        for f in dataclasses.fields(self):
            r = f.metadata.get("range")
            if r is None:
                continue
            v = getattr(self, f.name)
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                raise TypeError(f"{type(self).__name__}.{f.name} must be a number")
            if isinstance(r[0], int) and isinstance(r[1], int) and not isinstance(v, int):
                raise TypeError(f"{type(self).__name__}.{f.name} must be an integer")
            if not r[0] <= v <= r[1]:
                raise ValueError(f"{type(self).__name__}.{f.name}={v} outside [{r[0]}, {r[1]}]")

    def as_dict(self) -> dict[str, Any]:
        return dataclasses.asdict(self)


@dataclass(frozen=True)
class AssetMeta:
    id: str                      # e.g. "NAT_tree_pine"
    kit: str                     # NAT | SIE | CMP
    kind: str                    # prop | module
    size: str                    # small | medium | large | module (budget class)
    tags: tuple[str, ...] = ()
    collision: str = "box"       # box | capsule | hull
    open_parts_ok: bool = False  # declares one-sided cards (leaves, cloth, water)
    title: str = ""

    def __post_init__(self) -> None:
        if self.kind not in KINDS:
            raise ValueError(f"{self.id}: kind must be one of {KINDS}")
        if self.size not in SIZES:
            raise ValueError(f"{self.id}: size must be one of {SIZES}")
        if (self.kind == "module") != (self.size == "module"):
            raise ValueError(f"{self.id}: modules use the 'module' budget and only modules do")
        if not self.id.startswith(self.kit + "_"):
            raise ValueError(f"{self.id}: id must start with the kit code")

    @property
    def budget(self) -> tuple[int, int | None, int | None]:
        return BUDGETS[self.size]

    @property
    def mesh_name(self) -> str:
        return "SM_" + self.id


@dataclass
class Context:
    """What a generator may use: its deterministic stream and the grid constants."""

    asset_id: str
    lod: int = 0
    grid_m: float = 2.0
    floor_h: float = 3.0

    def rng(self, seed: int) -> Pcg32:
        """The same stream at every LOD: LODs differ in facet counts, never in layout."""
        return Pcg32.for_asset(seed, self.asset_id)

    def detail(self, lod0: int, lod1: int | None = None, lod2: int | None = None) -> int:
        """Facet/segment count for the current LOD (lower LODs fall back to the previous value)."""
        values = [lod0, lod1 if lod1 is not None else lod0, lod2 if lod2 is not None else (lod1 if lod1 is not None else lod0)]
        return values[self.lod]

    def keep(self, lod_max: int) -> bool:
        """True when an optional detail (small parts) is kept at this LOD."""
        return self.lod <= lod_max
