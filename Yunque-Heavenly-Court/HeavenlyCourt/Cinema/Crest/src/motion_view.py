"""Pack keyed Blender meshes for real-time inspection. No renders, no external assets."""
from pathlib import Path
import bpy,sys,json,base64,numpy as np
base=Path(__file__).resolve().parents[1]
target=Path(sys.argv[1]).resolve()
if target.exists():raise FileExistsError(target)
bpy.ops.wm.open_mainfile(filepath=str(base/'云阙_钟山_R6.blend'),use_scripts=False,load_ui=False)
sc=bpy.context.scene
flock=next(c for c in sc.collection.children if c.name.startswith('过云'))
birds=list(flock.objects)
fabric=[o for o in sc.objects if o.name.startswith('风幡')]
pins=[o for o in sc.objects if o.name.startswith('悬幡')]
assert (len(birds),len(fabric),len(pins))==(12,6,6)
assert all(len(o.data.vertices)==len(birds[0].data.vertices) for o in birds)
actors=birds+fabric+pins
def pack(arr,t):return base64.b64encode(np.asarray(arr,dtype=t).tobytes()).decode()
def mesh(o):
    g=o.data
    g.calc_loop_triangles()
    inds=np.empty((len(g.loop_triangles),3),'i')
    g.loop_triangles.foreach_get('vertices',inds.ravel())
    m=np.empty(len(inds),'i')
    g.loop_triangles.foreach_get('material_index',m)
    order=np.argsort(m)
    ids,count=np.unique(m,return_counts=True)
    rgb=[[round(float(x),4)for x in g.materials[i].diffuse_color[:3]] for i in ids]
    blocks=g.shape_keys.key_blocks if g.shape_keys else []
    data=[]
    for pts in [v.data for v in blocks] or [g.vertices]:
        v=np.empty((len(pts),3),'f')
        pts.foreach_get('co',v.ravel())
        data.append(v)
    assert inds.max()<65536
    return dict(i=pack(inds[order],'<u2'),n=(3*count).tolist(),c=rgb,v=pack(data,'<f4'),l=len(g.vertices)*3)
meshes=[mesh(o) for o in [birds[0]]+fabric+pins]
rows=[dict(name=o.name,mesh=max(0,i-11),frames=[])for i,o in enumerate(actors)]
testframes={361,377,418,432,469,528,529,537,576,621,675,720}
# Re-evaluate the exported basis and check against Blender. Fabric is exported as a single
# surface, before Solidify, so compare it against Blender after disabling thickness in RAM.
for o in fabric:
    for mod in o.modifiers:mod.show_viewport=False
decoded=[np.frombuffer(base64.b64decode(m['v']),'<f4').reshape(-1,m['l']//3,3) for m in meshes]
error=0.
tested=0
for f in range(361,721):
    sc.frame_set(f)
    for actor,o in zip(rows,actors):
        if o.hide_render:continue
        if not o.data.shape_keys and actor['frames']:continue
        if not actor['frames']:actor['first']=f
        keys=o.data.shape_keys
        frame=[round(x,6)for col in o.matrix_world.col for x in col]
        if keys:
            for i,k in enumerate(keys.key_blocks[1:]):
                if k.value>.00001:frame.extend([i+1,round(k.value,6)])
        actor['frames'].append(frame)
        if f in testframes and keys:
            basis=decoded[actor['mesh']]
            pos=basis[0].copy()
            for key,weight in zip(frame[16::2],frame[17::2]):
                pos+=weight*(basis[key]-basis[0])
            transform=np.array(frame[:16]).reshape(4,4).T
            world=pos@transform[:3,:3].T+transform[:3,3]
            actual=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            q=np.empty_like(pos);actual.data.vertices.foreach_get('co',q.ravel())
            T=np.array(actual.matrix_world)
            ref=q@T[:3,:3].T+T[:3,3]
            error=max(error,float(np.linalg.norm(world-ref,axis=1).max()))
            tested+=len(q)
print('Comparison against Blender',len(testframes),'frames',tested,'positions','max_error_m',error)
assert error<.0002
assert all(len(r['frames']) in (168,192,360,1) for r in rows)
output=json.dumps([meshes,rows],separators=(',',':'),ensure_ascii=False)
page=(base/'src'/'player.html').read_text().replace('/*KEYED_MESHES*/null',output)
target.write_text(page)
print(target,target.stat().st_size,len(meshes),len(rows),flush=True)
