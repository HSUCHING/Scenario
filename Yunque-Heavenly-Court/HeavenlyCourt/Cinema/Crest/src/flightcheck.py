"""Sample five moving tracks per bird against stationary scene geometry."""
from pathlib import Path
import bpy,sys,json,numpy as np
from mathutils import Vector
base=Path(__file__).resolve().parents[1]
r=int(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=str(base/f'云阙_钟山_R{r}.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
flock=next(c for c in s.collection.children if c.name.startswith('过云'))
track={}
for f in range(1,721):
    s.frame_set(f)
    group=[o for o in flock.objects if not o.hide_render]
    assert len(group)==(0 if f<361 else 5 if f<529 else 7)
    for ob in group:
        e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        p=np.empty((len(e.data.vertices),3),'f')
        e.data.vertices.foreach_get('co',p.ravel())
        idx=[0,p[:,0].argmin(),p[:,0].argmax(),p[:,1].argmin(),p[:,1].argmax()]
        # Track fixed feather indices. Wing geometry varies with the shape keys.
        t=track.setdefault(ob.name,dict(idx=idx,samples=[],min_camera_distance=999))
        pts=[e.matrix_world@Vector(q) for q in p[t['idx']]]
        t['samples'].append((f,pts))
        t['min_camera_distance']=min(t['min_camera_distance'],(e.matrix_world.translation-s.camera.matrix_world.translation).length)
flock.hide_viewport=True
for ob in s.objects:
    if ob.display_type=='WIRE' or '斜雪' in ob.name:ob.hide_set(True)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
report={'frames_checked':720,'traces':0,'hits':[],'birds':{}}
for name,t in track.items():
    samples=t['samples']
    dist=0
    for (f,p),(g,q) in zip(samples,samples[1:]):
        dist+=(p[0]-q[0]).length
        for j,(a,b) in enumerate(zip(p,q)):
            if (a-b).length<1e-6:continue
            ok,v,_,_,o,_=s.ray_cast(dg,a,(b-a).normalized(),distance=(a-b).length)
            report['traces']+=1
            if ok:report['hits'].append([f,name,j,o.name])
    report['birds'][name]={'start':samples[0][0],'end':samples[-1][0],'tail_track_m':round(dist,2),
                            'min_camera_m':round(t['min_camera_distance'],2)}
print(report['traces'],len(report['hits']),report['hits'][:12])
(base/'log'/f'flight-R{r}.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
