"""Huangpu GT. +Y north, +X river, 1 m. Built with SamG's BlenderCLI."""
import bpy,random,os,sys,time,numpy as np
from pathlib import Path
from collections import defaultdict
from math import *
from mathutils import Vector,Matrix
root=Path(__file__).resolve().parents[1]
art=root/'art'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.render.resolution_x=1920;sc.render.resolution_y=1080
sc.render.resolution_percentage=100
sc.render.fps=30
sc.cycles.samples=12
sc.cycles.max_bounces=4
sc.cycles.transparent_max_bounces=12
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
bpy.context.preferences.filepaths.save_version=0
random.seed(239)
pick=random.choice
uni=random.uniform
mats={};tile={};batch=defaultdict(lambda:[[],[]])
def obj(name,me):
 o=bpy.data.objects.new(name,me);coll.objects.link(o);return o
def area(name):
 global coll
 coll=bpy.data.collections.new(name);sc.collection.children.link(coll)
def color(s):
 return tuple(((int(s[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def mat(n,c,r=.62,m=0,e=0,tex=None,scale=1,bump=0):
 a=mats[n]=bpy.data.materials.new(n);a.use_nodes=True
 tree=a.node_tree;bs=tree.nodes.get('Principled BSDF')
 rgb=color(c)+(1,);a.diffuse_color=rgb
 bs.inputs['Base Color'].default_value=rgb
 bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=m
 if e:
  bs.inputs['Emission Color'].default_value=rgb;bs.inputs['Emission Strength'].default_value=e
 if tex:
  tile[n]=scale
  def image(path):
   tx=tree.nodes.new('ShaderNodeTexImage');tx.location=(-700,150 if 'nor' not in path else -200);tx.image=bpy.data.images.load(str(art/path),check_existing=True)
   return tx
  tx=image(tex if tex.endswith('.png') else tex+'_diff.jpg')
  tree.links.new(tx.outputs[0],bs.inputs['Base Color'])
  if 'leaf' in n:
   tree.links.new(tx.outputs['Alpha'],bs.inputs['Alpha'])
   a.surface_render_method='DITHERED'
  if bump:
   ntx=image(tex+'_nor_gl.jpg');ntx.image.colorspace_settings.name='Non-Color';nm=tree.nodes.new('ShaderNodeNormalMap');nm.location=(-350,-200);nm.inputs[0].default_value=bump
   tree.links.new(ntx.outputs[0],nm.inputs['Color']);tree.links.new(nm.outputs[0],bs.inputs['Normal'])
 return a
mat('Tarmac','575755',.77,tex='asphalt_02',scale=5.35,bump=.27)
mat('Quay','757575',.61,tex='granite_tile',scale=3.25,bump=.55)
mat('Ashlar','cabfa2',.64,tex='stone_tile_wall',scale=5,bump=.42)
mat('Brick','934934',.76,tex='red_brick_03',scale=3.45,bump=.27)
for n,c in dict(Ivory='e5d6b8',Marl='baab93',Bone='d6cbb7',Sand='c8b28f',Grey='aaaba5',Shale='8f8b85',Umber='664f41',Linen='eae4d4',Coal='262929',Slate='44484a',Tyre='252424',Shadow='282523',Paint='e9e7da',Stripe='f8b72b',Planter='354529',Hedge='53652a',Leaf='738538',Sage='6b7637',Rose='b34136',Rust='854632',Honey='bf8d56',RoadBlue='075194',Traffic='17372e',Lake='618286',Cloud='a6adae',Pearl='e9e2d0',Pink='873245',Lilac='976485').items():mat(n,c)
for n,c,r,m in [('Glass','334253',.16,.51),('Ink','19232c',.23,.45),('Brass','be965f',.3,.7),('Belfry','577977',.48,.45),('Verdigris','38877a',.44,.35),('Steel','868987',.32,.68),('Wire','272a2b',.28,.45),('Blue','53768c',.24,.43),('Ocean','36525f',.19,.55),('Pewter','75868f',.25,.35),('River','517376',.23,.38),('Garnet','b83452',.21,.45)]:mat(n,c,r,m)
for n,c,e in [('Go','32ffb6',3),('Stop','ff2711',2),('Bulb','fff0d4',.85),('Cafe','ebbe87',.43)]:mat(n,c,.35,0,e)
# A single indexed mesh for each material in each city block.
def emit(m,verts,faces):
 V,F=batch[m];i=len(V);V.extend(verts);F.extend([tuple(i+j for j in f) for f in faces])
def flush():
 for m,(v,f) in batch.items():
  me=bpy.data.meshes.new(coll.name+' / '+m)
  me.from_pydata(v,[],f);me.materials.append(mats[m]);me.update()
  if m in tile:
   uv=me.uv_layers.new(name='UVMap');vi=np.empty(len(me.loops),dtype=np.int32);me.loops.foreach_get('vertex_index',vi)
   normal=np.empty(3*len(f),np.float32);me.polygons.foreach_get('normal',normal)
   idx=np.abs(normal.reshape(-1,3)).argmax(axis=1).repeat([len(b) for b in f])
   a=np.asarray(v)[vi];res=np.stack((np.where(idx==0,a[:,1],a[:,0]),np.where(idx==2,a[:,1],a[:,2])),axis=-1)
   uv.data.foreach_set('uv',(res/tile[m]).astype('f').ravel())
  obj(me.name,me)
 batch.clear()
boxf=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def B(m,x,y,z,w,d,h,a=0):
 u=w/2;v=d/2;t=h/2
 if not a:xy=((x-u,y-v),(x+u,y-v),(x+u,y+v),(x-u,y+v))
 else:
  c=cos(a);s=sin(a);xy=[(x+i*c-j*s,y+i*s+j*c) for i,j in ((-u,-v),(u,-v),(u,v),(-u,v))]
 emit(m,[(j,k,l) for l in (z-t,z+t) for j,k in xy],boxf)
def face(m,*v):emit(m,v,[range(len(v))])
def pipe(m,a,b,r,r2=None,k=8):
 if r2==None:r2=r
 a=Vector(a);b=Vector(b);v=(b-a).normalized()
 x=v.orthogonal().normalized();y=v.cross(x)
 ring=[x*cos(t*tau/k)+y*sin(t*tau/k) for t in range(k)]
 emit(m,[tuple(p+d*l) for p,l in ((a,r),(b,r2)) for d in ring],[((i-1)%k,i,i+k,(i-1)%k+k) for i in range(k)]+[tuple(reversed(range(k))),tuple(range(k,2*k))])
def cyl(m,x,y,z,h,r,t=None,k=12):pipe(m,(x,y,z),(x,y,z+h),r,t,k)
def lathe(m,x,y,profile,k=32,twist=0):
 v=[];f=[]
 for j,(z,r) in enumerate(profile):
  for i in range(k):
   a=i*tau/k+twist*j;v.append((x+r*cos(a),y+r*sin(a),z))
   if j:
    l=j*k+i;p=j*k+(i+1)%k;f.append((l-k,p-k,p,l))
 emit(m,v,f)
def ball(m,x,y,z,r,h=None,k=10):
 h=h or r
 lathe(m,x,y,[(z+h*sin(i*pi/8),max(.0001,r*cos(i*pi/8))) for i in range(-4,5)],k)
def street_font(key,defaults):
 candidates=[os.environ[key]] if key in os.environ else defaults
 for filename in candidates:
  path=Path(filename).expanduser()
  if path.is_file():return bpy.data.fonts.load(str(path))
 raise FileNotFoundError(f'Set {key} to a readable font file')
font=street_font('HUANGPU_CJK_FONT',['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','~/Library/Fonts/Microsoft YaHei.ttf'])
latin=street_font('HUANGPU_LATIN_FONT',['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf'])
def label(s,m,x,y,z,w,h,rot=0):
 data=bpy.data.curves.new(s,'FONT');data.body=s;data.font=font if not s.isascii() else latin;data.align_x='CENTER';data.align_y='CENTER';data.resolution_u=3
 o=obj(s,data);o.rotation_euler=(pi/2,0,rot);o.location=(x,y,z);data.materials.append(mats[m])
 dg=bpy.context.evaluated_depsgraph_get();tmp=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o,do_unlink=True)
 if not tmp.vertices:return
 u=[v.co.x for v in tmp.vertices];v=[v.co.y for v in tmp.vertices];sx=w/(max(u)-min(u));sy=h/(max(v)-min(v))
 emit(m,[(x+q.co.x*sx*cos(rot),y+q.co.x*sx*sin(rot),z+q.co.y*sy) for q in tmp.vertices],[tuple(p.vertices) for p in tmp.polygons]);bpy.data.meshes.remove(tmp)
area('01 / Bund • road')
L=184;R=40;W=7.6
def route(d,x):
 if d<2*L:return x,d-L,0
 d-=2*L
 if d<pi*R:
  a=d/R;return -R+(R+x)*cos(a),L+(R+x)*sin(a),a
 d-=pi*R
 if d<2*L:return -2*R-x,L-d,pi
 d-=2*L;a=pi+d/R;return -R+(R+x)*cos(a),-L+(R+x)*sin(a),a
total=4*L+tau*R
def stripe(m,start,end,x1,x2,z):
 n=max(1,ceil((end-start)/1.5));v=[];f=[]
 for j in range(n+1):
  for x in (x1,x2):
   a,b,_=route(start+(end-start)*j/n,x);v.append((a,b,z))
  if j:f.append((2*j-2,2*j-1,2*j+1,2*j))
 emit(m,v,f)
for i in range(8):
 s=i*total/8;t=(i+1)*total/8
 stripe('Tarmac',s,t,-W,W,0)
 for g in (1,-1):
  stripe('Stripe',s,t,.095*g-.06,.095*g+.06,.009)
  stripe('Paint',s,t,7.19*g-.072,7.19*g+.072,.009)
  stripe('Quay',s,t,min(W*g,19*g),max(W*g,19*g),.155)
for i in range(round(total/1.66)):
 d=total/round(total/1.66)
 for g in (1,-1):
  x,y,a=route((i+.5)*d,(W+.11)*g);B(pick(['Grey','Bone','Grey','Shale']),x,y,.069,.25,d*(1+(g*.192 if (368 < (i+.5)*d < 368+pi*R or (i+.5)*d>736+pi*R) else 0))-.006,.20,a)
for i in range(round(total/9)):
 for g in (-1,1):stripe('Paint',i*9,i*9+3.5,3.69*g-.067,3.69*g+.067,.01)
for x in (0,-80):
 for y in (-137,-62,54,139):
  for i in range(18):B('Paint',x+(i-8.5)*.81,y,.012,.43,4.25,.009)
  for g in (-1,1):
   B('Paint',x+3.61*g,y-3.66*g,.013,6.88,.33,.008)
   for u in (1.86,5.44):
    q=x+g*u;j=y-g*14
    B('Paint',q,j,.015,.19,3.9,.006)
    face('Paint',(q-g*.61,j+1*g,.018),(q+g*.61,j+1*g,.018),(q,j+3.69*g,.018))
  for q in (-1,1):
   a=x+q*7.4
   for k in range(5):B('Stripe',a+q*(k+.5)*.32,y,.176,.28,4,.023)
 for y in range(-177,180,11):
  for g in (-1,1):
   B('Wire',x+g*7.402,y,.012,.265,.83,.012)
   for j in range(10):B('Steel',x+g*7.402,y+j*.08-.36,.021,.23,.024,.009)
B('Quay',-40,0,-.28,62,392,.5)
B('Shale',0,0,-1.4,1220,1400,1.7)
B('River',338,80,-.46,628,1200,.05)
B('Quay',22,0,.054,9,484,.18)
flush()
print('road done',flush=True)
# Recessed lintels, arched doors, pilasters, stone window reveals.
def arch(m,x,y,z,r,d):
 for j in range(14):
  a=j*pi/14;b=(j+1)*pi/14
  face(m,*[(x,y+v*cos(t),z+v*sin(t)) for t,v in ((a,r),(a,r+d),(b,r+d),(b,r))])
def column(x,y,z,h,r):
 lathe('Bone',x,y,[(z,1.35*r),(z+.31,1.35*r),(z+.46,1.1*r),(z+.68,1.18*r),(z+.78,r),(z+h-1.42,.855*r),(z+h-1.31,r),(z+h-1.18,.89*r),(z+h-.47,1.29*r),(z+h-.36,1.39*r),(z+h-.24,1.37*r)],24)
 for a in range(10):
  ang=a*tau/10
  ball('Marl',x+r*cos(ang),y+r*sin(ang),z+h-.68,r*.25,.48,6)
 B('Ivory',x,y,z+h-.12,2.86*r,2.86*r,.26)
def block(id,x,y,w,floors,panels,kind=0,g=1):
 area('12 / '+id)
 h=floors*3.63+6.2;stone=pick(['Bone','Sand','Marl','Grey']) if kind>=3 else 'Bone'
 main=['Ashlar','Ashlar','Brick','Ashlar','Brick','Marl'][kind]
 def b(m,t,u,z,d,a,l):B(m,x+t*g,y+u,z,d,a,l)
 b(main,-11, h*0,h/2,22,w,h)
 b('Ashlar',.08,0,3.21,.32,w,6.1)
 for z,d,t,m in [(.44,.58,.64,'Shale'),(5.99,.78,.32,'Ivory'),(6.24,.64,.18,'Marl'),(h-.6,.47,.32,'Marl'),(h-.32,.87,.25,stone),(h,.98,.33,'Ivory'),(h+.57,.4,.82,stone),(h+1.1,.56,.28,stone)]:
  b(m,.12,0,z,d+.67,w+.52,t)
 for z in np.arange(1,6,.65):b('Marl',.261,0,z,.045,w,.042)
 spacing=w/panels
 for j in range(panels):
  u=-w/2+(j+.5)*spacing
  wide=spacing*(.54 if kind!=1 else .57)
  for k in range(floors+1):
   z=3.01 if k==0 else 4.52+3.63*k
   a=wide if k else spacing*.65;t=2.54 if k else 4.31
   p=.31 if k==0 else .065
   b('Shadow',p,u,z,.12,a+.24,t+.16)
   b(pick(['Glass','Ink','Glass','Ocean','Ink']),p+.066,u,z,.066,a,t)
   b('Wire',p+.13,u,z,.075,.068,t)
   for v in [0.26,-.28] if kind<=1 or k==0 else [.25]:
    b('Wire',p+.13,u,z+t*v,.07,a,.078)
   b(stone,p+.11,u,z-t*.5-.104,.44,a+.41,.20)
   if k==0 and kind in (0,2,4):
    r=a*.5
    b('Ashlar',p+.15,u,5.2,.11,a+.41,1.23)
    for l in range(12):
     t1=l*pi/12;t2=(l+1)*pi/12
     face('Ink',(x+g*(p+.24),y+u,4.49),(x+g*(p+.24),y+u+r*cos(t1),4.49+r*sin(t1)),(x+g*(p+.24),y+u+r*cos(t2),4.49+r*sin(t2)))
    arch('Ivory',x+g*(p+.26),y+u,4.49,r,.21)
    b(stone,p+.25,u,4.54+r,.27,.34,.6)
   if k and kind<5:
    b(stone,p+.079,u,z+t/2+.13,.32,a+.53,.19)
    for gg in (-1,1):b(stone,p+.068,u+gg*(a/2+.13),z,.23,.14,t+.19)
  if kind==1 or (kind in (2,3) and j%3==0):
   b(stone,.17,u-spacing*.5,(h+6)/2,.77,.48,h-6.3)
   b('Ivory',.31,u-spacing*.5,h-1.08,.96,.75,.46)
  for z in [h-.76]:b('Ivory',.47,u,z,.58,.36,.88)
 for side in [-1,1]:
  b(stone,.39,side*(w/2-.51),h/2,.89,1.05,h+.68)
  b(stone,.47,side*(w/2-.51),h+.55,1.15,1.31,1.72)
  for k in range(1,floors+1):
   for i in range(5):B('Glass',x-(i*4+3)*g,y+side*(w/2+.02),4.52+k*3.63,2.15,.12,2.44)
 if kind==0:
  b('Ashlar',1.02,0,3.36,2.26,30,6.48)
  for u in [-7,0,7]:
   b('Wire',2.16,u,2.66,.2,4.0,4.44)
   for e in range(9):b('Brass',2.28,u+(e-4)*.438,2.88,.09,.058,4.09)
   arch('Ivory',x+2.34,y+u,4.38,1.78,.34)
  for i in range(6):column(x+1.54,y-12.75+5.1*i,6.21,h-6.36,.89)
  for z,d,t in [(6.33,3.04,.47),(h-.14,3.19,.6),(h+.66,2.93,1.26),(h+1.48,3.75,.37),(h+2.35,3.12,1.42)]:
   b('Ivory' if t<1 else 'Bone',1.1,0,z,d,31.1,t)
  for i in range(6):b('Shale',2.08+.21*i,0,.52-i*.067,1.38,26,.14)
  q=x-8.8
  cyl('Ashlar',q,y,h,6.4,12.06,k=48)
  for i in range(32):
   a=i*tau/32;B('Glass',q+12*cos(a),y+12*sin(a),h+4.9,.15,1.57,2.26,a)
  cyl('Bone',q,y,h+6.07,.72,12.5,k=48)
  shape=[(h+6.74+8.46*sin(i*pi/26),11.86*cos(i*pi/26)) for i in range(13)]
  lathe('Belfry',q,y,shape,64)
  for n in range(24):
   a=n*tau/24
   for (z,r),(z2,r2) in zip(shape,shape[1:]):pipe('Grey',(q+r*cos(a),y+r*sin(a),z),(q+r2*cos(a),y+r2*sin(a),z2),.092,k=5)
  cyl('Ivory',q,y,h+14.63,2.9,2.22,k=16);ball('Belfry',q,y,h+17.49,2.28,1.52,20)
  cyl('Brass',q,y,h+18.4,5.5,.104)
 if kind==1:
  for s in [-1,1]:
   b('Ashlar',.9,s*4.9,5.35,2,1.48,10.6)
   b('Ivory',1.44,s*4.9,10.8,1.74,2.2,.54)
  b('Wire',.62,0,4.87,.48,8.32,8.46)
  b('Ivory',.91,0,10.41,2.56,12.63,1.58)
  for i in range(13):b('Brass',1, .57*(i-6),4.67,.12,.087,8.14)
  q=x-7.4
  for z,d,t,m in [(0,22,3,'Ashlar'),(3,16,7,'Ashlar'),(10,16.72,.69,'Bone'),(10.69,13.4,10.4,'Ashlar'),(21.05,14.2,.92,'Ivory'),(21.97,10.1,3.21,'Ashlar'),(25.18,8.75,2.66,'Marl'),(27.84,7.1,1.4,'Bone')]:
   B(m,q,y,h+z+t/2,d,d,t)
  for u,v in ((1,0),(0,1),(0,-1),(-1,0)):
   for i in range(-2,3):
    for a,t,z in ((8.05,5.61,6.53),(5.1,2.88,23.49),(4.4,2.15,26.47)):
     B('Wire',q+u*a-v*i*1.63,y+v*a+u*i*1.63,h+z,.19 if u else .92,.92 if u else .19,t)
   def pt(p,c,d):return(q+u*d-v*p,y+v*d+u*p,h+15.86+c)
   pipe('Wire',pt(0,0,6.69),pt(0,0,6.91),4.44,k=64)
   pipe('Linen',pt(0,0,6.91),pt(0,0,6.95),4.19,k=64)
   for j in range(60):
    a=j*pi/30;r=3.28 if j%5==0 else 3.92
    pipe('Wire',pt(r*cos(a),r*sin(a),6.99),pt(4.1*cos(a),4.1*sin(a),6.99),.145 if j%5==0 else .044,k=5)
   for i,j in [(-2.24,1.63),(1.33,3.24)]:pipe('Wire',pt(0,0,7),pt(i,j,7),.24,.083)
  cyl('Steel',q,y,h+29,7,.135)
 if kind==2:
  for u in np.arange(-w/2+3,w/2,7.6):
   b(pick(['Traffic','Rust','Umber']),1.13,u,4.45,2.56,6.56,.28)
   b('Linen',2.35,u,4.31,.16,6.45,.1)
 flush()
block('Hongkong and Shanghai Bank',-17,-9,84,6,19,0)
block('Customs House',-17,63,54,7,13,1)
block('South Arcade',-15,-91,60,5,15,2)
block('Bund Merchants',-16,-156,52,6,13,3)
block('North Arcade',-16,118,46,5,11,2)
block('Cathay',-17,164,39,10,9,3)
for x,g,side in [(-64,-1,'E'),(-96,1,'W')]:
 for j in range(7):block('Shikumen '+side+str(j),x,-158+j*52,46,random.randrange(3,7),11,pick([2,3,4,5]),g)
print('architecture done',flush=True)
area('20 / Lujiazui • Huangpu')
# Scale the opposite bank and skyline together, preserving angular sizes.
for i in range(52):
 x=uni(475,687);y=uni(-540,790);w=uni(20,54);h=uni(32,118)
 B(pick(['Pewter','Cloud','Grey','Blue','Ocean']),x,y,h/2,w,w,h)
 for z in np.arange(1,h,5.6):B('Pewter',x,y,z,w+.28,w+.28,.53)
 B('Grey',x,y,h+1.82,w*.7,w*.7,3.65)
for x,y in [(365,237)]:
 for i in range(3):
  a=tau*i/3
  pipe('Pearl',(x+51*cos(a),y+51*sin(a),-.3),(x+7*cos(a),y+7*sin(a),55),3.52,k=12)
  cyl('Cloud',x+7*cos(a),y+7*sin(a),0,126,3.28,k=12)
 for z,r in [(40,21),(119,15),(162,6.22)]:
  ball('Garnet',x,y,z,r,k=44)
  for j in range(-4,5):
   a=j*pi/12;t=r*cos(a)
   cyl('Lilac' if abs(j)==1 else 'Pewter',x,y,z+sin(a)*r-.56,.84,t+.29,k=44)
  cyl('Pearl',x,y,z-1.5,2.64,r+1.06,k=48)
 for i in range(5):ball('Pink',x-6,y,68+7.4*i,4.76,3.45,16)
 cyl('Pearl',x,y,119,44,4.4,3.2);cyl('Cloud',x,y,162,52,1.82,.26)
 for z in range(172,211,6):cyl('Rose',x,y,z,2.85,1.88-(z-172)*.034)
# Shanghai Tower, twisting soft triangular cross section
xf=535;yf=-46
def twist(t,a):
 a0=t*1.98;r=(26-11*t)*(1+.092*cos(3*a))
 return xf+r*cos(a+a0),yf+r*sin(a+a0),t*287
for k in range(80):
 for i in range(36):
  f=k/80;t=(k+1)/80;a=i*tau/36;b=(i+1)*tau/36
  face('Pewter' if k%9==0 else 'Blue',twist(f,a),twist(f,b),twist(t,b),twist(t,a))
  if i%3==0:pipe('Cloud',twist(f,a),twist(t,a),.225,k=4)
# Jin Mao's tiered cap
x,y=468,37
for j in range(15):
 z=13.4*j;w=21.15-j*.93
 cyl('Pewter',x,y,z,13.43,w,w-.2,8)
 for u in (0,3,6,9,12):cyl('Cloud',x,y,z+u,.78,w+.38,k=8)
 for i in range(8):
  a=i*pi/4;cyl('Cloud',x+cos(a)*w,y+sin(a)*w,z,13.46,.69,k=5)
cyl('Steel',x,y,201,26,3.13,.4)
# World Financial Center silhouette with open trapezoidal crown
x,y=537,88
for s in (-1,1):
 pts=[(0,-24),(0,24),(188,16),(188,-16)]
 face('Ocean',*[(x+s*12,y+i,j) for j,i in pts])
 face('Ocean',(x+s*12,y-15.8,214),(x+s*12,y+15.8,214),(x+s*12,y+15.8,222),(x+s*12,y-15.8,222))
 for a in (-1,1):
  face('Blue',(x+s*12,y+16*a,188),(x+s*12,y+7*a,188),(x+s*12,y+12*a,214),(x+s*12,y+15.8*a,214))
  pipe('Cloud',(x+s*12,y+a*24,0),(x+s*12,y+a*15.8,222),.54)
 face('Blue',(x+12,y+s*24,0),(x-12,y+s*24,0),(x-12,y+s*15.8,222),(x+12,y+s*15.8,222))
for j in range(90):
 x=uni(-360,-139);y=uni(-480,480);w=uni(16,39);h=uni(23,106)
 B(pick(['Grey','Cloud','Marl','Shale','Pewter']),x,y,h/2,w,w,h)
 for z in np.arange(4,h,5.72):B('Glass',x,y,z,w+.16,w+.16,1.73)
for sign in (1,-1):
 for j in range(17):
  x=uni(-109,17);y=uni(278,467)*sign;w=uni(16,29);h=uni(19,73)
  B(pick(['Grey','Cloud','Marl','Shale','Pewter']),x,y,h/2,w,w,h)
  for z in np.arange(4,h,4):B('Glass',x,y,z,w+.19,w+.19,1.04)
flush()
area('30 / Embankment • fittings')
for y in range(-231,232,3):
 B('Grey',25,y,.51,1.4,3,.85)
 B('Bone',25,y,1.02,1.66,3,.18)
 B('Shale',25,y,1.24,.38,.34,.42)
 B('Wire',25,y,1.52,.09,3,.092)
for y in range(-205,206,8):
 for x in (12.9,18.1):
  B('Shale',x,y,.382,1.72,7.55,.44);B('Grey',x,y,.61,1.79,7.63,.1)
  B('Planter',x,y,.78,1.58,7.42,.49)
  for i in range(14):
   B(pick(['Sage','Hedge','Hedge','Planter']),x+uni(-.47,.47),y+i*.51-3.31,.96,.87,.84,uni(.21,.57),uni(-.3,.3))
 if y%16==3:
  for j in range(5):B('Umber',15.18+j*.103,y,.59,.093,2.34,.051)
  for j in [-.8,.8]:B('Wire',15.37,y+j,.36,.58,.094,.45)
  for j in range(3):B('Umber',15.64,y,.75+j*.137,.062,2.34,.11)
for i in range(87):
 d=(i+.3)*total/87
 for side in (1,-1):
  a,b,c=route(d,side*8.31)
  for j in (-1,1):
   B('Wire',a+j*.82*sin(c),b-j*.82*cos(c),.495,.135,.135,.81,c)
   B('Brass',a+j*.82*sin(c),b-j*.82*cos(c),.796,.146,.146,.052,c)
for side in [-1,1]:
 for i in range(38):
  d=(i+.4)*total/38;x,y,a=route(d,side*8.69)
  lathe('Traffic',x,y,[(.16,.29),(.32,.29),(.36,.24),(1.21,.19),(1.37,.13),(6.98,.086),(7.18,.13),(7.27,.05)],10)
  for z in [.45,1.26,6.72]:cyl('Brass',x,y,z,.086,.22 if z<1 else .154)
  def lp(u,v):return(x+u*cos(a),y+u*sin(a),v)
  for j in (1,-1):
   pipe('Traffic',lp(0,6.33),lp(.79*j,6.88),.06,k=6)
   pipe('Traffic',lp(0,6.87),lp(.98*j,6.87),.064,k=6)
   p,q,_=lp(.92*j,0)
   cyl('Traffic',p,q,6.89,.22,.081,.19)
   ball('Bulb',p,q,7.31,.24,.33)
   cyl('Traffic',p,q,7.52,.16,.24,.047)
  ball('Bulb',x,y,7.63,.28,.43)
  cyl('Traffic',x,y,7.91,.19,.29,.058)
flush()
for t in (0,-80):
 area('31 / Signals '+str(t))
 for i,yy in enumerate((-137,-62,54,139)):
  for g in (1,-1):
   x=t+g*8.47;y=yy+g*3.12;r=0 if g==1 else pi
   cyl('Steel',x,y,.13,6.73,.127,.082)
   cyl('Wire',x,y,.155,.77,.19)
   B('Steel',x-g*3.38,y,6.57,6.81,.136,.13)
   pipe('Steel',(x,y,5.81),(x-g*2.66,y,6.57),.05)
   u=x-g*5.74
   B('Wire',u,y,6.22,1.57,.26,.61)
   for j in (-1,0,1):
    bx=u+g*j*.49
    pipe('Go' if j==1 else 'Slate',(bx,y,6.22),(bx,y-g*.148,6.22),.177,k=12)
    B('Wire',bx,y-g*.23,6.447,.43,.32,.082)
   p=x-g*2.84
   B('Linen',p,y,5.83,3.46,.119,1.34)
   B('RoadBlue',p,y,5.83,3.38,.129,1.27)
   B('Steel',p,y+g*.069,5.83,3.38,.022,1.27)
   for dz in [-.34,.34]:B('Grey',p,y+g*.098,5.83+dz,3.38,.05,.068)
   a,b=[('金陵东路','JINLING E. RD'),('福州路','FUZHOU RD'),('九江路','JIUJIANG RD'),('南京东路','NANJING E. RD')][i]
   label(a,'Paint',p,y-g*.074,6.02,2.4,.553,r)
   label(b,'Paint',p,y-g*.074,5.48,2.53,.193,r)
   B('RoadBlue',x,y,2.94,1.91,.118,.564)
   label('中山东一路' if t==0 else '四川中路','Paint',x,y-g*.07,2.94,1.61,.351,r)
 flush()
# Corner chevrons on both outside arcs
area('32 / Bend markers')
for s in [368,736+pi*R]:
 for j in range(12):
  x,y,a=route(s+(j+.5)*pi*R/12,8.71)
  cyl('Steel',x,y,.148,1.56,.058)
  B('Wire',x,y,1.37,.094,1.14,.93,a)
  def arrow(u,z):return(x-.062*cos(a)-u*sin(a),y-.062*sin(a)+u*cos(a),z)
  for sign in (-1,1):
   face('Stripe',arrow(.42,1.37),arrow(.01,1.37+sign*.39),arrow(-.33,1.37+sign*.39),arrow(.09,1.37))
flush()
area('40 / Platanus • TreeGen')
trees=[]
for i in (1,2,3):
 pair=[]
 for part in ('bark','leaf'):
  name='lane'+str(i)+part
  dat=np.load(art/(name+'.npz'));v=dat['v'];f=dat['t']
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
  uv=mesh.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',dat['uv'][f].astype('f').ravel())
  mesh.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
  mt=mat(name,'869a37',.66,tex=name+'.png');mesh.materials.append(mt);pair.append(mesh)
 trees.append(pair)
def plant(x,y,i,s):
 a=uni(0,tau)
 for mesh in trees[i]:
  o=obj(mesh.name,mesh);o.scale=(s,s,s);o.rotation_euler.z=a;o.location=(x,y,.149)
for side in (1,-1):
 for j in range(83):
  d=total/83*(j+.52);x,y,a=route(d,side*10.06)
  if min([abs(y-z) for z in (-137,-62,54,139)])<5:continue
  if x>-30 and side<0 and -35<y<81 and j%2==0:continue
  if x>0 and (-82<y<-42 or 82<y<119):continue
  i=pick([0,1,1]) if x>-30 else 2
  plant(x,y,i,uni(.438,.64))
  B('Wire',x,y,.163,2.02,2.04,.016,a)
  for k in range(7):
   u=k*.23-.69;B('Slate',x+u*cos(a),y+u*sin(a),.183,.122,1.91,.021,a)
for g in (-1,1):
 for j in range(25):
  x=uni(-123,11);y=g*uni(243,267);plant(x,y,2,uni(.42,.89))
for y in range(-194,202,22):
 if not (-78<y<-20 or 74<y<123):plant(18,y,2,uni(.38,.54))
flush()
area('42 / Harbour')
for k in range(8):
 x=48+k*35;y=230 if k%2 else -210
 B('Cloud',x,y,.26,5,22,1.3);B('Honey',x,y,1.14,4.82,19,.46);B('Pewter',x,y,2.1,4,12,1.56)
for k in range(25):
 x=uni(350,480);y=uni(-650,620);w=uni(24,46);h=uni(8,31)
 B('Pewter',x,y,h/2,w,w,h)
 for z in range(3,int(h),4):B('Blue',x,y,z,w+.2,w+.2,1.7)
for y in (-262,262):
 B('Sage',-40,y,-.15,134,63,.25)
B('Hedge',-40,0,-.22,40,425,.33)
flush()
area('50 / Light')
world=sc.world=bpy.data.worlds.new('Day sky')
world.use_nodes=True;nt=world.node_tree;env=nt.nodes.new('ShaderNodeTexEnvironment')
env.image=bpy.data.images.load(str(root/'game'/'day.hdr'));env.location=(-465,0)
nt.links.new(env.outputs[0],nt.nodes.get('Background').inputs[0]);nt.nodes.get('Background').inputs[1].default_value=1.32
sun=bpy.data.lights.new('Morning','SUN');sun.energy=3.0;sun.angle=.056;sun.color=(1,.88,.73)
o=obj('Morning',sun);o.rotation_euler=Vector((-.76,.43,-.91)).to_track_quat('-Z','Y').to_euler()
print('objects',len(sc.objects),'faces',sum(len(me.polygons) for me in bpy.data.meshes),flush=True)
# Labels have already been converted to mesh geometry.
for typeface in (font,latin):
 if not typeface.users:bpy.data.fonts.remove(typeface)
for image in bpy.data.images:
 if image.source=='FILE' and image.filepath:image.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(art/'Bund.blend'),compress=True)
print('saved Bund',flush=True)
