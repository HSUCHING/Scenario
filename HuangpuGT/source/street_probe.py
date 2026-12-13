"""Bake a local daylight reflection for CPU captures with no realtime probe."""
from pathlib import Path
import bpy
from math import pi

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'art/Bund.blend'), load_ui=False, use_scripts=False)
s = bpy.context.scene
s.cycles.samples = 3
s.cycles.use_denoising = True
s.cycles.device = 'CPU'
s.cycles.max_bounces = 2
s.render.resolution_x = 1536
s.render.resolution_y = 768
s.render.resolution_percentage = 100
s.render.threads_mode = 'FIXED'
s.render.threads = 3
s.render.image_settings.file_format = 'JPEG'
s.render.image_settings.quality = 95
cam = bpy.data.objects.new('Road reflection',bpy.data.cameras.new('Panorama'))
s.collection.objects.link(cam)
cam.data.type = 'PANO'
cam.data.panorama_type='EQUIRECTANGULAR'
cam.data.clip_end=1600
cam.rotation_euler = (pi/2,0,0)
cam.location=(2.11,-6,1.0)
s.camera=cam
s.render.filepath=str(root/'game/StreetReflection.jpg')
bpy.ops.render.render(write_still=True)
