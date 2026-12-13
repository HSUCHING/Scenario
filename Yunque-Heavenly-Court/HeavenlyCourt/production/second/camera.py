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
    ('01   雪路初见',0,5,23,4.5,(-.48,-10.6,1.06),(.93,-7.14,1.84),(-1.05,-6.05,1.32),(.0,25.,18.6),4.1,31),
    ('02   入云栈',5,11,19.2,6.3,(3.92,-1.72,5.49),(.8,6.92,9.46),(-9.,29.,21.45),(-9.3,33.,32.1),32.,39.),
    ('03   一炷香',11,15,50,3.5,(.49,32.55,12.21),(1.61,32.92,12.35),(1.55,35.04,11.99),(1.71,35.07,12.01),2.8,2.15),
    ('04   苍龙照壁',15,22,19.2,6.3,(-21.4,101.1,19.82),(-14.8,111.6,21.65),(-47.,189.,53.),(-23.,193.,65.),41.,86.),
    ('05   须弥金身',22,30,15.9,7.1,(-6.8,94.6,19.74),(3.75,108.8,21.96),(-5.,221.,74.),(.5,234.,82.3),96.,143.)]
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
