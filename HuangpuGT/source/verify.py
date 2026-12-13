"""Readback of the packed Blender replay."""
from pathlib import Path
import numpy as np,bpy
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
a=np.loadtxt(root/'film/frames/views.csv',delimiter=',')
assert s.frame_end==len(a)==1800 and s.render.fps==60
print('BLENDER',bpy.app.version_string,s.render.engine,s.render.resolution_x,s.render.resolution_y,s.render.fps,s.frame_end,len(s.objects))
print('MARKERS',[(m.name,m.frame) for m in s.timeline_markers])
print('EXTERNAL',bpy.utils.blend_paths(absolute=True,packed=False)[:10])
print('PACKED IMAGES',sum(1 for im in bpy.data.images if im.packed_file))
print('TREES',sum(1 for o in s.objects if o.name.startswith('lane') and 'leaf' in o.name))
for n in ['Vantage','WheelFL','WheelFR','WheelRL','WheelRR','Steering']:
 assert n in s.objects and s.objects[n].animation_data
for m in s.timeline_markers:
 for k in [m.frame,min(1800,m.frame+46)]:
  s.frame_set(k);line=a[k-1]
  assert (s.camera.location-Vector(line[1:4])).length<.0004
  assert (s.objects['Vantage'].location-Vector(line[8:11])).length<.0004
  assert (s.camera.matrix_world.to_quaternion()@Vector((0,0,-1))-Vector(line[4:7])).length<.0004
  assert abs(s.objects['WheelFR'].rotation_euler.x+line[12])<.001
print('PASS source transforms across all ten camera cuts')
