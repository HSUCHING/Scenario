"""Reopen the saved binary, inspect evaluated actor meshes in world and camera space."""
from pathlib import Path
import bpy, json, sys, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
r=int(sys.argv[1]);base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base/f'云阙_渡愿_R{r}.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
report={}
for f in (1,64,120,121,192,265,314,356,360,361,432,528,529,621,720):
    sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    def project(p):return [round(x,5) for x in world_to_camera_view(sc,sc.camera,p)]
    for label in ('岑','衡'):
        rig=bpy.data.objects[label+' · 骨架'];P=rig.pose.bones
        info=report.setdefault(label,dict(bones=len(P),shots={}))
        assert len(P)==163
        def at(b):return rig.matrix_world@P[b].head
        eyes=(at('eye.L')+at('eye.R'))*.5
        x=dict(root=list(rig.location),eyes=project(eyes),look=list((rig.matrix_world.to_3x3()@P['eye.L'].vector).normalized()),blink=bpy.data.objects[label+' · 形体'].data.shape_keys.key_blocks['眨眼'].value)
        info['shots'][f]=x
        obs=[o for o in sc.objects if o.get('演员')==label and o.type=='MESH' and not o.hide_render]
        info['meshes']=len(obs)
        for o in obs:
            v=o.evaluated_get(dg);q=np.empty((len(v.data.vertices),3),'f')
            v.data.vertices.foreach_get('co',q.ravel())
            assert np.isfinite(q).all() and len(q)
            if o.name.endswith('双眸'):
                x['eye_offset_mm']=round((v.matrix_world@Vector(q.mean(0))-eyes).length*1000,3)
        x['height_px_720']=round(720*(project(eyes)[1]-project(rig.location)[1]),1)
for a,b in report.items():
    print(a,b['meshes'],[(f,v['height_px_720'],v['eye_offset_mm']) for f,v in b['shots'].items()])
    assert np.ptp(np.array([v['look'] for v in b['shots'].values()]),axis=0).max()>.25
(base/f'log/cast-R{r}.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
