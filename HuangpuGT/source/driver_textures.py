"""Bake Lian's face, irises, and wavy chestnut highlights into reusable UV maps.
Run blender -b -t 2 -P source/driver_textures.py. No download needed.
The optional recrop mode builds the CC0 underpainting from two MakeHuman files.
See docs/DRIVER.md for attribution, inputs and exact build steps.
"""
import bpy, numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]
paths=D/"tools/driver"
def load(name):
 im=bpy.data.images.load(str(paths/name))
 arr=np.zeros(2048*2048*4,np.float32);im.pixels.foreach_get(arr)
 return arr.reshape(2048,2048,4)[:,:,:3]
import json,gzip,sys
uv=np.array(json.load(gzip.open(D/'source/driver_uv.json.gz','rt'))).reshape(-1,4,2)
if "recrop" in sys.argv:
    a=load('young_eurasian_female_diffuse.png')
    b=load('young_lightskinned_female_diffuse4.png')
    diff=.6*a+.4*b
    diff*=np.array([1.08,1.01,.99])
    # Only retain regions referenced by head UVs
    mask=np.zeros((2048,2048),bool)
    for face in uv*2048:
     x,y=face.min(0).astype(int)-5;u,v=face.max(0).astype(int)+6
     mask[max(0,y):v,max(0,x):u]=1
    diff[~mask]=[.7,.38,.25]
    x,y=np.meshgrid(np.arange(1800,1910),np.arange(925,1058))
    lipmask=np.clip((1-((x-1862)/31)**2-((y-989)/47)**2)*4,0,1)
    diff[y,x]*=1-lipmask[:,:,None]*np.array([-.18,.26,.14])
    np.savez_compressed(D/'source/driver_dermis.npz',index=np.flatnonzero(mask).astype(np.int32),color=diff[mask].astype('float16'))
base=np.load(D/'source/driver_dermis.npz')
diff=np.empty((2048,2048,3))
diff[:]=(.7,.38,.25)
diff.reshape(-1,3)[base['index']]=base['color']
def save(diff,path):
 h,w,_=diff.shape
 im=bpy.data.images.new(path,w,h,alpha=False)
 im.pixels.foreach_set(np.dstack((diff,np.ones((h,w)))).astype('float32').ravel())
 im.filepath_raw=str(D/'source'/path);im.file_format='JPEG';im.save()
# Bake landmark-adjusted frontal and profile projections into the head UV atlas.
ref=bpy.data.images.load(str(D/'art/Lian.png'))
C=np.zeros(1774*887*4,np.float32);ref.pixels.foreach_get(C)
C=C.reshape(887,1774,4)[::-1,:,:3]
verts,faces=json.load(gzip.open(D/'source/driver_head.json.gz','rt'))
co=np.array(verts)[np.array(faces)[:,::-1]]
tri=np.array([[0,1,2],[2,3,0]])
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
def project(p):
 x,y,z=p.T
 ax=abs(x)
 front=smooth((y-82)/24)*smooth((64-ax)/10)*smooth((z+97)/12)*smooth((62-z)/15)
 side=smooth((ax-36)/17)*smooth((y-47)/18)*smooth((z+91)/23)*smooth((58-z)/16)*(1-front)
 # Portions below lids and lip seam remain on the unmodified UV for eye socket depths
 k=np.interp(ax,[0,13,16,28,41,48,61],[0,28,33,59,90,103,123])
 k+=smooth((-z-40)/14)*((ax*1.91)-k)
 u=305-np.sign(x)*k
 v=np.interp(z,[-102,-75,-63,-54,-43,-33,-5,0,4,17,60],[490,443,418,403,376,358,302,290,279,254,170])
 # Arch the brows gently, keep the lip corners registered on the smile.
 v+=smooth((z-8)/7)*smooth((35-z)/10)*(2.4+1.4*smooth((ax-29)/15))
 v-=smooth((-z-44)/10)*smooth((z+78)/11)*smooth((ax-6)/15)*2.2
 profileU=np.clip(621+(143-y)*2.04,710,756)
 profileV=np.clip(287-2.01*z,302,399)
 front*=smooth((61-ax-smooth((-z-33)/44)*22)/9)
 # Stay clear of the hair and jaw silhouettes in the frontal photograph.
 front*=smooth((54-ax-smooth((z-12)/32)*12)/9 + smooth((20-z)/19))
 front*=smooth((43-ax-smooth((-z-48)/31)*16)/10 + smooth((z+44)/14))
 side*=.73
 def pix(a,b):
  return C[np.clip(b.astype(int),0,886),np.clip(a.astype(int),0,1773)]
 reference=pix(u,v)
 cheek=np.exp(-((ax-35)/18)**2-((z+21)/16)**2)
 lips=np.exp(-((ax/19.4)**6)-((z+63)/9.5)**4)
 liner=np.exp(-((ax-29)/17)**4-((z+2.9)/8)**2)
 brow=np.exp(-((ax-31)/20)**4-((z-18)/4)**2)
 reference=reference*(1+cheek[:,None]*[.062,-.015,.025]+lips[:,None]*[.10,-.053,.002]-brow[:,None]*.095)
 reference+=liner[:,None]*[.022,.009,.004]
 return reference,front,pix(profileU,profileV),side
