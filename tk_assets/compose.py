"""Sample scenes from R4 layouts (L34 `pgk` results): a town square from `building.floorplan`, a
forest clearing from `cave.cellular` and a camp from `path.td_route`. Pure Python: returns
placements (asset, variant, position, rotation); tools/compose.py instantiates them in Blender and
the same JSON rebuilds the scene in Godot, Unity or Unreal (R5 §7).

World mapping of the R4 grid: one cell = 2 m, x east, R4 y grows south so world Y = -2·y (north is
+Y), floor height 3 m, Z up.
"""

from __future__ import annotations

import base64
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from .rng import Pcg32

CELL = 2.0
FLOOR_H = 3.0
# Offset that keeps a rotated 2 x 2 tile on its cell (rotation is about the tile corner/pivot).
TILE_OFFSET = {0: (0.0, 0.0), 90: (CELL, 0.0), 180: (CELL, CELL), 270: (0.0, CELL)}


@dataclass(frozen=True)
class Placement:
    asset: str
    variant: str
    x: float
    y: float
    z: float
    rot_z: int

    def as_dict(self) -> dict:
        return asdict(self)


def decode_layer(layer: dict, n: int) -> list[int]:
    raw = base64.b64decode(layer["data"])
    out: list[int] = []
    step = 2 if layer["encoding"] == "u8-rle-base64" else 3
    for i in range(0, len(raw) - step + 1, step):
        v = raw[i + 1] if step == 2 else raw[i + 1] | (raw[i + 2] << 8)
        out.extend([v] * raw[i])
    if len(out) != n:
        raise ValueError(f"layer decodes to {len(out)} cells, expected {n}")
    return out


def cell_corner(x: int, y: int) -> tuple[float, float]:
    """South-west corner (min X, min Y) of R4 cell (x, y)."""
    return (x * CELL, -(y + 1) * CELL)


def tile(asset: str, variant: str, x: int, y: int, z: float = 0.0, rot: int = 0) -> Placement:
    cx, cy = cell_corner(x, y)
    ox, oy = TILE_OFFSET[rot]
    return Placement(asset, variant, cx + ox, cy + oy, z, rot)


def edge(asset: str, variant: str, x: int, y: int, side: int, z: float) -> Placement:
    """A wall-like module (local: along +X from 0 to 2 m, thickness towards +Y) on one side of a
    cell, thickness inside the cell. side: 0 N, 1 E, 2 S, 3 W (R4 directions)."""
    cx, cy = cell_corner(x, y)
    if side == 2:
        return Placement(asset, variant, cx, cy, z, 0)
    if side == 0:
        return Placement(asset, variant, cx + CELL, cy + CELL, z, 180)
    if side == 1:
        return Placement(asset, variant, cx + CELL, cy, z, 90)
    return Placement(asset, variant, cx, cy + CELL, z, 270)


def prop_at(asset: str, variant: str, x: int, y: int, rng: Pcg32, z: float = 0.0, jitter: float = 0.4) -> Placement:
    cx, cy = cell_corner(x, y)
    return Placement(asset, variant, cx + CELL / 2 + rng.uniform(-jitter, jitter), cy + CELL / 2 + rng.uniform(-jitter, jitter), z, rng.range(0, 3) * 90)


MODULE_FOR = {"wall": "SIE_wall_plain", "wall_window": "SIE_wall_window", "door": "SIE_wall_door"}


