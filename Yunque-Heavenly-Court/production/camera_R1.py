import bpy,math,os
from mathutils import Vector
FPS=24
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.frame_start=1
sc.frame_end=30*FPS
sc.render.fps=FPS
sc.render.resolution_x,sc.render.resolution_y=1920,1080
sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
def cameras():
    c=bpy.data.collections.new('00   摄影机   •   35 mm gate')
    sc.collection.children.link(c)
    shots=[
    ('01   雪中遗伞',0,7,25,4,(-.48,-10.6,1.06),(.94,-6.7,1.92),(-1.05,-6.05,1.32),(.0,25.0,17.4),4.1,29.0),
    ('02   山门与长阶',7,15,26,5.6,(9.8,1.0,12.1),(2.25,11.4,15.45),(-1.3,29.5,15.35),(-.15,30.2,16.7),31,17),
    ('03   残香',15,21,50,3.5,(.39,32.55,12.21),(1.65,32.92,12.37),(1.55,35.04,11.99),(1.71,35.07,12.01),2.8,2.15),
    ('04   见佛',21,30,25,5.6,(-.92,31.9,12.28),(.65,42.15,14.58),(0,73,23.6),(0,81,28.75),20,37)]
    for name,start,end,lens,stop,p,q,a,b,d1,d2 in shots:
        dat=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,dat);c.objects.link(cam)
        dat.lens=lens;dat.clip_end=2000;dat.clip_start=.045;dat.dof.use_dof=True;dat.dof.aperture_fstop=stop;dat.dof.aperture_blades=9
        f0=1+start*FPS; length=(end-start)*FPS
        marker=sc.timeline_markers.new(name,frame=f0);marker.camera=cam
        if start==0:sc.camera=cam
        angles=[(Vector(v)-Vector(u)).to_track_quat('-Z','Y').to_euler() for u,v in [(p,a),(q,b)]]
        for k in range(-1,length+2):
            t=k/length;s=t-.52*math.sin(t*2*math.pi)/(math.pi*2)
            cam.location=Vector(p).lerp(Vector(q),s)
            cam.rotation_euler=[u+(v-u)*s for u,v in zip(*angles)]
            fs=(max(0,min(1,(s-.12)/.72)) if start==0 else s)
            if start==0: fs=3*fs*fs-2*fs*fs*fs
            dat.dof.focus_distance=1/((1-fs)/d1+fs/d2)
            cam.keyframe_insert('location',frame=k+f0);cam.keyframe_insert('rotation_euler',frame=k+f0);dat.keyframe_insert('dof.focus_distance',frame=k+f0)
    sc.frame_set(1)
