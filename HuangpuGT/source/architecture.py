"""Render the model elevations on a simple architectural set for comparison with Bund.png.
No image of the buildings is used by any material. Units in metres.
"""
from pathlib import Path
from math import pi
import bpy
from mathutils import Vector
import os

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
for title in ('HSBC','Customs'):
    with bpy.data.libraries.load(str(root/'art'/(title+'.blend')),link=False) as (a,b):
        b.objects=a.objects
    for o in b.objects:
        if o.type=='MESH':s.collection.objects.link(o)

def slab(name,location,size,color,material=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=location)
    obj=bpy.context.object
    obj.name=name
    obj.dimensions=size
    if material is None:
        material=bpy.data.materials.new(name)
        material.use_nodes=True
        b=material.node_tree.nodes.get('Principled BSDF').inputs
        b['Base Color'].default_value=(*color,1)
        b['Roughness'].default_value=.78
    obj.data.materials.append(material)
    return material

s.world=bpy.data.worlds.new('Winter light')
s.world.use_nodes=True
tree=s.world.node_tree
env=tree.nodes.new('ShaderNodeTexEnvironment')
env.image=bpy.data.images.load(str(root/'game/day.hdr'))
vec=tree.nodes.new('ShaderNodeTexCoord')
mapping=tree.nodes.new('ShaderNodeMapping')
mapping.inputs['Rotation'].default_value[2]=-1.17
tree.links.new(vec.outputs['Generated'],mapping.inputs[0])
tree.links.new(mapping.outputs[0],env.inputs[0])
tree.links.new(env.outputs[0],tree.nodes['Background'].inputs[0])
tree.nodes['Background'].inputs[1].default_value=.72
slab('Road',(30,21,-.12),(650,400,.24),(.112,.113,.119))
slab('Granite curb',(-13.2,21,.068),(10.8,257,.136),(.38,.34,.30))
line=slab('White paint',(-6.49,21,.006),(.14,300,.012),(.68,.64,.53))
for i in range(21):slab('Dash',(-3.48,9*i-70,.01),(.15,3.76,.014),None,line)
bpy.ops.object.light_add(type='SUN',location=(.77,-.72,1.11))
sun=bpy.context.object
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.energy=3.8
sun.data.angle=.029
sun.data.color=(1,.871,.74)
bpy.ops.object.camera_add(location=(196,20,7.9),rotation=(pi/2,0,pi/2))
cam=s.camera=bpy.context.object
cam.data.lens=48
cam.data.shift_y=.185
cam.data.clip_end=1900
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=int(os.getenv('SAMPLES','10'))
s.cycles.use_denoising=True
s.cycles.denoising_use_gpu=False
s.cycles.max_bounces=3
s.render.threads_mode='FIXED'
s.render.threads=int(os.getenv('NTHREADS','3'))
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.resolution_x=int(os.getenv('WIDTH','2400'))
s.render.resolution_y=s.render.resolution_x//2
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=98
(root/'review').mkdir(exist_ok=True)
s.render.filepath=str(root/'review'/'Elevation.jpg')
bpy.ops.render.render(write_still=True)
