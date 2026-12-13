"""Open the archived street, append the driver, render editorial frames without touching masters."""
from pathlib import Path
import bpy,os
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'HuangpuGT.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
variant={'portrait':'Portrait','riviera':'Riviera'}.get(os.environ.get('DRIVER_VARIANT'),'')
model=root/'art'/variant/'Driver.blend'
prefix=(variant or 'Cycles')+'_'
with bpy.data.libraries.load(str(model),link=False) as (lib,instance):
    instance.objects=lib.objects
for ob in instance.objects:
    s.collection.objects.link(ob)
# Place the two restoration meshes at their game origins.
for ob in list(s.objects):
    if 'Hongkong and Shanghai Bank' in ob.name or 'Customs House' in ob.name:
        ob.hide_render=True
        ob.hide_viewport=True
for title in ('HSBC','Customs'):
    with bpy.data.libraries.load(str(root/'art'/(title+'.blend')),link=False) as (lib,instance):
        instance.objects=lib.objects
    for ob in instance.objects:
        if ob.type=='MESH':
            s.collection.objects.link(ob)
car=bpy.data.objects['Vantage']
bpy.data.objects['Driver'].parent=car
s.cycles.device='CPU'
s.cycles.samples=int(os.getenv('SAMPLES',12))
s.cycles.use_denoising=True
s.cycles.denoising_use_gpu=False
s.cycles.max_bounces=4
s.render.threads_mode='FIXED'
s.render.threads=int(os.getenv('NTHREADS',2))
s.render.use_persistent_data=True
s.render.resolution_percentage=int(os.getenv('SCALE',100))
s.render.resolution_x=1600
s.render.resolution_y=900
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=97
# A soft bounce from the dashboard, positioned relative to the seat.
bpy.ops.object.light_add(type='AREA',location=(0,0,0))
bounce=bpy.context.object
bounce.parent=car
bounce.location=(-.238,.26,1.235)
bounce.rotation_euler=(Vector((-.395,-.381,1.077))-bounce.location).to_track_quat('-Z','Y').to_euler()
bounce.data.energy=3
bounce.data.shape='DISK'
bounce.data.size=.57
bounce.data.color=(1,.88,.76)
cam=s.camera
cam.data.dof.use_dof=True
for title,y,eye,target,lens,stop in [
    ('Face',-48,(-.264,.046,1.104),(-.393,-.381,1.068),25,4.5),
    ('Profile',-48,(-1.37,-.116,1.139),(-.37,-.388,1.036),56,4.0),
    ('Driver',-59,(-1.77,-.178,1.203),(-.36,-.275,.96),46,3.7),
    ('Roadster',-57,(-5.91,-3.32,1.25),(0,.09,1.47),29,7.1),
    ('Wheel',-7,(-.395,-.505,1.078),(-.295,.96,.71),14,5.0)
]:
    if os.getenv('VIEWS') and title not in os.getenv('VIEWS').split(','): continue
    car.location=(2.12,y,.006)
    for part in ('DriverHead','DriverBody'):
        obj=bpy.data.objects[part]
        # Blender's per-object render flag does not hide the hair, brows
        # and mouth insert parented to the driver in the wheel camera.
        for piece in (obj,*obj.children_recursive):
            piece.hide_render=title=='Wheel'
    cam.location=car.location+Vector(eye)
    cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    cam.data.dof.focus_distance=(Vector(eye)-Vector((-.395,-.358,1.081))).length if title in ('Face','Driver','Profile') else (.74 if title=='Wheel' else Vector(eye).length)
    cam.data.dof.aperture_fstop=stop
    s.render.filepath=str(root/'review'/(prefix+title+'.jpg'))
    if os.environ.get('SAVE_SET') == title:
        (root/'build').mkdir(exist_ok=True)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(root/'build'/('HuangpuGT_'+(variant or 'AfterHours')+'.blend')),compress=True,copy=True)
    if not os.environ.get('NO_RENDER'):
        (root/'review').mkdir(exist_ok=True)
        bpy.ops.render.render(write_still=True)
