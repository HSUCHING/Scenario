"""Only renders the designated 1280 x 720 blind review frames for a given round."""
import sys,time,bpy
from pathlib import Path
import struct
def check(p):
    with p.open('rb') as stream:
        assert stream.read(8)==bytes.fromhex('89504e470d0a1a0a')
        stream.seek(16)
        assert struct.unpack('>II',stream.read(8))==(1280,720)
        stream.seek(-8,2)
        assert stream.read(8)==bytes.fromhex('49454e44ae426082')
base=Path(__file__).resolve().parents[1]
rev=int(sys.argv[-1])
assert rev in (16,17,18)
bpy.ops.wm.open_mainfile(filepath=str(base/f'云阙_渡愿_R{rev}.blend'),load_ui=False,use_scripts=False)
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
sc.cycles.samples=14
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.075
sc.cycles.adaptive_min_samples=4
sc.cycles.max_bounces=3
sc.cycles.volume_step_rate=7.6
sc.cycles.volume_max_steps=72
sc.cycles.use_denoising=True
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
# Stage tests use exactly the selected cameras. Keep the active side in full.
for ob in sc.objects:
    for mod in ob.modifiers:
        if mod.type=='SUBSURF':
            mod.render_levels=1
            mod.quality=1
            mod.use_limit_surface=False
sc.cycles.debug_use_compact_bvh=True
sc.cycles.volume_biased=True  # fixed-step ray marching, honour step size
sc.cycles.use_volume_guiding=False
sc.cycles.use_light_tree=True
sc.render.use_persistent_data=True
def stats(*args):
    if args and isinstance(args[-1],str): print(args[-1],flush=True)
bpy.app.handlers.render_stats.append(stats)
sc.render.use_overwrite=False
folder=base/'review'/f'R{rev}'
folder.mkdir(parents=True,exist_ok=True)
for f in {16:(314,621),17:(64,432),18:(64,314,621)}[rev]:
    for col in sc.collection.children:
        tag=int(col.name[:2]) if col.name[:2].isdigit() else -1
        if tag<3:continue
        if tag==29 or tag>=74:continue
        if tag==34:
            for ob in col.objects:
                if ob.name.startswith("四十八葉"):ob.hide_render=f<=360
            continue
        near=3<=tag<=20 or tag in (48,49,51,52,54,55,58,59,60,65,66,67)
        col.hide_render=near if f>360 else not near
    out=folder/f'F{f:04d}.png'
    if out.exists():
        check(out)
        continue
    sc.frame_set(f);sc.render.filepath=str(out)
    print('RENDER',f,sc.camera.name,sc.cycles.samples,flush=True)
    t=time.monotonic()
    assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
    check(out)
    print('COMPLETED',f,round(time.monotonic()-t,3),flush=True)
