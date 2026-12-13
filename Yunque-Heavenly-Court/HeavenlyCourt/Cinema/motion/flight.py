"""Editable red-crowned crane flight study, linked to the original R3 world."""
from pathlib import Path
from math import sin,cos,pi,tau,atan2,hypot
import bpy,sys
import numpy as np
from mathutils import Vector,Euler
root=Path(__file__).resolve().parent
dest=Path(sys.argv[-1]).resolve()
project=dest/'云阙_飞鹤运镜.blend'
if project.exists():raise FileExistsError(project)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='云阙 · 飞鹤运镜'
with bpy.data.libraries.load(str(root.parent/'云阙_霁光_R3.blend'),link=True) as (data,linked):
    linked.scenes=data.scenes[:1]
src=linked.scenes[0]
for c in src.collection.children:s.collection.children.link(c)
s.world=src.world
s.frame_start=1
s.frame_end=720
s.render.fps=24
s.render.engine='CYCLES'
s.render.resolution_x=896
s.render.resolution_y=504
s.render.resolution_percentage=100
s.render.use_motion_blur=True
s.render.motion_blur_shutter=.48
s.view_settings.view_transform=src.view_settings.view_transform
s.view_settings.look=src.view_settings.look
s.view_settings.exposure=src.view_settings.exposure
for mark in sorted(src.timeline_markers,key=lambda v:v.frame):
    m=s.timeline_markers.new(mark.name,frame=mark.frame)
    m.camera=mark.camera
s.camera=next(m.camera for m in s.timeline_markers if m.frame==1)
s.unit_settings.system='METRIC'
flock=bpy.data.collections.new('过云 • 丹顶鹤群 | 运动预演')
s.collection.children.link(flock)
plumes=[]
for name,col in [('霜翎',(.86,.84,.77)),('墨羽',(.014,.012,.018)),('丹顶',(.52,.014,.005))]:
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*col,1)
    m.use_nodes=True
    node=m.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=m.diffuse_color
    node.inputs['Roughness'].default_value=.76
    plumes.append(m)
# Local +X forward. Sections along the axial skeleton, wings built out
# from each shoulder through the elbow, wrist and separated primaries.
v=[];faces=[];tints=[];side=[]
def section(rings,mat,wing=0):
    n=len(rings[0])
    for i,ring in enumerate(rings):
        first=len(v)
        v.extend(ring);side.extend([wing]*n)
        if not i:continue
        for j in range(n):
            a,b=first+j,first+(j+1)%n
            faces.extend([(a-n,b-n,b),(a-n,b,a)])
            tints.extend([mat]*2)
def axial(seq,mat=0,y=0,n=12):
    section([[(x,y+w*cos(k*tau/n),z+h*sin(k*tau/n)) for k in range(n)] for x,z,w,h in seq],mat)
axial([(-.48,.015,.003,.004),(-.318,.01,.073,.057),(-.18,.008,.126,.118),
       (.02,0,.147,.145),(.18,.008,.116,.114),(.242,.02,.071,.064),(.28,.031,.024,.034)])
axial([(.177,.026,.075,.079),(.277,.047,.051,.051),(.405,.067,.036,.038),
       (.565,.104,.031,.033),(.725,.121,.028,.032),(.827,.12,.034,.04)],1)
axial([(.735,.12,.024,.026),(.81,.139,.049,.055),(.861,.144,.05,.045),(.9,.139,.023,.023)],0)
axial([(.774,.168,.006,.005),(.818,.182,.034,.018),(.857,.179,.026,.009),(.877,.167,.004,.003)],2)
axial([(.827,.14,.04,.03),(.9,.132,.024,.022),(1.065,.115,.001,.001)],1)
for a in [-1,1]:
    axial([(-1.07,-.094,.001,.001),(-.946,-.083,.014,.011),(-.82,-.068,.008,.009),
           (-.547,-.061,.014,.014),(-.199,-.05,.025,.025)],1,.034*a,7)
    def strip(seq,color):
        # Elliptical airfoil, reversed section order on the port wing.
        rings=[[(mid+w*cos(k*tau/10),a*y,z+h*sin(k*tau/10)) for k in range(10)] for y,mid,z,w,h in seq]
        section(rings if a<0 else rings[::-1],color,a)
    strip([(.08,0,.035,.16,.061),(.27,-.011,.052,.217,.062),(.51,-.016,.073,.235,.043),
           (.72,.02,.091,.203,.027),(.90,.008,.1,.159,.022),(1.078,-.032,.089,.009,.004)],0)
    for j in range(10):
        r=.16+j*.061
        strip([(r,-.104,.032,.059,.01),(r+.041,-.174,.035,.097,.014),
               (r+.082,-.268,.03,.069,.011),(r+.11,-.335+.076*(j/9)**2,.026,.001,.001)],1)
    for j in range(9):
        q=j/8
        x=.146-.324*q
        y=1.18+.111*sin(pi*q)-.185*q
        strip([(.673,x,.087,.04,.016),(.893,x-.056,.073,.058,.013),
               (y-.05,x-.128-.079*q,.056,.029,.005),(y,x-.144-.099*q,.05,.002,.001)],0)
