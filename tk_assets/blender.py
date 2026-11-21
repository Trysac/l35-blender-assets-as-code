"""Blender side of the pipeline (import only inside Blender): Mesh -> bpy object with palette UVs,
collision, glTF/FBX export and Workbench previews. Nothing here changes geometry, so the
geometry hash of tk_assets.mesh stays the determinism reference (R5 §3.1)."""

from __future__ import annotations

import math
import os
from pathlib import Path

import bpy  # type: ignore[import-not-found]

from .mesh import Mesh
from .palette import Palette, tone_for_normal

BG = (0.85, 0.83, 0.79)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Security (L35 §8): never run scripts embedded in .blend files.
    bpy.context.preferences.filepaths.use_scripts_auto_execute = False


def palette_material(atlas: Path) -> bpy.types.Material:
    mat = bpy.data.materials.get("M_TrysacPalette")
    if mat:
        return mat
    mat = bpy.data.materials.new("M_TrysacPalette")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(atlas), check_existing=True)
    img.name = "T_Palette_256"
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def to_object(mesh: Mesh, name: str, pal: Palette, mat) -> bpy.types.Object:
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in mesh.verts], [], [f.verts for f in mesh.faces])
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for poly, f in zip(me.polygons, mesh.faces, strict=True):
        u, v = pal.uv(f.swatch, tone_for_normal(poly.normal.z))
        for li in poly.loop_indices:
            uv.data[li].uv = (u, v)
        poly.use_smooth = False
    me.materials.append(mat)
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def collision_mesh(mesh: Mesh, kind: str) -> Mesh:
    """Simplified collision (R5 §4): box, or an 8-sided prism for round props ('capsule'/'hull'),
    both well under 64 vertices."""
    (x0, y0, z0), (x1, y1, z1) = mesh.bounds()
    c = Mesh()
    from .mesh import Xf

    if kind == "box":
        c.box((max(x1 - x0, 0.02), max(y1 - y0, 0.02), max(z1 - z0, 0.02)), "black", Xf(at=((x0 + x1) / 2, (y0 + y1) / 2, z0)), name="collision")
    else:
        r = max(x1 - x0, y1 - y0) / 2
        c.prism(r / math.cos(math.pi / 8), max(z1 - z0, 0.02), 8, "black", Xf(at=((x0 + x1) / 2, (y0 + y1) / 2, z0)), phase_deg=22.5, name="collision")
    return c


def collision_object(mesh: Mesh, name: str) -> bpy.types.Object:
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in mesh.verts], [], [f.verts for f in mesh.faces])
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.display_type = "WIRE"
    return obj


def select_only(objs) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def export_glb(objs, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    select_only(objs)
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_animations=False,
        export_extras=False,
        export_texcoords=True,
        export_normals=True,
    )


def export_fbx(objs, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    select_only(objs)
    bpy.ops.export_scene.fbx(
        filepath=str(path),
        use_selection=True,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS",
        mesh_smooth_type="FACE",
        use_mesh_modifiers=True,
        path_mode="COPY",
        embed_textures=True,
        bake_anim=False,
        axis_forward="-Y",
        axis_up="Z",
    )


def setup_preview(size: int) -> bpy.types.Object:
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "TEXTURE"
    sh.show_cavity = True
    sh.cavity_type = "WORLD"
    sh.show_object_outline = True
    sh.object_outline_color = (0.12, 0.12, 0.14)
    world = bpy.data.worlds.get("PreviewWorld") or bpy.data.worlds.new("PreviewWorld")
    world.color = BG
    sc.world = world
    sh.background_type = "WORLD"
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    return cam


def frame_camera(cam, mesh: Mesh, yaw_deg: float = 45.0) -> None:
    """Fixed isometric view (pitch 35.264°, yaw 45°) fitted to the bounds."""
    (x0, y0, z0), (x1, y1, z1) = mesh.bounds()
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    radius = max(0.1, math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2 + (z1 - z0) ** 2) / 2)
    pitch = math.radians(90 - 35.264)
    yaw = math.radians(yaw_deg)
    d = radius * 4
    cam.location = (cx + d * math.sin(pitch) * math.sin(yaw), cy - d * math.sin(pitch) * math.cos(yaw), cz + d * math.cos(pitch))
    cam.rotation_euler = (pitch, 0.0, yaw)
    cam.data.ortho_scale = radius * 2.25
    cam.data.clip_end = d * 4


def render(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def remove(objs) -> None:
    for o in objs:
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if data is not None and data.users == 0:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)


def thumbnail(src: Path, dst: Path, size: int = 256, height: int | None = None) -> None:
    """WebP thumbnail of a preview for the gallery (Blender writes WebP natively)."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    img = bpy.data.images.load(str(src))
    img.scale(size, height or size)
    img.filepath_raw = str(dst)
    img.file_format = "WEBP"
    img.save()
    bpy.data.images.remove(img)


def blender_version() -> str:
    return bpy.app.version_string


def quiet() -> None:
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
