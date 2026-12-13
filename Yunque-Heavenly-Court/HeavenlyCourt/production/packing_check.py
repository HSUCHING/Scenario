"""Inspect the saved palace in a fresh file without rebuilding or rendering."""
import bpy
from mathutils import Vector

s = bpy.context.scene
print("SCALE", s.unit_settings.system, s.unit_settings.scale_length)
print("PROJECT", bpy.data.filepath)
print("LINKED", [lib.filepath for lib in bpy.data.libraries])
print("EXTERNAL FILES", list(bpy.utils.blend_paths(absolute=True, packed=False)))
print("MISSING TEXTURES", [im.name for im in bpy.data.images if im.source == "FILE" and not im.packed_file])
print("RENDER", s.render.engine, s.view_settings.view_transform, s.view_settings.look, s.render.use_motion_blur, s.render.motion_blur_shutter)
print("FRAMES", s.frame_start, s.frame_end, "FPS", s.render.fps / s.render.fps_base)
for marker in sorted(s.timeline_markers, key=lambda m: m.frame):
    s.frame_set(marker.frame)
    cam=s.camera
    assert cam == marker.camera
    dof=cam.data.dof
    print("SHOT",marker.frame,cam.name,round(cam.data.lens,1),"DoF",dof.use_dof,round(dof.aperture_fstop,1),tuple(round(v,2) for v in cam.location))
print("GEOMETRY BOUNDS (collection, mesh objects, min XYZ, max XYZ in metres)")
for collection in s.collection.children:
    if collection.name[:2] not in {str(i) for i in range(19,31)}:
        continue
    meshes=[ob for ob in collection.all_objects if ob.type=="MESH" and not ob.hide_render]
    pts=[ob.matrix_world @ Vector(v) for ob in meshes for v in ob.bound_box]
    if pts:
        print(collection.name,len(meshes),[tuple(round(fn(p[i] for p in pts),2) for i in range(3)) for fn in (min,max)])
print("INSPECTION COMPLETE")
