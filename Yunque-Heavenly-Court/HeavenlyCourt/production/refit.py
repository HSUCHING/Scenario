import bpy,sys,os
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
from camera import sc,cameras
sc.timeline_markers.clear()
for cam in list(sc.objects):
    if cam.type=='CAMERA':bpy.data.objects.remove(cam,do_unlink=True)
cameras();sc.render.resolution_percentage=25;sc.frame_step=6
sc.render.filepath=os.path.abspath('preview/p_')
sc.world=bpy.data.worlds.new('blue');sc.world.color=(.30,.51,.61);sc.display.shading.background_type='WORLD'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('preview/HallStudy.blend'))
bpy.ops.render.render(animation=True)
