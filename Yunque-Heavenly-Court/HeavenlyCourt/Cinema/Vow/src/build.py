"""Build each requested revision from the immutable independent R15 binary."""
import bpy,bmesh,sys,math,hashlib,random,numpy as np
from pathlib import Path
from mathutils import Vector as V, Matrix, noise as N
from math import sin,cos,pi,tau,sqrt,atan2,exp
src=Path(__file__).resolve().parent
base=src.parent
cin=base.parent
lib=cin.parent/'production'/'second'
rev=int(sys.argv[1])
assert rev in (16,17,18)
out=base/f'云阙_渡愿_R{rev}.blend'
if out.exists():raise FileExistsError(out)
p=cin/'Dawn/云阙_晓霁_R15.blend'
assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()=='ab38deb5900a84e5b9a42568cedfda9d31bd5c38edbc7010c18b42ab50c48d72'
bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
code=(cin/'Crest/src/build.py').read_text()
exec(code[code.index('materials='):code.index('# Reuse the authored')],globals())
fix=(cin/'scripts/pass2.py').read_text()
exec(fix[fix.index('def cord('):fix.index('# Patina follows')],globals())
verd='钟铜 • 雨痕';slate='积水 • 青灰岩';lapis='碧釉 • 深绿';burnt='乌铜 • 残漆'
def curve(ob,path,idx):
    action=ob.animation_data.action
    return next(fc for ly in action.layers for st in ly.strips for bag in st.channelbags for fc in bag.fcurves
                if fc.data_path==path and fc.array_index==idx)
def setcam(prefix,start,n,a,b,d,e):
    c=obj(prefix)
    for f in range(-1,n+2):
        t=f/n
        t=t-.54*sin(t*tau)/tau
        c.location=V(a).lerp(V(b),t)
        c.rotation_euler=(V(d).lerp(V(e),t)-c.location).to_track_quat('-Z','Y').to_euler()
        for key in ('location','rotation_euler'):c.keyframe_insert(key,frame=start+f)
def keypose(o,t,loc,rot=None):
    o.location=loc;o.keyframe_insert('location',frame=t)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=t)
def duplicate(m,n):
    materials[n]=materials[m].copy();materials[n].name=n
    return n
def onlysurface(m,attenuation):
    bs=principled(m);slot=bs.inputs['Emission Strength']
    if slot.is_linked:
        n,w=shader(materials[m].node_tree);f=n('ShaderNodeMath',486,-1390,operation='MULTIPLY')
        w(slot.links[0].from_socket,f);w(attenuation,f,1);w(f.outputs[0],bs,'Emission Strength')
    else:slot.default_value*=attenuation
for r in range(16,rev+1):include(src/f'r{r}.py')
assert not vs
sc['版本']=f'渡愿 R{rev} · 云阙 | Cycles 5.3'
sc['前作']='晓霁 R15 8993e4f'
sc.render.filepath=f'//frames/DY{rev}_'
sc.frame_set(192)
bpy.context.view_layer.update()
print(sc.statistics(bpy.context.view_layer))
assert not bpy.data.libraries[:] and sum(bool(i.packed_file) for i in bpy.data.images)==34
assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)=={'FINISHED'}
