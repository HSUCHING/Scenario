"""Read the R3 project with Blender 5.3.1. Export world space triangles and timed cues."""
from pathlib import Path
import sys, bpy, numpy as np

base = Path(__file__).resolve().parents[1]
out = Path(sys.argv[-1]).resolve()
out.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.open_mainfile(filepath=str(base/'云阙_霁光_R3.blend'), load_ui=False, use_scripts=False)
s = bpy.context.scene
for ob in s.objects:
    for mod in ob.modifiers:
        if mod.type=='SUBSURF':
            mod.levels=1
            mod.quality=1
            mod.use_limit_surface=False
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
names=[m.name for m in bpy.data.materials]
with (out/'surface').open('w') as fp:
    for m in bpy.data.materials:
        k=next((k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED'),None) if m.node_tree else None
        print(m.name.replace(' ','_'), *([k.inputs[i].default_value for i in ('Roughness','Metallic','Emission Strength')] if k else [.65,0,0]),file=fp)
def values(arr,attr,dim=3,dtype=np.float32):
    data=np.empty((len(arr),dim),dtype)
    arr.foreach_get(attr,data.ravel())
    return data
snow=[]
lamps=[]
clouds=[]
static, moving = (out/'fixed').open('wb'), (out/'candles').open('wb')
count=0
for ob in s.objects:
    if ob.hide_render: continue
    if ob.type=='LIGHT' and ob.data.type=='POINT':
        lamps.append(ob)
    if ob.type not in ('MESH','FONT','CURVE'): continue
    if ob.name.startswith(('香篆','山岚')):continue
    e=ob.evaluated_get(dg)
    me=e.to_mesh()
    slots=[m.name for m in me.materials if m]
    if not slots or not len(me.vertices):
        print('Skipped',ob.name)
        e.to_mesh_clear()
        continue
    if slots[0] in ('雪寺谷雾','楼间流云','高空卷云'):
        clouds.append([*e.matrix_world.translation,*(e.dimensions*.5)])
        e.to_mesh_clear()
        continue
    v=values(me.vertices,'co')
    if slots[0]=='雪片':
        snow.append(ob)
        assert len(v)%6==0
        np.c_[v.reshape(-1,6,3).mean(1),(v[::6,0]-v[1::6,0])*.5].astype('f').tofile(out/f'snow{len(snow)-1}')
        e.to_mesh_clear()
        continue
    xform=np.array(e.matrix_world,dtype='f')
    v=v@xform[:3,:3].T+xform[:3,3]
    vn=values(me.vertices,'normal')@np.linalg.inv(xform[:3,:3])
    vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1.e-10)
    me.calc_loop_triangles()
    tri=values(me.loop_triangles,'vertices',3,'i')
    mi=values(me.loop_triangles,'material_index',1,'i').ravel()
    smooth=values(me.loop_triangles,'use_smooth',1,'?').ravel()
    materials=np.array([names.index(n) for n in slots],dtype='i')[mi]
    group=int(ob.users_collection[0].name[:2])
    dynamic=np.zeros(len(tri),bool)
    if ob.name.startswith('蜡油'):
        dynamic=np.isin(materials,[names.index(n) for n in ['焰根','火苗','火芯','焰尖']])
    if ob.name.startswith('鎏边铜炉'):
        ember=v[np.unique(tri[materials==names.index('火苗')])]
        tips=[p.mean(0) for p in np.array_split(ember[ember[:,0].argsort()],3)]
        np.array(tips,'f').tofile(out/'incense')
        print('Incense',tips)
    for which,mask in ((static,~dynamic),(moving,dynamic)):
        if not mask.any(): continue
        idx=tri[mask]
        if dynamic.any():
            sel,inverse=np.unique(idx,return_inverse=True)
            idx=inverse.reshape(-1,3).astype('i')
        else: sel=slice(None)
        count+=len(idx)
        np.array([len(v[sel]),len(idx),group],dtype='i').tofile(which)
        v[sel].tofile(which)
        vn[sel].tofile(which)
        idx.tofile(which)
        (materials[mask]+smooth[mask]*65536).astype('i').tofile(which)
    e.to_mesh_clear()
static.close()
moving.close()
np.array(clouds,'f').tofile(out/'clouds')
print(count,'triangles',len(lamps),'lamps',len(clouds),'clouds',len(snow),'snow meshes',flush=True)
def save(f,*row):np.asarray(row,dtype='f').tofile(f)
with (out/'cameras').open('wb') as cam,(out/'drift').open('wb') as drift,(out/'lamps').open('wb') as pts:
    for frame in range(1,721):
        s.frame_set(frame)
        c=s.camera
        mw=c.matrix_world
        save(cam,*mw.translation,*mw.col[0].xyz,*mw.col[1].xyz,*(-mw.col[2].xyz),
             c.data.lens/c.data.sensor_width,c.data.shift_y,c.data.dof.focus_distance,c.data.dof.aperture_fstop)
        for ob in snow:save(drift,*ob.matrix_world.translation)
        for ob in lamps:save(pts,*ob.matrix_world.translation,ob.data.energy)
print('Camera, wind and flame curves exported')
