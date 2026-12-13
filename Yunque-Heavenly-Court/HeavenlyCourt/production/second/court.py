"""云阙 · on top of Snowbound_R4, never writes to the source."""
import bpy,math,sys,os,random,time
from mathutils import Vector as V,Matrix,noise as N
from math import pi, sin, cos, tau, exp, sqrt, atan2
import numpy as np
from pathlib import Path
pdir=Path(__file__).resolve().parent
dest=pdir.parent.parent
root=str(dest.parent)
sys.path.insert(0,str(pdir))
from camera import sc,cameras
assert Path(bpy.data.filepath).name=='Snowbound_R4.blend'
out=dest/'云阙_天宫精修.blend'
assert not out.exists()
bpy.context.preferences.filepaths.save_version=0
clock=time.monotonic()
def log(*args):print(round(time.monotonic()-clock,2),*args,flush=True)
def include(file):exec(compile((pdir/file).read_text(),file,'exec'),globals())
R=random.Random(90431);u=R.uniform;pick=R.choice
materials={m.name:m for m in bpy.data.materials}
include('meshlib.py')
sc.timeline_markers.clear()
for cam in list(sc.objects):
    if cam.type=='CAMERA':bpy.data.objects.remove(cam,do_unlink=True)
for c in list(bpy.data.collections):
    if c.name.startswith('00 '):bpy.data.collections.remove(c)
cameras()
# Open the valley behind the lower monastery. Keep the scans as the structural side cliffs.
for obj in list(sc.objects):
    if obj.type!='MESH':continue
    if obj.name in ('东岭','西岭','南山与谷底','背坡与崖根'):
        a=np.empty(len(obj.data.vertices)*3,dtype=np.float32);obj.data.vertices.foreach_get('co',a)
        v=a.reshape(-1,3);x,y,z=v.T
        if obj.name in ('东岭','西岭'):
            t=np.clip((y-56.)/72,0,1)
            x[:]+=(-1 if obj.name=='西岭' else 1)*(t*t*(3-2*t)*121+np.clip((z-18)/20,0,1)*8)
            y[:]+=np.maximum(y-92,0)*1.27
        else:
            y[:]+=np.clip((y-60.)/39,0,1)*296
        obj.data.vertices.foreach_set('co',a);obj.data.update()
    if obj.get('source','').startswith('CC0') or obj.name in ('mountainside','coastal_cliff_02','drone_rock_01','drone_rock_02_LOD0'):
        key=obj.get('source',obj.name).split('/')[-1]
        setup={'mountainside':((-45,88,2),(4.74,4.2,5.61),76),
        'namaqualand_cliff_02':((96,209,-5),(7,4.8,11),-77),
        'coastal_cliff_02':((-101,222,-8),(4.3,5.45,9.2),78),
        'namaqualand_cliff_01':((40,88,-2),(7,4.21,8.1),-64)}
        if key in setup:
            pos,s,rot=setup[key];obj.location=pos;obj.scale=s;obj.rotation_euler.z=math.radians(rot);log(key,pos)
# Re-shape the haze envelope for distances up to 500 metres.
for obj in sc.objects:
    if obj.name.startswith('山岚'):
        obj.scale=(2.22,2.13,3.6);obj.location=(0,56,11)
    if obj.name.startswith('崖口反光'):
        obj.data.energy=4300
fog=next(n for n in materials['寒岚'].node_tree.nodes if n.type=='VOLUME_SCATTER')
fog.inputs['Density'].default_value=.00082
fog.inputs['Color'].default_value=(.312,.556,.773,1)
mat('青烟铜',(.092,.041,.016),.54,.57,scale=.204,bump=.00163,weather=.8)
mat('琉璃烛油',(.122,.043,.009),.159,.37,scale=.099,bump=.00043)
mat('深檐',(.029,.023,.019),.76,scale=.83,bump=.02)
mat('青金',(.016,.056,.066),.35,.42,scale=.46,bump=.0021)
mat('孔雀釉',(.014,.079,.090),.295,.28,scale=1.89,bump=.009,weather=.79)
mat('铅青',(.017,.032,.045),.39,.39,scale=2.63,bump=.024)
mat('泥金',(.644,.355,.097),.326,.82,scale=.73,bump=.003,weather=.74)
mat('缂金',(.67,.329,.092),.396,.74,scale=.31,bump=.0025,glow=.133)
mat('莲华',(.37,.167,.048),.455,.753,scale=9.5,bump=.035,coord=(1.45,1.21,.73),weather=.79)
mat('赤金',(.571,.313,.099),.397,.827,scale=12.5,bump=.019,weather=.731,coord=(1.62,1,.75))
mat('玉陛',(.36,.449,.453),.53,.028,scale=1.74,bump=.024,weather=.54)
mat('古壁',(.66,.496,.292),.8,scale=6.,bump=.037,weather=.57)
mat('龙鳞',(.018,.165,.144),.36,.44,scale=1.4,bump=.019)
mat('石绿',(.037,.246,.189),.45,.2,scale=2.2,bump=.024)
mat('灯纱',(1,.38,.092),.68,scale=.44,bump=.0018,glow=2.75)
mat('珠光',(1,.588,.227),bump=0,glow=7.6)
mat('日轮',(.97,.581,.194),.31,.69,scale=.47,bump=.003,glow=1.64)
mat('冷焰',(.45,.82,1),bump=0,glow=3.2)
mat('薄冰',(.145,.268,.31),.193,.19,scale=2.93,bump=.008)
log('loaded',len(sc.objects))
include('halls.py')
include('spaces.py')
log('architecture',sc.statistics(bpy.context.view_layer))
include('aureole.py')
include('dragon.py')
bpy.context.view_layer.update()
log('sculpture',sc.statistics(bpy.context.view_layer))
include('candles.py')
include('cloud.py')
sc.frame_set(621);bpy.context.view_layer.update()
for o in sc.objects:
    if 'CMA 1973.85' in o.name:
        p=[o.matrix_world@V(c)for c in o.bound_box]
        log('BOUNDS',o.name,tuple(round(min(q[i]for q in p),3)for i in range(3)),tuple(round(max(q[i]for q in p),3)for i in range(3)))
log('SCENE',len(sc.objects),len(sc.collection.children),len(bpy.data.materials))
sc['项目']='云阙 · Heavenly Court / Cycles + AgX / 24 fps'
sc['场景说明']='雪中山寺沿崖向上，接礼佛坪、苍龙壁、九孔桥、六重天殿、浮图与须弥金身。上院比例为艺术设定。'
sc['建模依据']='原片 00:00–00:03 / 00:14–00:19 / 00:20–00:22 / 00:25–00:31。保留 R4 物理供器与下院。'
sc.cycles.samples=20;sc.cycles.adaptive_threshold=.063;sc.cycles.volume_step_rate=5.5
sc.cycles.volume_max_steps=212
sc.view_settings.exposure=.25
sc.cycles.sample_clamp_direct=12.0
sc['版本']='天宫精修 · 复核上院静帧 432、621'

sc.render.filepath='//frames/Court_'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.clip_end=2000
        area.spaces.active.shading.color_type='MATERIAL';area.spaces.active.overlay.show_overlays=False
if '--save' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    log('SAVED',out,sc.statistics(bpy.context.view_layer))
