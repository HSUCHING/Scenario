"""Run archived camera tests against one binary. Read-only. No renders."""
import bpy, bmesh, sys, runpy, io, contextlib, json, hashlib, re
from pathlib import Path
from collections import Counter
from mathutils import Vector
base=Path(__file__).resolve().parents[1]
r=int(sys.argv[1])
p=base/f'云阙_钟山_R{r}.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False)
s=bpy.context.scene
report=dict(project=p.name,sha256=hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),
            size=p.stat().st_size,blender=bpy.app.version_string,
            saved_frame=s.frame_current,engine=s.render.engine,transform=s.view_settings.view_transform,
            resolution=[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],
            timeline=[s.frame_start,s.frame_end,s.render.fps/s.render.fps_base],
            shutter=s.render.motion_blur_shutter if s.render.use_motion_blur else None,
            packed=sum(bool(im.packed_file) for im in bpy.data.images),
            external=list(bpy.utils.blend_paths(absolute=True,packed=False)),
            libraries=[l.filepath for l in bpy.data.libraries],
            counts=dict(Counter(ob.type for ob in s.objects)),stats=s.statistics(bpy.context.view_layer),
            shots=[],geometry={})
assert report['packed']==31 and not report['external'] and not report['libraries']
assert report['resolution']==[1920,1080,100] and report['timeline']==[1,720,24]
assert report['shutter'] and report['engine']=='CYCLES' and report['transform']=='AgX'
assert report['counts']['CAMERA']==5
for ob in s.objects:
    if ob.type=='MESH' and (ob.name.startswith(('螭吻','翻瓣','云上坐佛','石心','金剛座'))):
        pts=[ob.matrix_world@Vector(c)for c in ob.bound_box]
        result=dict(bounds=[[round(fn(pt[i]for pt in pts),3) for i in range(3)]for fn in [min,max]])
        if ob.name.startswith(('螭吻','翻瓣')):
            bm=bmesh.new();bm.from_mesh(ob.data)
            result.update(boundary_edges=sum(e.is_boundary for e in bm.edges),
                          nonmanifold=sum(not e.is_manifold for e in bm.edges),signed_volume=round(bm.calc_volume(signed=True),2))
            bm.free()
        report['geometry'][ob.name]=result
# Match the review surface during ray tests. Do not save changes.
for ob in s.objects:
    for mod in ob.modifiers:
        if mod.type=="SUBSURF":
            mod.quality=1
            mod.use_limit_surface=False
for m in sorted(s.timeline_markers,key=lambda t:t.frame):
    s.frame_set(m.frame)
    cam=s.camera
    assert m.camera==cam and cam.data.dof.use_dof
    report['shots'].append(dict(frame=m.frame,camera=cam.name,lens=round(cam.data.lens,1),
                           fstop=round(cam.data.dof.aperture_fstop,1)))
assert [sh['frame'] for sh in report['shots']]==[1,121,265,361,529]
# Check a complete wingbeat, visibility at the cuts and metre-scale motion.
flock=next(c for c in s.collection.children if c.name.startswith('过云'))
assert len(flock.objects)==12
fly=[]
for frame,expected in ((1,0),(360,0),(361,5),(432,5),(528,5),(529,7),(621,7),(720,7)):
    s.frame_set(frame)
    active=[o for o in flock.objects if not o.hide_render]
    assert len(active)==expected
    fly.append([frame,len(active)])
report['cranes']=fly
s.frame_set(418)
ob=next(o for o in flock.objects if not o.hide_render)
def vertices():
    o=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [v.co.copy() for v in o.data.vertices]
v1=vertices()
s.frame_set(425)
report['wing_displacement_m']=round(max((a-b).length for a,b in zip(v1,vertices())),3)
# The first bird can glide through 418–425. Also test all 12 birds over
# a full second, separately in each shot, in object space (no flight translation).
if r>=5:
    peaks={}
    for initial in (380,549):
        s.frame_set(initial)
        for ob in [b for b in flock.objects if not b.hide_render]:
            s.frame_set(initial)
            v1=vertices()
            peak=0
            for f in range(initial+2,initial+25,2):
                s.frame_set(f)
                peak=max(peak,max((a-b).length for a,b in zip(v1,vertices())))
            peaks[ob.name]=round(peak,4)
    assert len(peaks)==12 and min(peaks.values())>.1
    report['peak_local_deformation_m']=peaks
else:
    assert report['wing_displacement_m']>.1
if r>=6:
    import numpy as np
    flags=[ob for ob in s.objects if ob.name.startswith('风幡 • ')]
    assert len(flags)==6
    measures={o.name:{'max_pin_shift_m':0.,'max_hem_shift_m':0.,'sampled_frames':0} for o in flags}
    start={}
    for f in range(361,721,3):
        s.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        for ob in flags:
            e=ob.evaluated_get(deps)
            vertices=e.data.vertices
            q=np.empty((len(vertices),3),'f')
            vertices.foreach_get('co',q.ravel())
            # The solidify modifier adds a second surface. Check the first perimeter.
            a=q[:(32+1)*(93+1)].reshape(94,33,3)
            ref=start.setdefault(ob.name,a.copy())
            travel=np.linalg.norm(a-ref,axis=2)
            d=measures[ob.name]
            for ix,label in [(0,'max_pin_shift_m'),(-1,'max_hem_shift_m')]:
                d[label]=max(d[label],round(float(travel[ix].max()),5))
            d['sampled_frames']+=1
    assert all(row['max_pin_shift_m']<.01 and row['max_hem_shift_m']>.25 for row in measures.values()),measures
    report['banner_motion']=measures
report['architecture']={}
for o in s.objects:
    if o.type=='MESH' and o.users_collection[0].name[:2].isdigit() and int(o.users_collection[0].name[:2])>=39:
        bb=[o.matrix_world@Vector(c) for c in o.bound_box]
        report['architecture'][o.name]={'vertices':len(o.data.vertices),'faces':len(o.data.polygons),
            'bounds':[[round(fn(q[j] for q in bb),3)for j in range(3)]for fn in [min,max]]}
report['architecture_rays_exclude']='clouds, smoke, snow, cranes'
flock.hide_viewport=True
capture=io.StringIO()
with contextlib.redirect_stdout(capture):
    runpy.run_path(str(base.parent.parent/'production'/'verify.py'))
seen=set()
for line in capture.getvalue().splitlines():
    if line.startswith('NEAREST '):
        _,frame,shot,tail=line.split(maxsplit=3)
        _,d,obj=tail.split(maxsplit=2)
        sh=report['shots'][int(shot)-1]
        seen.add(int(frame))
        if float(d)<sh.get('min_m',1e6): sh.update(min_m=float(d),at_frame=int(frame),hit=obj)
assert seen==set(range(1,721))
report.update(frames_checked=len(seen),rays=5*len(seen))
out=base/'log'/f'R{r}.json'
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(out,report['sha256'],[s['min_m']for s in report['shots']])
