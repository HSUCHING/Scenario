import bpy, os
from mathutils import Vector
sc=bpy.context.scene
print('SETTINGS',sc.render.engine,sc.cycles.samples,sc.view_settings.view_transform,sc.render.resolution_percentage,sc.render.resolution_x,sc.render.resolution_y,sc.render.fps,sc.render.use_motion_blur,sc.frame_end)
missing=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file and not os.path.exists(bpy.path.abspath(im.filepath))]
print('PACKED',len([im for im in bpy.data.images if im.packed_file]),'MISSING',missing)
print('STATS',sc.statistics(bpy.context.view_layer))
print('CAMERAS',[(m.name,m.frame)for m in sc.timeline_markers])
for ob in bpy.data.objects:
    if ob.type=='MESH' and (ob.display_type=='WIRE' or '斜雪' in ob.name or '天尘' in ob.name):
        ob.hide_set(True)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
for f in range(1,721):
    sc.frame_set(f);camera=sc.camera
    mat=camera.matrix_world
    dist,what=10000,''
    for q in list(camera.data.view_frame(scene=sc))+[Vector((0.,0.,-1.))]:
        ok,pos,_,_,obj,_=sc.ray_cast(dg,mat.translation,mat.to_3x3()@q.normalized(),distance=750)
        x=(pos-mat.translation).length
        if ok and x<dist:dist=x;what=obj.name
    print('NEAREST',f,camera.name,round(dist,3),what)
for o in sc.objects:
    if 'CMA 1973.85' in o.name:
        p=[o.matrix_world@Vector(c)for c in o.bound_box]
        print('BOUNDS',o.name,tuple(round(min(q[i]for q in p),3)for i in range(3)),tuple(round(max(q[i]for q in p),3)for i in range(3)))
print('MESHES',len([o for o in sc.objects if o.type=='MESH']))
print('COLLECTIONS',[c.name for c in sc.collection.children])
print('VOLUMES',len([o for o in sc.objects if o.display_type=='WIRE']))
print('LIGHTS',len([o for o in sc.objects if o.type=='LIGHT']))
