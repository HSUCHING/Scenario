"""Check the centerline of each new snow clump against the physical surfaces below it."""
from pathlib import Path
import bpy, json, numpy as np, sys
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
r=int(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=str(root/f'云阙_照雪_R{r}.blend'),load_ui=False,use_scripts=False)
def get(k):return next(o for o in bpy.context.scene.objects if o.name.startswith(k))
o=get('前庭 • 檐滴')
g=bpy.context.evaluated_depsgraph_get()
surfaces=[BVHTree.FromObject(get(k),g)for k in ('前庭残雪','山体驳岸与莲台')]
p=np.empty((len(o.data.vertices),3),'f')
o.data.vertices.foreach_get('co',p.ravel())
p=p.reshape(-1,40,3)
gaps=[]
for x,y,z in p[:,0]:
    hits=[s.ray_cast((x,y,11.5),(0,0,-1),2)[0] for s in surfaces]
    hits=[a.z for a in hits if a is not None]
    gaps.append(float(z-max(hits)) if hits else 1.)
record=dict(samples=len(gaps),above_2mm=sum(d>.002 for d in gaps),max_mm=round(1000*max(gaps),2))
print(record)
(root/'log'/f'snow-R{r}.json').write_text(json.dumps(record,indent=2)+'\n')
