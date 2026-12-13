"""Measure stance correction vs. the actual cut stone and scan the lower half of both soles."""
import bpy,numpy as np,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
base=Path(__file__).resolve().parents[1]
r=int(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=str(base/f'云阙_朝山_R{r}.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
stairs=next(o for o in sc.objects if o.name.startswith('六十级'))
tree=BVHTree.FromObject(stairs,bpy.context.evaluated_depsgraph_get())
def stone(x,y):
    q=tree.ray_cast(Vector((x,y,15)),Vector((0,0,-1)),17)
    return q[0].z
res={}
for o in [o for o in sc.objects if o.name.startswith('拾级')]:
    period=round(o['步长秒']*24);delay=o['延迟帧'];start=o['起阶']
    clear=[];swing=[];xy=[]
    for f in range(1,265):
        sc.frame_set(f)
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        points=np.empty((len(e.data.vertices),3),'f')
        e.data.vertices.foreach_get('co',points.ravel())
        n=(f+delay)//period
        for j in [0,1]:
            foot=points[j*436:j*436+80]+np.array(e.location)
            delta=min(float(z)-stone(x,y)for x,y,z in foot)
            if j==n%2:
                clear.append(delta)
                xy.append([n,float(foot[:,0].mean()),float(foot[:,1].mean())])
            else:swing.append(delta)
    drift=max(np.linalg.norm(np.array(b[1:])-a[1:])for a,b in zip(xy,xy[1:])if a[0]==b[0])
    mm=lambda x:round(float(x)*1000,4)
    row=dict(stance_range_mm=[mm(min(clear)),mm(max(clear))],stance_drift_per_frame_mm=mm(drift),
             swing_min_mm=mm(min(swing)),swing_stone_penetrations=sum(x<-.001 for x in swing),
             swing_worst_frame=1+swing.index(min(swing)))
    res[o.name]=row
    print(o.name,row,flush=True)
(base/'log'/f'steps-R{r}.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