uvw=uv[:,tri].reshape(-1,3,2)*2048
xyz=co[:,tri].reshape(-1,3,3)
cache=[]
for a,b in zip(uvw,xyz):
 if b[:,1].max()<47 and b[:,2].min()>-104:continue
 lo=np.floor(a.min(0)).astype(int);hi=np.ceil(a.max(0)).astype(int)
 x,y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1))
 m=np.column_stack((x.ravel()+.5,y.ravel()+.5))
 mat=np.array([a[1]-a[0],a[2]-a[0]])
 if abs(np.linalg.det(mat))<1e-8:continue
 t=(m-a[0])@np.linalg.inv(mat)
 weights=np.column_stack([1-t.sum(1),t])
 ok=weights.min(1)>=-.008
 cache.append(np.column_stack([m[ok],weights[ok]@b]))
allv=np.concatenate(cache)
xx,yy=allv[:,:2].astype(int).T
col,w,prof,q=project(allv[:,2:])
w=w[:,None]*.95;q=q[:,None]*.8
diff[yy,xx]=diff[yy,xx]*(1-w-q)+col*w+prof*q
# Match the skin in the shadow beneath the jaw to the neck material.
ax=np.abs(allv[:,2]);zz=allv[:,4]
fade=(smooth((ax-28)/19)*smooth((-zz-40)/23)*smooth((zz+95)/11)*smooth((allv[:,3]-47)/23)*.42)[:,None]
diff[yy,xx]=diff[yy,xx]*(1-fade)+np.array([.855,.614,.491])*fade
neck=smooth((-allv[:,4]-99)/18)[:,None]
diff[yy,xx]=diff[yy,xx]*(1-neck)+np.array([.904,.704,.589])*neck
save(diff,'driver_skin.jpg')
# Sample the iris from the high resolution portrait and remove the eyelid from
# the top sector by reflecting across the horizontal pupil axis.
x,y=np.meshgrid(np.linspace(-12,12,96),np.linspace(-12,12,96))
r=np.hypot(x,y)
def bilerp(image,x,y):
 i=np.floor(x).astype(int)
 j=np.floor(y).astype(int)
 dx=(x-i)[...,None];dy=(y-j)[...,None]
 return (1-dy)*(image[j,i]*(1-dx)+image[j,i+1]*dx)+dy*(image[j+1,i]*(1-dx)+image[j+1,i+1]*dx)
iris=bilerp(C,364.35+x,289.55-y)
rim=np.clip(1-(r-10.2)/2,0.18,1)
save(iris*rim[:,:,None],'driver_iris.jpg')
rng=np.random.default_rng(8540)
def hairtexture():
 w,h=1024,256
 x,y=np.meshgrid(np.arange(w),np.arange(h))
 noise=np.zeros((h,w))
 for n,strength in [(1024,.22),(512,.22),(256,.15),(112,.15),(38,.18),(13,.27),(6,.1)]:
  values=rng.normal(size=n)
  xx=x+(np.sin(y/43+x/91)*3+np.sin(y/87+x/46)*1.5+np.sin(y/17+x/104)*.55)
  noise+=strength*np.interp(xx*n/w,np.arange(n),values,period=n)
 # Reference hair from the profile. Sample four overlapping strips of the
 # swept-back lengths. Crossfade joins, keeping natural highlight variation.
 u=np.arange(w)*4/w
 v=np.linspace(0,1,h)[:,None]
 color=np.zeros((h,w,3))
 for k in range(-1,5):
  t=u-k
  weight=np.maximum(0,1-abs(t))
  cx=941+3*k+13*np.sin(v*4.8+.32*k)
  cy=239+v*277+21*np.sin(k*1.05)
  color+=bilerp(C,np.clip(cx+(t[None,:])*43,900,980),cy+np.zeros((1,w)))*weight[None,:,None]
 return (.74*color+.26*np.array([.31,.178,.107]))*np.exp(noise[:,:,None]*.65)
save(hairtexture(),'driver_chestnut.jpg')
