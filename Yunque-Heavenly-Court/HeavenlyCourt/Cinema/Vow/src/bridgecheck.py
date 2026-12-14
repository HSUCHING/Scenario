"""Ray-test both climbing actors on the exposed timber flights at actual scale."""
import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
base=Path(__file__).resolve().parents[1];r=int(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=str(base/f'云阙_渡愿_R{r}.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
stairs=next(o for o in sc.objects if o.name.startswith('外栈'))
g=stairs.data
faces=[list(f.vertices) for f in g.polygons if g.materials[f.material_index].name=='青石' and abs(f.normal.z)>.95]
tree=BVHTree.FromPolygons([v.co for v in g.vertices],faces)
walkers=[o for o in sc.objects if o.name.startswith('栈客 •')]
assert len(walkers)==2
report={}
def scene_z(x,y,z):
    p=tree.ray_cast((x,y,z+.8),(0,0,-1),2)[0]
    assert p,(x,y,z)
    return p.z
for o in walkers:
    gaps=[];flights=[];world=[];samples=[]
    delay=o['延迟帧'];period=round(o['步长秒']*24)
    for f in range(121,265):
        sc.frame_set(f)
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        M=np.array(e.matrix_world)
        q=np.empty((len(e.data.vertices),3),'f')
        e.data.vertices.foreach_get('co',q.ravel())
        q=q@M[:3,:3].T+M[:3,3]
        n=(f+delay)//period
        for j in (0,1):
            b=q[j*436:j*436+80]
            gap=min(z-scene_z(x,y,z) for x,y,z in b)
            if n%2==j:
                world.append([n,*b.mean(0)]);gaps.append(gap)
            else:flights.append(gap)
        if f in (151,192,236):
            p=world_to_camera_view(sc,sc.camera,Vector(q.mean(0)))
            samples.append([f,round(1280*p.x,2),round(720*(1-p.y),2)])
    drift=max(np.linalg.norm(np.array(a[1:])-b[1:]) for a,b in zip(world,world[1:]) if a[0]==b[0])
    row=dict(frames=len(gaps),stance_mm=[round(1000*g,3)for g in (min(gaps),max(gaps))],
      swing_min_mm=round(1000*min(flights),3),drift_per_frame_mm=round(1000*drift,4),projected_center_px=samples)
    report[o.name]=row
    print(o.name,row,flush=True)
    assert min(gaps)>-.001 and max(gaps)<.02 and min(flights)>-.001 and drift<.001
(base/'log'/f'stair-R{r}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=float)+'\n')