def town(layout: dict, seed: int = 1) -> list[Placement]:
    """Building from `building.floorplan` placements, on grass with a ring of village props."""
    rng = Pcg32.for_asset(seed, "scene.town")
    w, h = layout["grid"]["w"], layout["grid"]["h"]
    floors = layout["params"]["floors"]
    out: list[Placement] = []
    margin = 2
    for y in range(-margin, h + margin):
        for x in range(-margin, w + margin):
            inside = 0 <= x < w and 0 <= y < h
            if not inside:
                path = y == h and x in (w // 2 - 1, w // 2) or (y > h and x == w // 2)
                out.append(tile("NAT_path" if path else "NAT_terrain_flat", "a", x, y))
    lift = 0.3  # terrain top
    for p in layout["placements"]:
        z = lift + p["floor"] * FLOOR_H
        mod = p["module"]
        if mod == "floor":
            out.append(tile("SIE_floor", "a" if p["floor"] == 0 else "b", p["x"], p["y"], z - 0.15))
        elif mod in MODULE_FOR:
            variant = "a" if p["floor"] == 0 else "b"
            out.append(edge(MODULE_FOR[mod], variant, p["x"], p["y"], p["rot"], z))
        elif mod == "corner":
            cx, cy = cell_corner(p["x"], p["y"])
            ox = 0.0 if p["rot"] in (0, 3) else CELL - 0.3
            oy = CELL - 0.3 if p["rot"] in (0, 1) else 0.0
            out.append(Placement("SIE_corner", "a", cx + ox, cy + oy, z, 0))
        elif mod in ("roof_flat", "roof_edge"):
            out.append(tile("SIE_roof_ridge", "a", p["x"], p["y"], lift + floors * FLOOR_H))
    ring = [
        ("SIE_bench", "a"),
        ("SIE_well", "a"),
        ("SIE_lamp", "a"),
        ("SIE_lamp", "b"),
        ("SIE_flowerpot", "a"),
        ("SIE_cantaro", "a"),
        ("SIE_wheelbarrow", "b"),
        ("SIE_table", "a"),
        ("SIE_basket", "a"),
        ("SIE_clothesline", "a"),
        ("NAT_tree_quenua", "a"),
        ("NAT_bush_flowering", "a"),
    ]
    spots = [(x, y) for y in range(-margin, h + margin) for x in range(-margin, w + margin) if not (0 <= x < w and 0 <= y < h) and x != w // 2]
    rng.shuffle(spots)
    for (asset, variant), (x, y) in zip(ring, spots, strict=False):
        out.append(prop_at(asset, variant, x, y, rng, lift))
    return out


def forest(layout: dict, seed: int = 2) -> list[Placement]:
    """Clearing from `cave.cellular`: floor cells are open grass, wall cells are woodland."""
    rng = Pcg32.for_asset(seed, "scene.forest")
    w, h = layout["grid"]["w"], layout["grid"]["h"]
    cells = decode_layer(layout["grid"]["layers"]["tiles"], w * h)
    trees = [("NAT_tree_pine", "a"), ("NAT_tree_pine", "b"), ("NAT_tree_pine", "c"), ("NAT_tree_eucalyptus", "a"), ("NAT_tree_quenua", "b")]
    under = [("NAT_bush_round", "a"), ("NAT_bush_tall", "b"), ("NAT_rock_medium", "a"), ("NAT_rock_large", "a"), ("NAT_stump", "a"), ("NAT_log_fallen", "a")]
    open_ = [("NAT_flowers", "a"), ("NAT_ichu_tuft", "a"), ("NAT_mushrooms", "a"), ("NAT_rock_small", "a"), ("NAT_puddle", "a"), ("NAT_rock_flat", "a")]
    out: list[Placement] = []
    for y in range(h):
        for x in range(w):
            out.append(tile("NAT_terrain_flat", rng.choice(["a", "c"]), x, y))
            if cells[y * w + x] == 0:
                a, v = rng.choice(trees)
                out.append(prop_at(a, v, x, y, rng, 0.3))
                if rng.chance(35):
                    a, v = rng.choice(under)
                    out.append(prop_at(a, v, x, y, rng, 0.3, jitter=0.7))
            elif rng.chance(30):
                a, v = rng.choice(open_)
                out.append(prop_at(a, v, x, y, rng, 0.3, jitter=0.6))
    return out


def camp(layout: dict, seed: int = 3) -> list[Placement]:
    """Camp along a `path.td_route` trail: path tiles, camp props on buildable cells."""
    rng = Pcg32.for_asset(seed, "scene.camp")
    w, h = layout["grid"]["w"], layout["grid"]["h"]
    cells = decode_layer(layout["grid"]["layers"]["tiles"], w * h)
    out: list[Placement] = []
    for y in range(h):
        for x in range(w):
            v = cells[y * w + x]
            if v == 1:
                horiz = (x > 0 and cells[y * w + x - 1] == 1) or (x < w - 1 and cells[y * w + x + 1] == 1)
                vert = (y > 0 and cells[(y - 1) * w + x] == 1) or (y < h - 1 and cells[(y + 1) * w + x] == 1)
                out.append(tile("NAT_path", "a", x, y, rot=90 if horiz and not vert else 0))
            else:
                out.append(tile("NAT_terrain_flat", "b", x, y))
    kit = [
        ("CMP_tent", "a"),
        ("CMP_tent", "b"),
        ("CMP_campfire", "a"),
        ("CMP_crate_small", "a"),
        ("CMP_crate_large", "a"),
        ("CMP_barrel", "a"),
        ("CMP_firewood", "a"),
        ("CMP_cot", "a"),
        ("CMP_backpack", "a"),
        ("CMP_pot", "a"),
        ("CMP_lantern", "a"),
        ("CMP_map_table", "a"),
    ]
    build = [(x, y) for y in range(h) for x in range(w) if cells[y * w + x] == 2]
    rng.shuffle(build)
    for (asset, variant), (x, y) in zip(kit, build, strict=False):
        out.append(prop_at(asset, variant, x, y, rng, 0.3, jitter=0.3))
    for m in layout["markers"]:
        if m["kind"] == "spawn":
            out.append(prop_at("CMP_signpost", "a", m["x"], m["y"], rng, 0.3, jitter=0.0))
        if m["kind"] == "goal":
            out.append(prop_at("CMP_platform", "a", m["x"], m["y"], rng, 0.3, jitter=0.0))
    for k, (x, y) in enumerate(build[len(kit) : len(kit) + 8]):
        a = ["NAT_tree_pine", "NAT_bush_round", "NAT_rock_medium", "NAT_ichu_tuft"][k % 4]
        out.append(prop_at(a, "a", x, y, rng, 0.3))
    return out


SCENES = {"town": town, "forest": forest, "camp": camp}


def compose(name: str, layouts_dir: Path) -> list[Placement]:
    layout = json.loads((layouts_dir / f"{name}.layout.json").read_text(encoding="utf-8"))
    if layout.get("status") != "ok":
        raise ValueError(f"layout {name} is not ok")
    return SCENES[name](layout)


def scene_json(name: str, placements: list[Placement]) -> dict:
    return {"schema": "scene-layout.v1", "scene": name, "cell_m": CELL, "floor_h_m": FLOOR_H, "up": "Z", "placements": [p.as_dict() for p in placements]}
