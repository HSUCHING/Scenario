"""Read-only action test. Appending only the actors allows a full timeline check without loading the set."""
from pathlib import Path
import bpy,sys,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
r=int(sys.argv[1])
assert r>=17
sc=bpy.context.scene
with bpy.data.libraries.load(str(base/f'云阙_渡愿_R{r}.blend')) as (src,dest):
    dest.objects=[n for n in src.objects if n.startswith(('岑 · ','衡 · ','听钟 • ','压陷的足迹','融冰镜地','香案 • 错置','供物 • 果筐','错落的灯阵'))]
for ob in dest.objects:
    sc.collection.objects.link(ob)
    for m in ob.modifiers:
        if m.type in ('SUBSURF','SOLIDIFY','BEVEL'):m.show_viewport=False
bpy.context.view_layer.update()
def obj(n):return next(o for o in dest.objects if o.name.startswith(n))
def points(o):
    q=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',q.ravel())
    return q
dg=bpy.context.evaluated_depsgraph_get()
def tree(n):
    o=obj(n);return BVHTree.FromObject(o,dg),o.matrix_world.copy()
snow=tree('压陷的足迹');stone=tree('融冰镜地')
def height(t,loc):
    b,m=t
    a=b.ray_cast(m.inverted()@(loc+V((0,0,.45))),(0,0,-1),.87)[0]
    return round(1000*(loc.z-(m@a).z),3)if a is not None else None
report={}
for label in ['岑','衡']:
    rig=obj(label+' · 骨架')
    poses=rig.pose.bones;keys=obj(label+' · 形体').data.shape_keys.key_blocks
    a=obj(label+' · 垂发');b=obj(label+' · 鹤氅')
    tracks={};measures=[]
    feet={}
    for f in range(1,721):
        sc.frame_set(f)
        if f in (1,121,265,361,529):tracks[f]=[]
        loc=rig.matrix_world.translation
        faces=(poses['head'].matrix@poses['head'].bone.matrix_local.inverted()).to_3x3()@V((0,-1,0))
        tracks[max(tracks)].append(list(loc)+list(faces)+[keys['眨眼'].value])
        if f in (1,361,529):
            x=obj(label+' · 交领');q=points(x.evaluated_get(dg))
            soles=[q[(q[:,2]<.021)&(q[:,0]*side>0)] for side in (-1,1)]
            feet[f]=[height(snow if f==1 else stone,x.matrix_world@V(k[k[:,2].argmin()])) for k in soles]
        if f%12==1:
            sample=[]
            for actor in (a,b):
                v=points(actor.evaluated_get(dg))
                sample.append(v[np.argmin(points(actor)[:,2])])
            measures.append(sample)
    summary={}
    for f,data in tracks.items():
        t=np.asarray(data)
        assert np.ptp(t[:,:3],axis=0).max()<.001
        summary[f]=dict(held_root=t[0,:3].round(4).tolist(),yaw_range_degrees=np.rad2deg(np.ptp(np.unwrap(np.arctan2(t[:,3],-t[:,4])))).round(2).item(),
            pitch_range_degrees=np.rad2deg(np.ptp(np.arcsin(np.clip(t[:,5],-1,1)))).round(2).item(),blink_max=round(t[:,6].max(),3))
    travel=np.ptp(np.asarray(measures),axis=0)
    report[label]=dict(shots=summary,boot_to_surface_mm=feet,tip_motion_range_local_mm=(travel*1000).round(2).tolist())
    print(label,feet,travel.round(3),flush=True)
props=[tree(n) for n in ('香案 • 错置','供物 • 果筐','错落的灯阵')]
people={}
for actor in dest.objects:
    if not actor.name.startswith('听钟 •'):continue
    pos=actor.matrix_world@V(points(actor).mean(0))
    people[actor.name]={'center_xy':[round(x,3)for x in pos[:2]],'prop_clearance_m':round(min(b.find_nearest(m.inverted()@pos)[3]for b,m in props),3)}
report['congregation']=people
print(people)
(base/'log'/f'perform-R{r}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
