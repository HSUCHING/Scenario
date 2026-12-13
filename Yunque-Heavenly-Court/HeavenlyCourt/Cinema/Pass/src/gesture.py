"""Compare the motion of the feet, cushion, and crown of the head as each figure bows."""
from pathlib import Path
import sys,bpy,numpy as np,json
base=Path(__file__).resolve().parents[1]
r=int(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=str(base/f'云阙_照雪_R{r}.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
def points(o):
    p=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',p.ravel())
    return p
group=[o for o in s.objects if o.name.startswith('禮佛 •')]
assert len(group)==3
report={}
tracks={}
for o in group:
    assert o.data.shape_keys
    v=points(o);sole=v[:,2]<18.049
    assert sole.any()
    tracks[o.name]=(v,sole,v[:,2].argmax())
    report[o.name]=dict(base_vertices=int(sole.sum()),steps=0,max_head_m=0,base_drift_mm=0,low_frame=0)
for f in range(361,721):
    s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    for ob in group:
        v,sole,idx=tracks[ob.name]
        p=points(ob.evaluated_get(dg))
        d=np.linalg.norm(v-p,axis=1)
        row=report[ob.name]
        row['steps']+=1
        if d[idx]>row['max_head_m']:
            row['max_head_m']=float(d[idx])
            row['low_frame']=f
        row['base_drift_mm']=max(row['base_drift_mm'],float(1000*d[sole].max()))
print(report,flush=True)
assert all(m['max_head_m']>.18 and m['base_drift_mm']<.1 for m in report.values())
(base/'log'/f'gesture-R{r}.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
