from pathlib import Path
import bpy,sys,os,time,math
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sc=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'export' in args:
 bpy.ops.export_scene.gltf(filepath=str(root/'game'/'Bund.glb'),export_format='GLB',export_cameras=False,export_lights=False,export_animations=False,export_extras=False,export_yup=True)
else:
 (root/'review').mkdir(exist_ok=True)
 sc.cycles.device='CPU'
 if sys.platform=='darwin':
  p=bpy.context.preferences.addons['cycles'].preferences
  p.compute_device_type='METAL';p.refresh_devices()
  for d in p.devices:d.use=d.type=='METAL';print('DEVICE',d.name,d.use)
  if any(d.use for d in p.devices):sc.cycles.device='GPU'
 sc.cycles.samples=5;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_use_gpu=sc.cycles.device=='GPU';sc.cycles.max_bounces=3
 sc.render.use_persistent_data=True;sc.render.resolution_percentage=60
 sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95
 cam=bpy.data.objects.new('Viewer',bpy.data.cameras.new('Street'));sc.collection.objects.link(cam);sc.camera=cam
 cam.data.clip_end=1400
 def look(loc,at,mm):
  cam.location=loc;cam.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=mm
 def shoot(n):
  sc.render.filepath=str(root/'review'/(n+'.jpg'));t=time.monotonic()
  bpy.ops.render.render(write_still=True);print('WROTE',n,time.monotonic()-t,flush=True)
 if 'survey' in args:
  for i,(loc,at,mm) in enumerate([((2,-97,2.3),(1,-76,1.95),25),((9,4,3),(-19,43,14),18),((-5,-41,1.24),(64,-4,13),25),((4,152,2.1),(1,187,2.55),27)]):
   look(loc,at,mm);shoot('block'+str(i))

 if 'pictures' in args or 'assemble' in args:
  with bpy.data.libraries.load(str(root/'art'/'car.blend'),link=False) as (a,b):
   b.objects=a.objects
  garage=bpy.data.collections.new('60 / Vantage • Roadster');sc.collection.children.link(garage)
  for o in b.objects:
   if o:garage.objects.link(o)
  body=bpy.data.objects['Vantage'];body.location=(2.3,-55,.006)
  sc.cycles.samples=12;sc.cycles.max_bounces=4
  sc.cycles.sample_clamp_indirect=4
  sc.render.resolution_percentage=100
  sc.render.image_settings.quality=98
  bpy.context.preferences.filepaths.save_version=0
  for i,(pos,off,aim,mm) in enumerate([((2.3,-55,.006),(-5.97,-3.03,1.14),(.0,.12,1.56),29),((3.35,-23,.006),(4.16,5.31,1.41),(0,.25,.83),48),((2.14,-6,.006),(-.36,-.532,1.086),(-.243,1.17,.61),15),((2.06,-74,.006),(3.55,-5.67,2.31),(0,-.32,.86),45)]):
   body.location=pos
   look(Vector(pos)+Vector(off),Vector(pos)+Vector(aim),mm)
   cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(Vector(off)-Vector(aim)).length if i!=2 else .74
   cam.data.dof.aperture_fstop=6.3 if i!=2 else 4.8
   if i==0:
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'HuangpuGT.blend'),compress=True)
    if 'assemble' in args:break
   shoot('Cycles_'+str(i))
