"""Calibrated face checks in Blender Cycles. Dimensions in metres."""
import bpy
from mathutils import Vector
from pathlib import Path
import sys, math

args=sys.argv[sys.argv.index('--')+1:]
if args[0].endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=str(Path(args.pop(0)).resolve()),load_ui=False,use_scripts=False)
directory=Path(args[0]).resolve()
directory.mkdir(parents=True,exist_ok=True)
sz,spp=map(int,args[1:3])
s=bpy.context.scene
s.render.engine="CYCLES"
s.cycles.device="CPU"
s.cycles.samples=spp
s.cycles.use_denoising=True
s.cycles.denoising_use_gpu=False
s.cycles.max_bounces=4
s.render.use_persistent_data=True
s.render.threads_mode="FIXED"
s.render.threads=2
s.render.resolution_x=s.render.resolution_y=sz
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Overcast')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.404,.45,1)
eye=Vector((-.395,-.38,1.11))
def softbox(offset,energy,diameter,color):
    bpy.ops.object.light_add(type='AREA',location=eye+Vector(offset))
    ob=bpy.context.object
    ob.data.shape='DISK'
    ob.data.size=diameter
    ob.data.energy=energy
    ob.data.color=color
    ob.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
softbox((.55,.64,.54),12,.81,(1,.915,.84))
softbox((-.62,.57,.12),5,.58,(.865,.94,1))
softbox((-.33,-.58,.73),22,.53,(1,.88,.78))
bpy.ops.object.camera_add()
cam=s.camera=bpy.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=.28
cam.data.clip_start=.01
blink=bpy.data.objects['DriverHead'].data.shape_keys.key_blocks['Blink']
for name in args[3:]:
    yaw,v={'studio':(-7,0),'front':(0,0),'turn':(29,0),'profile':(90,0),'reverse':(-90,0),'blink':(14,1),'half':(10,.5),'other':(-34,0)}[name]
    angle=math.radians(yaw)
    p=Vector((-.395,-.45,1.11))
    cam.location=p+Vector((math.sin(angle),math.cos(angle),0))
    cam.rotation_euler=(p-cam.location).to_track_quat('-Z','Y').to_euler()
    blink.value=v
    s.render.filepath=str(directory/(name+'.png'))
    bpy.ops.render.render(write_still=True)
