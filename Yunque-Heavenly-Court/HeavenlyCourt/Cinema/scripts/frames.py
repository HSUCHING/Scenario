"""Only renders the two 1280 x 720 blind review frames for a given round."""
import sys,time,bpy
from pathlib import Path
from PIL import Image
base=Path(__file__).resolve().parents[1]
rev=int(sys.argv[1])
assert rev in (1,2,3)
bpy.ops.wm.open_mainfile(filepath=str(base/f'云阙_霁光_R{rev}.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.refresh_devices()
sc.cycles.device='CPU'
for kind in ('OPTIX','CUDA','HIP','ONEAPI','METAL'):
    if any(d.type==kind for d in prefs.devices):
        prefs.compute_device_type=kind
        for d in prefs.devices:d.use=(d.type==kind)
        sc.cycles.device='GPU'
        break
print('Device',sc.cycles.device,[(d.type,d.name)for d in prefs.devices])
sc.render.resolution_x=1280;sc.render.resolution_y=720
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
sc.render.threads_mode='FIXED'
sc.render.threads=4
sc.cycles.samples=10
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.077
sc.cycles.adaptive_min_samples=4
sc.cycles.max_bounces=4
sc.cycles.volume_step_rate=6.4
sc.cycles.volume_max_steps=88
sc.cycles.use_denoising=True
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
sc.render.use_persistent_data=True
sc.render.use_overwrite=False
folder=base/'review'/f'R{rev}'
folder.mkdir(parents=True,exist_ok=True)
for f in (432,621):
    out=folder/f'F{f:04d}.png'
    if out.exists():
        with Image.open(out)as im:
            assert im.size==(1280,720)
            im.verify()
        continue
    sc.frame_set(f);sc.render.filepath=str(out)
    print('RENDER',f,sc.camera.name,sc.cycles.samples,flush=True)
    t=time.monotonic()
    assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
    with Image.open(out)as im:
        assert im.size==(1280,720)
        im.verify()
    print('COMPLETED',f,round(time.monotonic()-t,3),flush=True)
