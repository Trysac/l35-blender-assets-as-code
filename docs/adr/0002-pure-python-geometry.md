# ADR-0002 — Geometry in pure Python; Blender only converts, exports and renders

- Status: accepted · Date: 2026-11-21

## Context
R5 §3 shows `build(...) -> bpy.types.Object` and R5 §4 makes LODs with `Decimate` (planar +
collapse). Building inside Blender ties tests and determinism to a Blender process and version;
collapse decimation moves vertices across faces of different palette cells and blends their UVs
(colour bleeding).

## Decision
`build` returns a `tk_assets.Mesh` (pure Python: vertices, faces, swatch per face, closed/open
parts). The geometry hash, all geometry checks and the pytest suite run without Blender.
`tk_assets.blender` converts the mesh (palette UVs from the face normal), adds collision, exports
glb/fbx and renders. LODs are **re-generated** with fewer facets (`ctx.detail`, `ctx.keep`) from
the same stream, so they keep the layout, stay watertight and keep clean UVs; a LOD is kept only
if it removes at least 40 % of the triangles (R5 §4 rule).

## Consequences
- The 230 tests run in about 4 s without Blender; hashes are equal in CPython 3.14 and in the
  Python 3.11 bundled with Blender.
- Generators cannot use Geometry Nodes or `bmesh` operators; the primitive library covers the
  low-poly style (box, prism, lathe, extrude, blob, heightfield...).
