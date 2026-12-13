import bpy,sys,os,time
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sc=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='METAL';prefs.refresh_devices()
for d in prefs.devices:
    d.use=(d.type=='METAL');print('DEVICE',d.name,d.use,flush=True)
assert any(d.use and d.type=='METAL' for d in prefs.devices)
opt=sys.argv[sys.argv.index('--')+1:]
name=opt.pop(0)
if name!='final':
    sc.render.resolution_x=1280;sc.render.resolution_y=720
    os.makedirs(root+'/review/'+name,exist_ok=True)
    for f in map(int,opt):
        sc.frame_set(f);sc.render.filepath=root+'/review/%s/F%04d.png'%(name,f)
        print('RENDER',f,sc.camera.name,sc.cycles.samples,flush=True)
        t=time.monotonic();bpy.ops.render.render(write_still=True)
        print('COMPLETED',f,round(time.monotonic()-t,3),flush=True)
else:
    sc.render.filepath=root+'/frames/Pass_'
    sc.render.use_overwrite=False
    print('FINAL',sc.render.resolution_x,sc.render.resolution_y,sc.frame_end,sc.cycles.samples,flush=True)
    bpy.ops.render.render(animation=True)
