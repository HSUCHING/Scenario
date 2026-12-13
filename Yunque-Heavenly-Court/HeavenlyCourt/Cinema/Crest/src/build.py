"""Add a new pass to the verified R3 world. No saves over any source."""
import bpy, bmesh, sys, hashlib, random, math
from math import sin,cos,sqrt,pi,tau,exp,atan2
from mathutils import Vector as V, Matrix, noise as N
from pathlib import Path
import numpy as np
src=Path(__file__).resolve().parent
base=src.parent
cin=base.parent
lib=cin.parent/'production'/'second'
rev=int(sys.argv[1])
assert rev in (4,5,6)
file=lambda r:base/f'云阙_钟山_R{r}.blend'
out=file(rev)
if out.exists():raise FileExistsError(out)
source=cin/'云阙_霁光_R3.blend'
if hashlib.file_digest(source.open('rb'),'sha256').hexdigest()!='8052a6aa98f8b02de19946ad77ff19411139a115ad97738ac5490aebd4adddbb':raise ValueError(source)
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
materials={m.name:m for m in bpy.data.materials}
def include(p):
    print('BUILD',p.name,flush=True)
    exec(compile(p.read_text(),str(p),'exec'),globals())
include(lib/'meshlib.py')
include(lib/'halls.py')
def group(i):
    return next(c for c in sc.collection.children if c.name.startswith(f'{i:02} '))
def drop(o):bpy.data.objects.remove(o,do_unlink=True)
def principled(m):return next(n for n in materials[m].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def obj(name):return next(o for o in sc.objects if o.name.startswith(name))
def assign(o,a,b):
    for slot in o.material_slots:
        if slot.name==a:slot.material=materials[b]
def setrough(m,lo,hi):
    x=principled(m).inputs['Roughness']
    if x.is_linked and x.links[0].from_node.type=='MAP_RANGE':
        n=x.links[0].from_node;n.inputs[3].default_value=lo;n.inputs[4].default_value=hi
    elif not x.is_linked:x.default_value=(lo+hi)*.5
def xyz(o):
    q=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',q.ravel())
    return q
def update(o,q):
    o.data.vertices.foreach_set('co',np.asarray(q,'f').ravel())
    o.data.update()
def fieldfinish(name,color,rough,metal,scaling,dist,oxidized,limits):
    mat(name,color,rough,metal,scale=scaling,bump=dist,weather=.93,coord=(1.02,1.06,.57))
    tree=materials[name].node_tree
    n,w=shader(tree);p=principled(name)
    no=next(k for k in tree.nodes if k.type=='TEX_NOISE')
    var=n('ShaderNodeMapRange',40,889)
    for i,v in enumerate((no.outputs[0],*limits)):w(v,var,i)
    mask=n('ShaderNodeMixRGB',250,860)
    w(var.outputs[0],mask);w(p.inputs['Base Color'].links[0].from_socket,mask,1)
    w((*oxidized,1),mask,2);w(mask.outputs[0],p,'Base Color')
    roughness=n('ShaderNodeMapRange',230,-430)
    for i,v in enumerate((no.outputs[0],.34,.65,rough-.13,min(.97,rough+.22))):w(v,roughness,i)
    w(roughness.outputs[0],p,'Roughness')
    wear=n('ShaderNodeMapRange',250,-650)
    for i,v in enumerate((var.outputs[0],0,1,metal,.07)):w(v,wear,i)
    w(wear.outputs[0],p,'Metallic')
R=random.Random(31041)
u=R.uniform;pick=R.choice
stone='雲母石';red='千年朱';jade='螭紋青銅';gold='嵌金 • 剝蝕';dark='黑漆 • 水蝕';bronze='青銅 • 香積';old='舊金 • 沉香'
sun=obj('日光 ·')
fog=next(k for k in materials['寒岚'].node_tree.nodes if k.type=='VOLUME_SCATTER')
bg=next(k for k in sc.world.node_tree.nodes if k.type=='BACKGROUND')
# Reuse the authored, deterministic flight rig without the proxy's library link.
from mathutils import Euler, Vector
flightfile=cin/'motion'/'flight.py'
code=flightfile.read_text()
env=dict(globals(),s=sc,hypot=math.hypot)
exec(compile(code[code.index('flock=bpy.'):code.index('s.frame_set(419)')],str(flightfile),'exec'),env)
assert len(env['flock'].objects)==12
for r in range(4,rev+1):include(src/f'r{r}.py')
assert not vs
sc['版本']=f'钟山 R{rev} · 飞鹤 | Cycles 5.3'
sc['前作']='霁光 R3 + 飞鹤 da77d01'
sc.render.filepath=f'//frames/ZS{rev}_'
sc.frame_set(621)
bpy.context.view_layer.update()
print(sc.statistics(bpy.context.view_layer))
assert not bpy.data.libraries[:] and sum(bool(i.packed_file) for i in bpy.data.images)==31
assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)=={'FINISHED'}
