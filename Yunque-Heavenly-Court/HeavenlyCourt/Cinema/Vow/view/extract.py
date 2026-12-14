"""Export a camera-limited 3D rehearsal for the browser. Never render or change the blend."""
import bpy,sys,base64,numpy as np,json,zlib,struct
from pathlib import Path
base=Path(__file__).resolve().parents[1]
rev=int(sys.argv[1])
out=Path(sys.argv[2])
if out.exists():raise FileExistsError(out)
bpy.ops.wm.open_mainfile(filepath=str(base/f'云阙_渡愿_R{rev}.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
for o in sc.objects:
    # Use the original hull for our interactive (non-photoreal) playback.
    for m in o.modifiers:
        if m.type in ('SUBSURF','BEVEL','SOLIDIFY'):m.show_viewport=False
starts=[1,121,265,361,529,721]
def arr(q,key,n=3,typ='f'):
    v=np.empty((len(q),n),typ);q.foreach_get(key,v.ravel());return v
def pack(q):
    return base64.b64encode(zlib.compress(np.ascontiguousarray(q).tobytes(),4)).decode()
def mat(m):
    if not m:return [.29,.3,.3,0.]
    name=m.name
    col=list(m.diffuse_color[:3])
    if not max(col) or name.startswith('岩层'):col=[.145,.15,.144]
    if name.startswith(('drone','mountain','coastal')):col=[.135,.128,.115]
    glow=0.
    if name in ('灯笼','灯纱','窗纸','窗影') or name.startswith(('紗','雪纸')):
        glow={'灯笼':1,'灯纱':.68,'窗纸':.61,'窗影':.34,'紗0':.041,'紗1':.093,'紗2':.24,'紗3':.56,
              '雪纸 • 0':.061,'雪纸 • 1':.21,'雪纸 • 2':.42}.get(name,.23)
        col=[.83,.27,.048]
    if name.startswith('隔扇纸'):
        glow=[0.0,.019,.156,.428][int(name[-1])]
    if name.startswith(('石板','水磨青磚','积水 • 青灰岩','湿石')):
        col={'石板':[.126,.125,.121],'水磨青磚':[.108,.109,.106]}.get(name,[.098,.107,.111])
    if name.startswith(('烛焰','火','焰','珠光','日轮')):col=[1,.51,.131];glow=1
    if name in ('赤金','泥金','嵌金 • 剝蝕','鎏金','缂金'):col=[.834,.403,.098]
    if name.startswith('老金箔'):col=[.52,.205,.068]
    return [*col,glow]
def col8(g):
    return np.clip(np.array([mat(m)for m in g.materials])*255,0,255).round().astype('u1')
def vec(v):return [round(float(j),6)for j in v]
def posed(o):
    g=o.data
    g.calc_loop_triangles()
    blocks=g.shape_keys.key_blocks if g.shape_keys else []
    poses=np.array([arr(k.data,'co') for k in blocks] or [arr(g.vertices,'co')])
    bound=poses.min((0,1));span=np.maximum(.0001,poses.max((0,1))-bound)
    q=np.uint16(np.clip((poses-bound)/span,0,1)*65535+.49)
    idx=arr(g.loop_triangles,'vertices',3,'i')
    mi=arr(g.loop_triangles,'material_index',1,'i').ravel()
    mask=next((u for u in o.modifiers if u.type=='MASK'),None)
    if mask:
        number=o.vertex_groups[mask.vertex_group].index
        visible=np.array([any(w.group==number and w.weight>.5 for w in v.groups) for v in g.vertices])
        use=visible[idx].all(1)
        idx=idx[use];mi=mi[use]
    order=np.argsort(mi);ids,cnt=np.unique(mi,return_counts=True)
    item=dict(pos=pack(q),low=vec(bound),step=vec(span),size=len(g.vertices)*3,ind=pack(idx[order].astype('<u4')),
                palette=col8(g)[ids].tolist(),counts=(cnt*3).tolist())
    control=next((u.object for u in o.modifiers if u.type=='ARMATURE'),None)
    if control:
        bones=[k.name for k in o.vertex_groups if k.name in control.data.bones and control.data.bones[k.name].use_deform]
        slots={o.vertex_groups[name].index:i for i,name in enumerate(bones)}
        links=[]
        for v in g.vertices:
            table=[(slots[w.group],w.weight)for w in v.groups if w.group in slots and w.weight>0]
            total=sum(w for _,w in table)
            links.extend((v.index,i,w/total) for i,w in table)
            if not table:links.append((v.index,len(bones),1.))
        item['skin']=dict(links=pack(np.asarray(links,'<f4')),stride=(len(bones)+1)*12,poses=[])
        item['rig']=[(control.pose.bones[b],control.data.bones[b].matrix_local.inverted())for b in bones]
    # Sample base colour once on the actual UV seams of the masked head.
    if mask or o.name.endswith('双眸'):
        image=next(n.image for n in g.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        w,h=image.size
        pix=np.empty((h,w,4),'f');image.pixels.foreach_get(pix.ravel())
        uv=arr(g.uv_layers.active.data,'uv',2)
        indices=arr(g.loops,'vertex_index',1,'i').ravel()
        colors=np.zeros((len(g.vertices),4),'u1')
        colors[indices,:3]=np.rint(255*np.clip(pix[(uv[:,1]*h).astype(int)%h,(uv[:,0]*w).astype(int)%w,:3],0,1)**2.2)
        item['paint']=pack(colors)
    return item
birds=list(next(c for c in sc.collection.children if c.name.startswith('过云')).objects)
extra=[o for o in sc.objects if o.type=='MESH' and (o.get('演员') or o.name.startswith(('听钟 •','拾级 •','桐油伞 •','禮佛 •','风幡 •','朝圣 •','提灯 •','烛焰 •','随风 •','行旅 •','风铎 •','祈带 •','栈客 •','过栈伞 •')))]
actors=birds+extra
meshes=[posed(o)for o in [birds[0]]+extra]
mov=[dict(mesh=max(i-11,0),name=o.name,frames=[]) for i,o in enumerate(actors)]
cams=[];roots=[]
for f in range(1,721):
    sc.frame_set(f);c=sc.camera;M=c.matrix_world
    roots.append([vec(sc.objects[n+' · 骨架'].matrix_world.translation) for n in ('岑','衡')])
    cams.append(vec([*M.translation,*M.col[0].xyz,*M.col[1].xyz,*(-M.col[2].xyz),c.data.lens/36,c.data.shift_y]))
    for o,data in zip(actors,mov):
        if o.hide_render:continue
        if o.name.startswith(('拾级','桐油伞','祈带','栈客','过栈伞')) and f>264:continue
        if o.name.startswith('烛焰') and not 265<=f<=360:continue
        if not o.get('演员') and not o.name.startswith(('拾级','桐油伞','随风','风铎','烛焰','祈带','栈客','过栈伞')) and f<361:continue
        part=meshes[data['mesh']]
        if 'rig' in part:
            matrices=[list((p.matrix@inv)[:3]) for p,inv in part['rig']]
            matrices.append(np.eye(4)[:3])
            part['skin']['poses'].append(np.array(matrices,'<f4'))
        if not data['frames']:data['start']=f
        state=vec([v for col in o.matrix_world.col for v in col])
        if o.data.shape_keys:
            for k,key in enumerate(o.data.shape_keys.key_blocks[1:]):
                if abs(key.value)>.00001:state.extend([k+1,round(key.value,6)])
        data['frames'].append(state)
for m in meshes:
    if 'rig' in m:
        del m['rig']
        m['skin']['poses']=pack(np.asarray(m['skin']['poses'],'<f4'))
sc.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
tracks=np.array(cams,'f')
print('Keyed',len(actors),'actors',len(cams),'frames',flush=True)
# Keep mesh triangles intersecting expanded shot frusta. Snap only distant detail to
# limit mobile vertex throughput. Quantize per object, not per world.
def visibility(v,cameras):
    scores=np.zeros(len(v),bool)
    for cam in cameras:
        p=v-cam[:3];z=p@cam[9:12]
        visible=(z>0)&(np.abs((p@cam[3:6])*cam[12])<z*.72)&(np.abs((p@cam[6:9])*cam[12]-cam[13]*z)<z*.443)
        scores|=visible
    return scores
chunks=[[] for _ in range(5)];stats=[0]*5
for ob in sc.objects:
    if ob.type!='MESH' or ob.hide_render or ob in actors or ob.display_type=='WIRE' or '斜雪' in ob.name:continue
    tag=ob.users_collection[0].name[:2]
    num=int(tag) if tag.isdigit() else 0
    near=num in (77,79,48,49,51,52,54,55,58,59,60,65,66,67) or 3<=num<=20
    shots=range(5) if num<=2 else (range(3) if near else range(3,5))
    e=ob.evaluated_get(dg);g=e.data
    if not len(g.vertices) or not len(g.materials):continue
    T=np.array(e.matrix_world,dtype='f')
    v=arr(g.vertices,'co')@T[:3,:3].T+T[:3,3]
    idx=mi=None
    for shot in shots:
        path=tracks[starts[shot]-1:starts[shot+1]-1]
        if shot==2 and num!=14 and (v[:,1].min()>75 or v[:,1].max()<31):continue
        mask=visibility(v,path[np.linspace(0,len(path)-1,5).round().astype(int)])
        if not mask.any() and num not in (2,3,21):continue
        if idx is None:
            g.calc_loop_triangles();idx=arr(g.loop_triangles,'vertices',3,'i')
            mi=arr(g.loop_triangles,'material_index',1,'i').ravel();rgb=col8(g)
        keep=mask[idx].any(axis=1)
        if num in (2,3,21) and not keep.all():
            keep|=visibility(v[idx].mean(axis=1),path[::40])
        if ob.name.startswith('融冰镜地'):keep[:]=True
        if not keep.any():continue
        ids=idx[keep];m=mi[keep]
        # Merge sub-pixel bevels while keeping the original positions for surviving triangles.
        scale=4.38 if num not in (2,16,22,23,33,31) else 7.33
        if num==16:scale=12.4
        if ob.name.startswith(('云上坐佛','螭吻','翻瓣')):scale=2.67
        if shot==2 and num!=14:scale=8.7
        center=path[len(path)//2]
        delta=np.maximum(.07,np.linalg.norm(v-center[:3],axis=1))
        step=2.**np.floor(np.log2(np.maximum(.0003,delta*scale/(940*center[12]))))
        if len(ids)>270 and num not in (21,60,66,67) and not ob.name.startswith(('经叶','书脊','刻印','融冰镜地','供案','蜡油挂壁')):
            xyz=np.int64(np.rint(v/step[:,None]))+65536
            q=xyz[:,0]+(xyz[:,1]<<18)+(xyz[:,2]<<36)+(np.int64(np.log2(step)+18)<<54)
            _,first,inv=np.unique(q,return_index=True,return_inverse=True)
            ids=first[inv[ids]]
            vis=(ids[:,0]!=ids[:,1])&(ids[:,0]!=ids[:,2])&(ids[:,1]!=ids[:,2])
            ids=ids[vis];m=m[vis]
        if not len(ids):continue
        pts=v[ids].reshape(-1,3)
        lo=pts.min(0);span=np.maximum(.0001,pts.max(0)-lo)
        q=np.asarray(np.clip((pts-lo)/span,0,1)*65535+.49,'<u2')
        colors=rgb[m]
        # Pack per triangle, local 16-bit positions and linear albedo/emission.
        data=np.empty((len(ids),22),'u1');data[:,:18]=q.view('u1').reshape(-1,18);data[:,18:]=colors
        chunks[shot].append(struct.pack('<I6f',len(ids),*lo,*span)+data.tobytes())
        stats[shot]+=len(ids)

print('triangles',stats,flush=True)
fixed=[pack(np.frombuffer(b''.join(v),dtype='u1'))for v in chunks]
out.write_text(json.dumps(dict(roots=roots,shots=fixed,stats=stats,actors=mov,meshes=meshes,cameras=cams,rev=rev),ensure_ascii=False,separators=(',',':')))
print(out,out.stat().st_size)
