"""Cross-check decoded, quantized rehearsal poses against the source animation, without rendering."""
from pathlib import Path
import bpy,base64,sys,numpy as np,json,zlib
base=Path(__file__).resolve().parents[1]
data=json.loads(Path(sys.argv[1]).read_text())
r=data['rev']
bpy.ops.wm.open_mainfile(filepath=str(base/f'云阙_渡愿_R{r}.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
def decode(encoded,dtype):
    return np.frombuffer(zlib.decompress(base64.b64decode(encoded)),dtype)

def deform(m,q,k):
    if 'skin' not in m:return q
    sk=m['skin']
    if 'compiled' not in sk:
        a=decode(sk['links'],'<f4').reshape(-1,3)
        mats=decode(sk['poses'],'<f4').reshape(-1,sk['stride']//12,3,4)
        sk['compiled']=(a[:,0].astype(int),a[:,1].astype(int),a[:,2:],mats)
    i,j,w,frames=sk['compiled']
    M=frames[k,j]
    new=np.zeros_like(q)
    np.add.at(new,i,(np.einsum('nij,nj->ni',M[:,:,:3],q[i])+M[:,:,3])*w)
    return new

models=[]
for m in data['meshes']:
    v=decode(m['pos'],'<u2').reshape(-1,m['size']//3,3)
    idx=decode(m['ind'],'<u4')
    assert idx.max()<v.shape[1] and len(idx)==sum(m['counts'])
    models.append(np.float32(v.astype(float)/65535*np.array(m['step'])+np.array(m['low'])))
for o in s.objects:
    for m in o.modifiers:
        if m.type in ('SUBSURF','BEVEL','SOLIDIFY','MASK'):m.show_viewport=False
frames=[1,33,64,103,120,121,139,192,241,264,265,282,299,314,345,360,361,408,432,491,528,529,569,621,684,720]
rows={}
checked=0;camerr=0.
for f in frames:
    s.frame_set(f)
    cam=s.camera;T=cam.matrix_world
    c=[*T.translation,*T.col[0].xyz,*T.col[1].xyz,*(-T.col[2].xyz),cam.data.lens/36,cam.data.shift_y]
    camerr=max(camerr,float(max(abs(np.array(data['cameras'][f-1])-c))))
    dg=bpy.context.evaluated_depsgraph_get()
    for actor in data['actors']:
        o=s.objects[actor['name']]
        i=f-actor['start']
        if i<0 or i>=len(actor['frames']):continue
        assert not o.hide_render
        e=o.evaluated_get(dg)
        v=models[actor['mesh']]
        pos=v[0].copy();fr=actor['frames'][i]
        for j,w in zip(fr[16::2],fr[17::2]):pos+=w*(v[j]-v[0])
        pos=deform(data['meshes'][actor['mesh']],pos,i)
        M=np.float32(fr[:16]).reshape(4,4).T
        q=np.empty_like(pos);e.data.vertices.foreach_get('co',q.ravel())
        B=np.array(e.matrix_world)
        error=np.linalg.norm(pos@M[:3,:3].T+M[:3,3]-(q@B[:3,:3].T+B[:3,3]),axis=1)
        checked+=len(q)
        rows[o.name]=max(rows.get(o.name,0),round(float(error.max())*1000,5))
report={'sampled_frames':frames,'vertex_positions':checked,'camera_max_abs_error':camerr,'max_vertex_error_mm_by_actor':rows,'static_triangle_counts':data['stats']}
(base/'log'/f'viewer-R{r}.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(checked,'positions max error mm',max(rows.values()),len(rows),'actors',camerr,'camera max abs error')
assert len(rows)==len(data['actors']) and max(rows.values())<1.0 and camerr<.00001