rest=np.array(v,'f')
hand=np.abs(np.array(side))
def pose(phi):
    x,y,z=rest.T
    r=np.abs(y)
    # Distal feathers lag the shoulder on the downbeat. Fold on recovery.
    alpha=.09+.83*cos(phi)
    beta=-.08+.89*cos(phi-.81)-.31*max(0,sin(phi-1.65))
    inner=np.clip(r-.074,0,.50)
    outer=np.maximum(0,r-.574)
    t=rest.copy()
    t[:,1]=np.sign(y)*(.074+inner*cos(alpha)+outer*cos(beta))
    t[:,2]=z+inner*sin(alpha)+outer*sin(beta)+np.minimum(0,x)*.41*sin(phi-.48)
    t[:,0]-=outer*(.12+.29*max(0,-sin(phi)))
    t[hand==0]=rest[hand==0]
    return t
def path(time,j,shot):
    speed,offset,h,phase=formation[shot][j]
    if shot==0:
        a=.365*(time-3.6-speed)
        radius=37+offset
        return (-6+radius*sin(a),86+radius*cos(a),26.9+1.68*time+h+.54*sin(time*.9+phase))
    a=(time-4.7-speed)*.238
    radius=49+offset
    return (2-radius*sin(a),85+radius*cos(a),30+3.08*time+h+1.27*sin(.71*time+phase))
formation=[
    [(0,0,0,.2),(.38,3.6,1.8,2.4),(.61,-3.9,.28,4.8),(1.02,5.7,-.73,1.5),(1.31,-1.3,2.57,3.4)],
    [(0,0,0,0),(.28,4,1.91,.86),(.5,-4.2,-1.8,4.2),(.74,9.5,2.73,1.97),
     (1.24,-7,-3.3,2.63),(1.45,13.5,1.16,5.06),(1.87,16,3.18,3.05)]
]
keys=16
for shot,group in enumerate(formation):
    begin,end=[(361,528),(529,720)][shot]
    for j,(_,off,h,phase) in enumerate(group):
        me=bpy.data.meshes.new('丹顶鹤')
        me.from_pydata(v,[],faces)
        for m in plumes:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.array(tints,'i'))
        me.polygons.foreach_set('use_smooth',np.ones(len(faces),'?'))
        ob=bpy.data.objects.new(('掠壁' if not shot else '归云')+f' · {j+1}',me)
        flock.objects.link(ob)
        ob.shape_key_add(name='收翅基形',from_mix=False)
        blocks=[]
        for k in range(keys):
            key=ob.shape_key_add(name=f'翼相 {k:02}',from_mix=False)
            key.data.foreach_set('co',pose(k*tau/keys).ravel())
            blocks.append(key)
        scale=.97+.092*cos(phase)
        ob.scale=(scale,)*3
        for f,hidden in [(1,True),(begin,False),(end,False),(end+1,True)]:
            ob.hide_render=hidden
            ob.hide_viewport=hidden
            for prop in ('hide_render','hide_viewport'):ob.keyframe_insert(prop,frame=f)
        for f in range(begin,end+1):
            t=(f-begin)/24
            pos=Vector(path(t,j,shot))
            vel=Vector(path(t+.01,j,shot))-pos
            glide=max(0,min(1,(t-2.15-.24*j)*2,(4.1+.24*j-t)*2))
            phi=phase+tau*(1.55+.055*sin(phase))*t
            angle=phi%(tau)
            # Cross-fade shapes, avoiding a phase wrap when entering the glide.
            glide_key=1.21*keys/tau
            vkey=angle*keys/tau
            for k,key in enumerate(blocks):
                fly=max(0,1-abs((vkey-k+keys/2)%keys-keys/2))
                key.value=(1-glide)*fly+glide*max(0,1-abs(glide_key-k))
                key.keyframe_insert('value',frame=f)
            pos.z-=.067*((1-glide)*cos(angle-.65)+glide*cos(1.21-.65))
            ob.location=pos
            ob.rotation_euler=Euler(((-.29 if not shot else .22)+.12*sin(t*1.48+phase),
                                     -atan2(vel.z,hypot(vel.x,vel.y))+.035*((1-glide)*sin(angle)+glide*sin(1.21)),
                                     atan2(vel.y,vel.x)),'XYZ')
            ob.keyframe_insert('location',frame=f)
            ob.keyframe_insert('rotation_euler',frame=f)
s.frame_set(419)
assert len(s.timeline_markers)==5
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(project),relative_remap=True,compress=True)
print('Saved linked animation',project,len(v),'points',len(faces),'triangles per crane',flush=True)
