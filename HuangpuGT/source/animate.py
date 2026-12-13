"""Transfer the actual Godot replay into native Blender F-curves. Open HuangpuGT.blend first."""
import bpy,math,numpy as np
from mathutils import Vector,Quaternion
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
cam=s.camera
s.frame_start=1;s.frame_end=1800;s.render.fps=60
s.render.filepath='//film/Cycles/frame_'
s.render.image_settings.quality=96
bpy.context.preferences.filepaths.save_version=0
s.render.use_persistent_data=True
s.render.use_motion_blur=False
s.cycles.samples=12
s.cycles.use_denoising=True
cam.data.dof.use_dof=False
cam.rotation_mode='QUATERNION'
body=bpy.data.objects['Vantage']
steer=bpy.data.objects['Steering']
wheels=[bpy.data.objects['Wheel'+n] for n in ('FL','FR','RL','RR')]
base=steer.rotation_euler.to_quaternion()
steer.rotation_mode='QUATERNION'
last=None
for i,j in [(0,'01 • Vantage'),(192,'02 • South Bund'),(324,'03 • Lujiazui'),(456,'04 • Customs House'),(618,'05 • Driver'),(801,'06 • Arcade'),(954,'07 • Nanjing Road'),(1158,'08 • Apex'),(1362,'09 • Riverside'),(1560,'10 • North loop')]:
 s.timeline_markers.new(j,frame=i+1)
def key(o,field,value):
 setattr(o,field,value)
 o.keyframe_insert(data_path=field,frame=k,group='Huangpu GT')
views=np.loadtxt(root/'film'/'frames'/'views.csv',delimiter=',')
assert len(views)==s.frame_end
for row in views:
 k=int(row[0])+1
 key(cam,'location',row[1:4])
 q=Vector(row[4:7]).to_track_quat('-Z','Y')
 if last is not None:q.make_compatible(last)
 last=q.copy()
 key(cam,'rotation_quaternion',q)
 if k==1 or row[7]!=views[k-2,7] or k==1800 or row[7]!=views[k,7]:
  key(cam.data,'lens',cam.data.sensor_width*.5*9/16/math.tan(math.radians(row[7])*.5))
 key(body,'location',row[8:11])
 yaw,spin,turn,pitch=row[11:]
 key(body,'rotation_euler',(pitch,turn*.018,yaw))
 key(steer,'rotation_quaternion',base@Quaternion((0,1,0),-turn*6.0))
 for i,w in enumerate(wheels):
  key(w,'rotation_euler',(-spin,0,turn if i<2 else 0))
for obj in [cam,cam.data,body,steer]+wheels:
 for layer in obj.animation_data.action.layers:
  for strip in layer.strips:
   for slot in strip.channelbags:
    for fc in slot.fcurves:
     for pt in fc.keyframe_points:pt.interpolation='LINEAR'
for k in (1,193,399,489,703,1100,1440,1799):
 s.frame_set(k)
 print('KEY',k,tuple(round(x,3) for x in body.location),tuple(round(x,3) for x in cam.location),round(cam.data.lens,2))
 assert (cam.location-Vector(views[k-1,1:4])).length<.0003
s.frame_set(399)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA'
   area.spaces.active.clip_end=1500
   area.spaces.active.overlay.show_overlays=False
   area.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'HuangpuGT_Drive.blend'),compress=True)
print('Saved native camera and vehicle animation',flush=True)
