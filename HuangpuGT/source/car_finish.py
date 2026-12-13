finish()
print('TOTAL',sum(len(p.vertices)-2 for me in bpy.data.meshes for p in me.polygons))
if 'build' in sys.argv:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'art/car.blend'),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(D/'game/car.glb'),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False,export_yup=True)
if 'show' in sys.argv:
    (D/'review').mkdir(exist_ok=True)
    scene.world=bpy.data.worlds.new('studio')
    world=scene.world;world.use_nodes=True
    nodes=world.node_tree.nodes
    sky=nodes.new('ShaderNodeTexEnvironment')
    sky.image=bpy.data.images.load(bpy.utils.system_resource('DATAFILES',path='studiolights/world/courtyard.exr'))
    world.node_tree.links.new(sky.outputs[0],nodes['Background'].inputs[0])
    nodes['Background'].inputs[1].default_value=1.2
    bpy.ops.mesh.primitive_plane_add(size=150,location=(0,0,-.003))
    bpy.context.object.data.materials.append(mat('ground',(.18,.18,.18)))
    cam=obj('Camera',bpy.data.cameras.new('Camera'));scene.camera=cam
    scene.render.engine='CYCLES';scene.cycles.samples=5;scene.cycles.max_bounces=4;scene.cycles.use_denoising=True
    scene.render.resolution_x=960;scene.render.resolution_y=600;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    for i,(loc,target,f) in enumerate([((4.1,-6.3,2.9),(0,-.28,.56),52),((-4.2,6.6,2.28),(0,.22,.55),54),((.05,-6.9,4.01),(0,-.35,.54),41),((-.396,-.485,1.052),(-.31,.27,.765),17),((6.9,0,1.88),(0,0,.54),48)]):
        if "cab" in sys.argv and i!=3:continue
        if "quick" in sys.argv and i>1:break
        cam.location=loc;cam.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
        scene.render.filepath=str(D/f'review/car{i}.jpg')
        scene.render.image_settings.file_format='JPEG'
        bpy.ops.render.render(write_still=True)
