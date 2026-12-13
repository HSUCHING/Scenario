import bpy,os,sys,random,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
from camera import cameras,sc
cameras()
R=random.Random(71)
def obj(pos,size,col=(.16,.13,.1),ball=False,rot=0):
    if ball:bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.5,location=pos)
    else:bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    o=bpy.context.object;o.color=(*col,1);o.scale=size;o.rotation_euler.x=rot
snow=(.83,.89,.95);rock=(.24,.3,.34);red=(.48,.08,.04);gold=(.86,.51,.2);roof=(.04,.06,.09)
obj((0,10,-1),(180,160,2),snow)
obj((0,69,5.5),(65,90,10.6),snow)
for side in (-1,1):
    for i in range(16):
        obj((side*R.uniform(40,70),i*10-26,7),(R.uniform(18,34),R.uniform(12,30),R.uniform(45,128)),rock,True)
    for i in range(13):
        y=i*2;z=y*.45
        obj((side*3.6,y,z+.56),(.28,.29,1.12),rock)
        if i%3==0:obj((side*4.8,y,z+1),(.82,.82,2),gold)
    obj((side*3.6,12,6.2),(.17,26.5,.18),rock,False,math.atan(.45))
for i in range(60):
    obj((0,.4*i+.2,(i+1)*.09),(8,.4,(i+1)*.18),snow)
def hall(x,y,z,w,d,h,count,gate=False):
    for i in range(count):
        zz=z+i*h
        if gate and i==0:
            for s in [-1,1]:obj((x+s*(w/4+1.65),y,zz+h*.5),(w*.5-3.3,d,h),red)
        else: obj((x,y,zz+h*.5),(w-2*i,d-i,h),red)
        for s in [-1,1]:
            for u in range(-3,4):
                if gate and i==0 and u==0:continue
                obj((x+(w-2*i)/6*u,y+s*(d-i)*.56,zz+h*.5),(.46,.46,h),red)
            obj((x,y+s*(d+3-i)/4,zz+h+1),(w+4-2*i,(d+3-i)*.56,.6),roof,False,-s*.31)
hall(0,32,10.8,21,8,5.8,2,True)
for s in [-1,1]:
    hall(s*17,13,5,13,7,4.2,3 if s<0 else 2)
    hall(s*18,62,11,13,8,4,3)
    hall(s*15,82,15,9,6,4.2,4)
obj((0,81,14.4),(25,22,7.2),rock)
# Ascent is continuous between gate and votive terrace.
hall(0,32,23.3,17,7.5,4.9,3)
for s in (-1,1):
    for i in range(5):
        x=s*(14+i*3);y=26+i*3
        obj((x,y,6.8+i*4),(11,10,13.6+i*8),rock)
        hall(x,y,13.6+i*8,11.5,8,4.35,2)
    for j in range(2):
        x=s*(24+18*j)
        hall(x,178+14*j,24+18*j,13,11,5.6,4)
    for x,y,h,l in [(65,211,77,10),(85,243,93,12)]:
        hall(s*x,y,18,19,17,6.4,l)
    for i in range(7):obj((s*4.65,97+6*i,19.45),(.61,.61,3.05),gold)
    for i in range(4):obj((s*11.7,99+9*i,20.3),(1.,1.,4.72),gold)
    obj((s*(46 if s<0 else 72),134,55),(6,67,116),rock)
obj((0,124,9),(85,67,18),rock)
obj((0,170,9),(23,38,18),rock)
obj((0,239,9),(159,116,18),rock)
for i in range(6):
    hall(0,231+i*2,18+i*8.4,126-12*i,91-9*i,7.15,1)
obj((0,243,81),(103,96,26),gold,True);obj((0,243,124),(82,61,78),gold,True);obj((0,243,163),(37,42,40),gold,True)
for i in range(68):
    a=2*math.pi*i/68
    obj((58*math.cos(a),276,162+58*math.sin(a)),(1.2,.7,1.2),gold,True)
obj((-1.44,-6.85,.84),(1.65,.5,1.66),(.95,.78,.54),True)
obj((1.9,35.1,11.24),(2.3,.85,.88))
obj((1.61,35.05,11.87),(.53,.53,.39),gold,True)
for x in [1.17,2.14]:obj((x,35.1,11.99),(.13,.13,.62),red)
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO';sc.display.shading.color_type='OBJECT';sc.display.shading.show_cavity=True;sc.display.shading.show_shadows=True
sc.display.render_aa='FXAA';sc.render.resolution_percentage=25
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92;sc.frame_step=6
bpy.context.preferences.filepaths.save_version=0
sc.render.filepath=os.path.abspath('preview/p_')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('preview/Layout.blend'))
bpy.ops.render.render(animation=True)
