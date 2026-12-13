"""Rebuild one saved revision on the verified, packed 5.3.0 archive."""
import sys, os, math, time, random, hashlib
from pathlib import Path
from math import pi,tau,cos,sin,sqrt,exp,atan2
import bpy
import numpy as np
from mathutils import Vector as V, Matrix, noise as N

scripts = Path(__file__).resolve().parent
base = scripts.parent
lib = base.parent/'production'/'second'
rev = int(sys.argv[1])
assert rev in (1,2,3)
source = base.parent/'云阙_天宫精修.blend'
target = base/f'云阙_霁光_R{rev}.blend'
assert not target.exists(), target
assert hashlib.file_digest(source.open('rb'),'sha256').hexdigest() == 'ea0a57548c29a8a731faba22d59fdb2db56503e0494758799a30e6d34fb45f42'
bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
sc = bpy.context.scene
materials={m.name:m for m in bpy.data.materials}
bpy.context.preferences.filepaths.save_version=0
def include(p):
    print('BUILD',p.name,flush=True)
    exec(compile(p.read_text(),str(p),'exec'),globals())

include(lib/'meshlib.py')
include(lib/'halls.py')
R=random.Random(14703)
u=R.uniform
pick=R.choice
def group(num):
    return next(c for c in sc.collection.children if c.name.startswith(str(num)+' '))
def drop(o):
    bpy.data.objects.remove(o,do_unlink=True)
def principled(m):
    return next(n for n in materials[m].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def age(name,bronze,oxide,rough=.45,metal=.72,scale=2.8,depth=.012):
    """World metric stain, rain streak, pitting and a correlated specular break-up."""
    mat(name,bronze,rough,metal,scale=scale,bump=depth,coord=(1.24,1.12,.58),weather=.74)
    tree=materials[name].node_tree
    node,wire=shader(tree)
    bs=principled(name)
    bs.location=(1000,300)
    next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL').location=(1300,250)
    pos=next(n for n in tree.nodes if n.type=='NEW_GEOMETRY').outputs['Position']
    large=next(n for n in tree.nodes if n.type=='TEX_NOISE')
    old=bs.inputs['Base Color'].links[0].from_socket
    fac=node('ShaderNodeMapRange',30,910)
    wire(large.outputs[0],fac);wire(.50,fac,1);wire(.69,fac,2)
    mix=node('ShaderNodeMixRGB',380,810)
    wire(fac.outputs[0],mix);wire(old,mix,1);wire((*oxide,1),mix,2);wire(mix.outputs[0],bs,'Base Color')
    micro=node('ShaderNodeTexNoise',-305,-480)
    wire(pos,micro);wire(9.2,micro,'Scale');wire(3.,micro,'Detail')
    roughness=node('ShaderNodeMapRange',441,-510)
    wire(large.outputs[0],roughness);wire(.29,roughness,1);wire(.72,roughness,2)
    wire(rough-.13,roughness,3);wire(rough+.18,roughness,4);wire(roughness.outputs[0],bs,'Roughness')
    bump=node('ShaderNodeBump',705,-275)
    wire(.38,bump,'Strength');wire(.004,bump,'Distance');wire(micro.outputs[0],bump,'Height')
    wire(bs.inputs['Normal'].links[0].from_socket,bump,'Normal');wire(bump.outputs[0],bs,'Normal')
age('舊銅 • 翠銹',(.091,.07,.043),(.045,.179,.15))
age('孔雀石 • 銅胎',(.02,.066,.055),(.135,.236,.177),.48,.5)
age('嵌金 • 剝蝕',(.56,.27,.056),(.093,.054,.026),.395,.8,3.4)
age('黑漆 • 水蝕',(.028,.014,.011),(.061,.035,.024),.51,.23)
age('舊金 • 沉香',(.38,.162,.041),(.18,.091,.044),.39,.85,7.3)
jade='孔雀石 • 銅胎'
bronze='舊銅 • 翠銹'
gold='嵌金 • 剝蝕'
dark='黑漆 • 水蝕'
lotus='舊金 • 沉香'
include(scripts/'beast.py')
include(scripts/'shrine.py')
include(scripts/'air.py')
for r in range(2,rev+1):
    include(scripts/f'pass{r}.py')
assert not vs
sc.frame_set(621)
sc.render.filepath=f'//frames/R{rev}_'
sc.cycles.device='CPU'
sc.cycles.samples=64
sc.cycles.adaptive_threshold=.035
sc.cycles.use_denoising=True
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc['版本']=f'霁光 R{rev} | 5.3.1 | Cycles + AgX'
sc['归档来源']='17fece0 · 云阙_天宫精修.blend'
bpy.context.view_layer.update()
print(sc.statistics(bpy.context.view_layer))
assert sum(bool(im.packed_file) for im in bpy.data.images)==31
assert len(sc.timeline_markers)==5
assert bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True)=={'FINISHED'}
