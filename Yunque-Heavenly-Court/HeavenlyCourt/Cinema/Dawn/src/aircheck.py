"""Measure the actual animated mesh positions at fixed pins, ribbons and candle wicks."""
from pathlib import Path
import bpy,sys,json,numpy as np
base=Path(__file__).resolve().parents[1]
r=int(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=str(base/f'云阙_晓霁_R{r}.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
report={}
def sample(o):
    q=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',q.ravel())
    return q
for name,a,b in [('祈带 •',121,265),('烛焰 •',265,361)]:
    group=[o for o in s.objects if o.name.startswith(name)]
    assert len(group)==(6 if a==121 else 1)
    datum={}
    for frame in range(a,b):
        s.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get()
        for o in group:
            q=sample(o.evaluated_get(dg))
            if a==121:
                pts=q[[1,76]];tips=q[[73,148]]
            else:
                v=q.reshape(12,504,3)
                pts=np.stack([w[w[:,2].argmin()]for w in v])
                tips=np.stack([w[w[:,2].argmax()]for w in v])
            origin,high=datum.setdefault(o.name,(pts.copy(),tips.copy()))
            row=report.setdefault(o.name,dict(samples=b-a,pin_mm=0,tip_mm=np.zeros(len(tips))))
            row['pin_mm']=max(row['pin_mm'],float(np.linalg.norm(pts-origin,axis=1).max()*1000))
            row['tip_mm']=np.maximum(row['tip_mm'],np.linalg.norm(tips-high,axis=1)*1000)
for k,v in report.items():
    assert v['pin_mm']<.16 and v['tip_mm'].min()>1.0,(k,v)
    v['tip_mm']=v['tip_mm'].round(3).tolist()
(base/'log'/f'air-R{r}.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print('Checked',len(report),'wind-driven meshes')
