"""Discovers generators (generators/<KIT>/<asset>.py) and their published variants
(<asset>.variants.yaml, written in the JSON subset of YAML so no YAML library is needed inside
Blender's Python — ADR-0003)."""

from __future__ import annotations

import importlib.util
import json
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Any

from . import shapes
from .mesh import Mesh
from .meta import AssetMeta, Context, Params

ROOT = Path(__file__).resolve().parents[1]
KITS = ("NAT", "SIE", "CMP")


@dataclass
class Variant:
    name: str
    seed: int
    params: dict[str, Any]


@dataclass
class Asset:
    meta: AssetMeta
    module: ModuleType
    variants: list[Variant]
    path: Path

    @property
    def id(self) -> str:
        return self.meta.id

    def params(self, v: Variant) -> Params:
        return self.module.P(**v.params)

    def build(self, v: Variant, lod: int = 0) -> Mesh:
        """One LOD. Lower LODs replay the centring offsets of LOD0 (pivot never jumps, CR-1)."""
        p = self.params(v)
        record: list = []
        if lod > 0:
            token = shapes.anchoring("record", record)
            try:
                self.module.build(p, v.seed, Context(self.meta.id, lod=0))
            finally:
                shapes.end_anchoring(token)
        token = shapes.anchoring("record" if lod == 0 else "replay", record)
        try:
            mesh = self.module.build(p, v.seed, Context(self.meta.id, lod=lod))
        finally:
            shapes.end_anchoring(token)
        if not isinstance(mesh, Mesh):
            raise TypeError(f"{self.meta.id}.build must return tk_assets.Mesh")
        mesh.compact()
        return mesh

    def lods(self, v: Variant) -> list[Mesh]:
        """LOD0 plus the LODs the budget class allows, kept only when they cut >= 40 % of the
        triangles of the previous level (R5 §4)."""
        out = [self.build(v, 0)]
        for lod in (1, 2):
            if self.meta.budget[lod] is None:
                break
            m = self.build(v, lod)
            if m.tris() > 0.6 * out[-1].tris():
                break
            out.append(m)
        return out

    def variant(self, name: str) -> Variant:
        for v in self.variants:
            if v.name == name:
                return v
        raise KeyError(f"{self.meta.id} has no variant '{name}'")


def _load_module(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"generators.{path.parent.name}.{path.stem}", path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for name in ("P", "META", "build"):
        if not hasattr(mod, name):
            raise AttributeError(f"{path}: generator must define {name}")
    return mod


def load_variants(path: Path) -> list[Variant]:
    data = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for name in sorted(data):
        entry = data[name]
        seed = entry["seed"]
        if not isinstance(seed, int) or not 0 <= seed < 2**64:
            raise ValueError(f"{path}: variant {name} needs an integer u64 seed")
        out.append(Variant(name, seed, dict(entry.get("params", {}))))
    if not out:
        raise ValueError(f"{path}: at least one variant")
    return out


def discover(root: Path = ROOT, only: str | None = None) -> list[Asset]:
    assets = []
    for kit in KITS:
        d = root / "generators" / kit
        if not d.is_dir():
            continue
        for path in sorted(d.glob("*.py")):
            if path.name.startswith("_"):
                continue
            mod = _load_module(path)
            meta: AssetMeta = mod.META
            if only and meta.id != only:
                continue
            if meta.kit != kit:
                raise ValueError(f"{path}: META.kit {meta.kit} does not match folder {kit}")
            vpath = path.with_suffix(".variants.yaml")
            assets.append(Asset(meta, mod, load_variants(vpath), path))
    ids = [a.id for a in assets]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate asset ids")
    return assets
