"""Read animated vertices directly from the linked Blender motion study."""
from pathlib import Path
import sys,bpy,numpy as np
project=Path(sys.argv[-2]).resolve()
out=Path(sys.argv[-1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(project),load_ui=False,use_scripts=False)
s=bpy.context.scene
assert all(not lib.is_missing for lib in bpy.data.libraries)
print('Linked',[lib.filepath for lib in bpy.data.libraries])
assert len(s.objects)>350
cameras=np.fromfile(out/'cameras','f').reshape(-1,16)
with (out/'birds').open('wb') as fp:
    for f in range(1,721):
        s.frame_set(f)
        assert np.allclose(s.camera.matrix_world.translation,cameras[f-1,:3],atol=.0002)
        if f<361:continue
        dg=bpy.context.evaluated_depsgraph_get()
        birds=[ob for ob in s.objects if ob.name.startswith(('掠壁 ·','归云 ·')) and not ob.hide_render]
        if f in (361,529):
            print('New flock',f,len(birds),flush=True)
            assert len(birds)==(5 if f==361 else 7)
            m=birds[0].data
            np.array([len(birds),len(m.vertices),len(m.polygons)],'i').tofile(fp)
            np.array([p.vertices[:] for p in m.polygons],'i').tofile(fp)
            np.array([p.material_index for p in m.polygons],'i').tofile(fp)
        for ob in birds:
            e=ob.evaluated_get(dg)
            p=np.empty((len(e.data.vertices),3),'f')
            e.data.vertices.foreach_get('co',p.ravel())
            mx=np.asarray(e.matrix_world,dtype='f')
            (p@mx[:3,:3].T+mx[:3,3]).tofile(fp)
print('Camera match verified on all 720 frames')
