"""The Bund, No. 12. Build with blender -b -t 2 -P source/hsbc.py [-- render].
Metres, +X towards the river. All granite and weathered metal are synthesized here.
"""
from math import *
import bpy, numpy as np, random, sys, zlib, struct
from mathutils import Vector
from collections import defaultdict
from pathlib import Path
root=Path(__file__).resolve().parents[1]
tmp=root/'review/hsbc'
tmp.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
rng=np.random.default_rng(1923)
random.seed(1923)
mats={};tiles={}
def png(file,arr):
    def block(h,x):
        return struct.pack('>I',len(x))+h+x+struct.pack('>I',zlib.crc32(h+x))
    a=np.clip(arr,0,255).astype('u1')
    file.write_bytes(b'\x89PNG\r\n\x1a\n'+block(b'IHDR',struct.pack('>2I5B',a.shape[1],a.shape[0],8,2,0,0,0))+block(b'IDAT',zlib.compress(b''.join(b'\0'+r.tobytes() for r in a)))+block(b'IEND',b''))
N=1024
def noise(nx,ny=None):
    ny=ny or nx
    x,y=np.meshgrid(np.arange(N)*nx/N,np.arange(N)*ny/N)
    u,v=x.astype(int),y.astype(int)
    x-=u;y-=v
    x=x*x*(3-2*x);y=y*y*(3-2*y)
    a=rng.normal(size=(ny,nx))
    return (a[v,u]*(1-x)+a[v,(u+1)%nx]*x)*(1-y)+(a[(v+1)%ny,u]*(1-x)+a[(v+1)%ny,(u+1)%nx]*x)*y
grain=noise(520)*11+noise(N)*13+noise(190)*5
rock=grain+noise(50)*6+noise(14)*8+noise(4)*6+noise(115,7)*4.8-noise(310)**4*1.8
copper=noise(8)*12+noise(39)*9+noise(117,6)*10+grain*.5
def material(name,col,r=.68,m=0,pattern=None,size=4):
    mat=mats[name]=bpy.data.materials.new('HSBC_'+name);mat.use_nodes=True
    tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF')
    rgb=np.array(list(bytes.fromhex(col)))
    base=tuple(((rgb/255+.055)/1.055)**2.4)+(1,)
    mat.diffuse_color=base;bs.inputs['Base Color'].default_value=base
    bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=m
    if name=='Lamp':
        bs.inputs['Emission Color'].default_value=base;bs.inputs['Emission Strength'].default_value=1.3
    if pattern is None:return
    tiles[name]=size
    file=tmp/(name+'.png')
    png(file,rgb+pattern[:,:,None])
    tx=tree.nodes.new('ShaderNodeTexImage');tx.location=(-540,360)
    tx.image=bpy.data.images.load(str(file));tx.image.pack()
    tree.links.new(tx.outputs[0],bs.inputs['Base Color'])
    if name in ('Granite','Ashlar'):
        file=tmp/'Bush hammered.png'
        if name=='Granite':
            y,x=np.gradient(grain)
            png(file,np.dstack((128-x*2.36,128+y*2.36,255-(x*x+y*y)/65)))
        nt=tree.nodes.new('ShaderNodeTexImage');nt.location=(-650,-40)
        nt.image=bpy.data.images.load(str(file),check_existing=True);nt.image.colorspace_settings.name='Non-Color';nt.image.pack()
        nm=tree.nodes.new('ShaderNodeNormalMap');nm.location=(-320,-50)
        tree.links.new(nt.outputs[0],nm.inputs['Color']);tree.links.new(nm.outputs[0],bs.inputs['Normal'])
material('Granite','c7b49f',pattern=rock)
material('Ashlar','b4a08d',pattern=rock*1.15)
material('Trim','d9cab9',pattern=rock*.65,size=3)
material('Copper','9aacac',.53,.33,copper,6)
for key,col in dict(Mortar='867463',Plinth='998976',Carving='d2c1a9',Shade='191714').items():material(key,col)
for key,col,r,m in [('Glass','425367',.21,.34),('GlassBlue','51677e',.19,.41),('GlassDark','303f50',.24,.39),('Seam','79684d',.47,.48),('Bronze','514438',.38,.62),('Brass','b38c54',.34,.71),('Iron','242424',.42,.38),('Lamp','fff3d6',.32,0)]:material(key,col,r,m)

group='Masonry'
batch=defaultdict(lambda:([],[]))
def frame(angle=0,x=0,y=0):
    global C,S,X,Y
    C,S=cos(angle),sin(angle);X,Y=x-17,y-9
frame()
def emit(m,v,f):
    a,b=batch[group,m];k=len(a)
    a.extend((X+C*x-S*y,Y+S*x+C*y,z) for x,y,z in v)
    b.extend(tuple(k+j for j in face) for face in f)
def connect(n,count,cap=True):
    f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(count-1) for j in range(n)]
    if cap:f.extend([tuple(reversed(range(n))),tuple(range(n*(count-1),n*count))])
    return f
boxfaces=connect(4,2)
def box(m,x,y,z,d,w,h):
    emit(m,[(x+i*d/2,y+j*w/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],boxfaces)
def front(m,x,y,z,d,w,h):
    box(m,x-d/2,y,z,d,w,h)
def slab(m,x,y,z,d,w,h,b=.045):
    # Four cut edges around a pitched stone face.
    emit(m,[(x+t,y+i*(w/2-c),z+j*(h/2-c)) for t,c in [(-d,0),(-b,0),(0,b)] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],connect(4,3))
def poly(m,x,d,points):
    if sum(i*l-j*k for (i,j),(k,l) in zip(points,points[1:]+points[:1]))<0:points=points[::-1]
    emit(m,[(t,y,z) for t in (x-d,x) for y,z in points],connect(len(points),2))
def rod(m,p,q,r,n=6,end=None):
    p,q=Vector(p),Vector(q);u=(q-p).normalized()
    v=u.orthogonal().normalized();w=u.cross(v)
    emit(m,[tuple(o+t*(cos(i*tau/n)*v+sin(i*tau/n)*w)) for o,t in [(p,r),(q,end if end is not None else r)] for i in range(n)],connect(n,2))
def turn(m,x,y,z,profile,n=16,offset=0):
    emit(m,[(x+r*cos(i*tau/n+offset),y+r*sin(i*tau/n+offset),z+h) for h,r in profile for i in range(n)],connect(n,len(profile)))
def ball(m,x,y,z,r,h=None,n=8):
    turn(m,x,y,z,[((h or r)*sin(i*pi/6),max(.005,r*cos(i*pi/6))) for i in range(-3,4)],n)
def band(x,y,w,rows):
    for z,h,d,m in rows:front(m,x+d,y,z,d+.48,w+d*1.5,h)
def ring(m,x,y,z,r,t,d=.08,a=0,b=pi,n=24):
    for i in range(n):
        aa=a+(b-a)*i/n;bb=a+(b-a)*(i+1)/n
        poly(m,x,d,[(y+v*cos(l),z+v*sin(l)) for l,v in [(aa,r),(aa,r+t),(bb,r+t),(bb,r)]])
def run(m,x,y,z,w,spacing,d,b,h):
    count=round(w/spacing)
    for i in range(count):
        front(m,x,y+w*((i+.5)/count-.5),z,d,b,h)
def ashlar(x,left,right,bottom,top,pitch=1,width=2.1,deep=False,holes=()):
    rows=round((top-bottom)/pitch);dy=(top-bottom)/rows
    for j in range(rows):
        z=bottom+(j+.5)*dy
        a=left;u=a+width*(.5 if j%2 else 1)
        while a<right-.01:
            b=right if right-u<.43 else u
            parts=[(a,b)]
            for y,w,z0,z1 in holes:
                if z+dy/2<=z0+.001 or z-dy/2>=z1-.001:continue
                out=[]
                for l,r in parts:
                    out.extend([(l,min(r,y-w/2)),(max(l,y+w/2),r)])
                parts=[(l,r) for l,r in out if r-l>.06]
            for l,r in parts:
                gap=.042 if deep else .033
                m=random.choice(['Granite']*6+['Ashlar'])
                f=x+random.uniform(-.016,.013)
                if deep and r-l>.22:slab(m,f,(l+r)/2,z,.39,r-l-gap,dy-gap,.088)
                else:front(m,f,(l+r)/2,z,.32,r-l-gap,dy-gap)
            a=b;u+=width
def window(x,y,b,t,w,style='normal'):
    z=(b+t)/2;h=t-b
    front('Shade',x-.16,y,z,.25,w+.21,h+.17)
    front(random.choice(['Glass','Glass','GlassBlue','GlassDark']),x-.138,y,z,.052,w-.05,h-.05)
    for s in (-1,1):
        front('Iron',x-.035,y+s*(w/2-.046),z,.14,.1,h)
        front('Iron',x-.035,y,z+s*(h/2-.05),.14,w,.11)
        front('Granite',x+.03,y+s*(w/2+.091),z,.4,.18,h+.16)
    for i in range(1,4):
        front('Iron',x-.055,y+w*(i/4-.5),z,.088,.088 if i==2 else .045,h)
    for i in range(1,6 if h>=4 else 4):
        front('Iron',x-.047,y,b+h*i/(6 if h>=4 else 4),.09,w,.13 if i==(3 if h>=4 else 2) else .036)
    front('Bronze',x-.028,y,z+.065,.07,w,.037)
    front('Trim',x+.23,y,b-.1,.56,w+.72,.21)
    front('Ashlar',x+.09,y,b-.24,.41,w+.35,.1)
    if style=='small':return
    slab('Granite',x-.016,y,b-.52,.312,w+.16,.831)
    for s in (-1,1):
        front('Carving',x+.101,y+s*(w/2+.136),z,.31,.117,h+.132)
        front('Trim',x+.13,y+s*(w/2+.222),z,.27,.066,h+.17)
    front('Ashlar',x+.187,y,t+.575,.494,w+.691,.084)
    for s in (-1,1):front('Carving',x+.13,y+s*(w/2-.01),b-.36,.36,.24,.31)
    slab('Granite',x+.12,y,t+.29,.45,w+.56,.57)
    front('Trim',x+.175,y,t+.039,.48,w+.66,.085)
    if style=='pediment':
        for s in (-1,1):
            for i in range(3):front('Trim',x+.45-i*.105,y+s*(w/2+.29),t-.17-i*.27,.5-i*.1,.32,.24)
            rod('Trim',(x+.27,y,t+.95),(x+.27,y+s*(w/2+.74),t+.42),.115,8)
            rod('Ashlar',(x+.15,y,t+.75),(x+.15,y+s*(w/2+.66),t+.26),.112,8)
        poly('Granite',x+.16,.41,[(y-w/2-.5,t+.4),(y+w/2+.5,t+.4),(y,t+.94)])
        front('Trim',x+.58,y,t+.35,.81,w+1.31,.16)
def arcade(x,y,r,door=False):
    b=1.38 if door else 3.07
    z=8.13 if door else 8.28
    w=2*r
    # Sunken opening, radiating voussoirs and archivolt.
    front('Shade',x-.18,y,(b+z)/2,.24,w+.1,z-b+.08)
    poly('Shade',x-.18,.24,[(y+r*cos(i*pi/32),z+r*sin(i*pi/32)) for i in range(33)])
    for s in (-1,1):
        front('Ashlar',x-.031,y+s*(r+.064),(z+b)/2,.39,.15,z-b)
        front('Bronze',x-.129,y+s*(r-.08),(z+b)/2,.1,.17,z-b)
    ring('Ashlar',x-.02,y,z,r-.02,.19,.385)
    ring('Bronze',x-.107,y,z,r-.155,.132)
    n=13 if door else 9
    for i in range(n):
        a=i*pi/n+.009;b1=(i+1)*pi/n-.009
        rad=r+.157
        top=r+(1.51 if door else 1.34)
        def edge(t):
            return min(top/max(.01,sin(t)), (r+(.86 if door else .718))/max(.01,abs(cos(t))))
        poly('Granite' if i%3 else 'Ashlar',x+.052,.44,[(y+u*cos(v),z+u*sin(v)) for v,u in [(a,rad),(a,edge(a)),(b1,edge(b1)),(b1,rad)]])
    if door:
        ring('Trim',x+.078,y,z,r+.08,.15,.27)
        poly('Trim',x+.19,.44,[(y-.39,z+r+.1),(y+.39,z+r+.1),(y+.65,z+r+1.69),(y-.65,z+r+1.69)])
        crest(x+.21,y,z+r+.93,.41)
    else:
        front('GlassDark',x-.166,y,(z+b)/2,.08,w-.28,z-b-.03)
        front('Trim',x+.24,y,b-.13,.63,w+.46,.245)
        for i in (-1,0,1):front('Iron',x-.06,y+i*r*.46,(z+b)/2,.12,.078,z-b)
        for i in range(1,6):front('Iron',x-.066,y,b+(z-b)*i/6,.12,w-.18,.084 if i==3 else .047)
    front('Bronze',x-.032,y,z-.045,.21,w,.17)
    for i in range(1,12):
        t=i*pi/12;rod('Bronze',(x-.078,y,z),(x-.078,y+(r-.13)*cos(t),z+(r-.13)*sin(t)),.032)
    for k in (.38,.69):ring('Bronze',x-.057,y,z,r*k,.049,.069,n=18)
    if not door:return
    # Bronze double doors with inset cast grilles.
    for s in (-1,1):
        for h in (1.39,2.23):
            rod('Brass',(x-.145,y+s*.225,b+h),(x+.084,y+s*.225,b+h),.048,8)
    for i in range(4):front('Bronze',x-.062,y,z-.18-i*.15,.161,w-.16,.087)
    for i in range(5):front('Bronze',x-.043,y+(i-2)*(r-.2)/2,(b+z-.68)/2,.14,.15,z-b-.65)
    for i in range(4):
        u=y+(i-1.5)*(r-.2)/2
        slab('Bronze',x-.07,u,b+.84,.15,.92,1.45)
        slab('Iron',x-.04,u,b+.84,.15,.66,1.16)
        for j in range(8):
            h=b+.35+j*.715
            for s in (-1,1):
                rod('Bronze',(x-.009,u,h),(x-.009,u+s*.305,h+.357),.034,4)
                rod('Bronze',(x-.009,u+s*.305,h+.357),(x-.009,u,h+.715),.034,4)
            if j%2==0:ball('Brass',x,u,h,.06,n=6)
            for side in (-1,1):
                rod('Bronze',(x-.024,u+side*.305,h+.357),(x-.024,u+side*.06,h+.357),.025,5)
                ball('Bronze',x-.024,u+side*.096,h+.357,.066,.115,6)
        for s in (-1,1):front('Bronze',x-.031,u+s*.317,b+3.83,.137,.05,4.26)
    for s in (-1,1):rod('Brass',(x+.081,y+s*.225,b+1.34),(x+.081,y+s*.225,b+2.28),.06)
def crest(x,y,z,r):
    for k,m in [(1.16,'Carving'),(.93,'Ashlar'),(.82,'Trim')]:
        poly(m,x+(1.18-k)*.35*r,.42*r,[(y+k*r*u,z+k*r*v) for u,v in [(-.82,.8),(0,1),(.82,.8),(.75,-.24),(.57,-.65),(0,-1),(-.57,-.65),(-.75,-.24)]])
    for s in (-1,1):
        for i in range(9):
            t=-1.34+i*.326
            u=y+s*r*1.13*cos(t);v=z+r*1.25*sin(t)
            ball('Carving',x+.134*r,u,v,.139*r,.244*r,6)
            for sign in (-1,1):
                w=t+.25*sign
                rod('Trim',(x+.183*r,u,v),(x+.24*r,y+s*r*(1.13+.165*sign)*cos(w),z+r*(1.25+.165*sign)*sin(w)),.104*r,5,.014*r)
    ball('Carving',x+.21*r,y,z+1.19*r,.34*r,.44*r,8)
def cornice(x,y,w,z):
    band(x,y,w,[(z-.86,.18,.17,'Trim'),(z-.52,.53,.06,'Granite'),(z-.21,.11,.23,'Carving'),(z,.33,.38,'Trim'),(z+.34,.36,.13,'Granite'),(z+1.19,1.42,.05,'Granite'),(z+1.97,.16,.32,'Ashlar'),(z+2.48,.35,1.06,'Trim'),(z+2.71,.11,1.14,'Carving'),(z+2.83,.14,.95,'Granite')])
    run('Trim',x+.87,y,z+2.16,w,1.24,.9,.55,.32)
    run('Ashlar',x+.19,y,z+1.2,w,3,.31,.67,1.4)
    for i in range(round(w/3)-1):
        u=y+w*((i+1)/round(w/3)-.5)
        slab('Granite',x+.122,u,z+1.199,.215,w/round(w/3)-.793,1.325)
        if i%2==1:
            rod('Carving',(x+.13,u,z+1.18),(x+.19,u,z+1.18),.19,8)
            ball('Trim',x+.203,u,z+1.18,.118)
    for offset in (-.22,0,.22):run('Trim',x+.275,y+offset,z+1.22,w,3,.22,.1,1.35)
def rail(x,y,w,z):
    front('Trim',x+.28,y,z+1.37,.55,w,.18)
    count=round(w/.56)
    for i in range(count):
        turn('Granite',x,y+w*((i+.5)/count-.5),z,[(0,.19),(.21,.19),(.29,.11),(.46,.19),(.62,.165),(1.06,.082),(1.19,.184),(1.32,.174)],8)
def pedestal(x,y,z,w,h):
    slab('Granite',x,y,z+h/2,1.45,w,h,.065)
    band(x,y,w,[(z+.16,.32,.16,'Ashlar'),(z+.37,.11,.105,'Trim'),(z+h-.23,.145,.095,'Carving'),(z+h-.08,.16,.21,'Trim')])
def column(y):
    x=1.25
    pedestal(2.62,y,13,2.53 if abs(y)>14 else 2.78,1.48)
    box('Granite',.34,y,13.72,1.78,2.53 if abs(y)>14 else 2.78,1.41)
    turn('Trim',x,y,14.48,[(0,1.32),(.14,1.32),(.23,1.24),(.29,1.11),(.39,1.08),(.42,1.19),(.54,1.21),(.66,1.07),(.72,1.05)],32)
    # Slight entasis, flutes cut shallowly into eight drums.
    n=72
    for j in range(8):
        vs=[]
        for q,c in [(0,-.021),(.014,0),(.986,0),(1,-.021)]:
            t=(j+q)/8
            for k in range(n):
                a=k*tau/n;r=1.042-.172*t+.051*sin(t*pi)+c-(.024 if k%3==1 else 0)
                vs.append((x+r*cos(a),y+r*sin(a),15.2+t*14.46))
        emit('Trim',vs,connect(n,4,False))
    turn('Carving',x,y,29.66,[(0,.899),(.073,1),(.21,1.02),(.29,.91),(.47,.881),(1.31,1.05),(1.94,1.21),(2.09,1.39),(2.21,1.37)],32)
    for tier in (0,1):
        for j in range(12):
            a=(j+tier*.5)*tau/12
            frame(a,x,y)
            z=29.92+tier*.662
            vs=[]
            for h,r,w in [(0,.92,.099),(.31,1.034,.218),(.61,1.135,.247),(.8,1.274,.158),(.67,1.371,.02)]:
                for u in (-1,0,1):vs.append((r+.091*(1-abs(u)),w*u,z+h))
            emit('Trim',vs,[(i,i+1,i+4,i+3) for i in range(12) if i%3<2])
            rod('Carving',(1.073,0,z+.16),(1.274,0,z+.74),.044,5)
            for sign in (-1,1):
                for h,r,w in [(.29,1.131,.245),(.473,1.214,.266),(.61,1.279,.208)]:
                    rod('Carving',(r-.078,0,z+h-.14),(r,sign*w,z+h+.028),.079,5,.015)
            if tier:ball('Trim',1.32,0,z+.71,.118,.178,6)
    for j in range(4):
        frame(j*pi/2,x,y)
        for s in (-1,1):
            rod('Trim',(1,s*.45,30.79),(1.22,s*1.12,31.54),.117,7,.174)
            rod('Carving',(1,s*1.1,31.54),(1.39,s*1.1,31.54),.296,12)
            rod('Ashlar',(1.39,s*1.1,31.54),(1.415,s*1.1,31.54),.19,12)
            ball('Trim',1.423,s*1.1,31.54,.091)
            pts=[]
            for i in range(15):
                a=-pi/2+i*.527;r=.274-.015*i
                pts.append((1.43,s*(1.1+r*cos(a)),31.54+r*sin(a)))
            for p,q in zip(pts,pts[1:]):rod('Trim',p,q,.035,5)
        ball('Trim',1.35,0,31.8,.194)
    frame()
    for z,w in [(31.94,2.69),(32.092,2.875),(32.221,3.01)]:box('Trim',x,y,z,w,w,.151)
front('Mortar',-.36,0,18.07,27.1,83.4,36.13)
front('Granite',-.35,0,11.4,26.2,83.45,21)
# street level
def base(x,y,w,centres,door):
    r=2.43 if door else 1.21
    b=1.38 if door else 3.07
    top=12.24 if door else 11.87
    front('Mortar',x-.327,y,top/2,4,w,top)
    ashlar(x,y-w/2,y+w/2,b,top,.85,2.36,True,[(u,2*r,b,11.1 if door else 10.86) for u in centres])
    for u in centres:arcade(x,u,r,door)
    ashlar(x+.04,y-w/2,y+w/2,.12,b,1.24,3.27,True)
    band(x,y,w,[(.61,.95,.18,'Plinth'),(1.17,.17,.145,'Trim'),(top+.114,.21,.176,'Ashlar'),(top+.388,.34,.53,'Trim'),(top+.61,.127,.45,'Granite')])
def upstairs(x,y,w,centres,ped=False,attic=True):
    holes=[(u,2.16,b,t) for u in centres for b,t in [(13.94,20.01),(23.18,27.79),(32.87,35.3)]]
    front('Mortar',x-.347,y,24.58,1.12,w,24.46)
    ashlar(x,y-w/2,y+w/2,12.45,36.73,1,2.12,False,holes)
    for u in centres:
        window(x,u,13.94,20.01,2.16,'pediment' if ped else 'normal')
        window(x,u,23.18,27.79,2.16)
        if attic:window(x,u,32.87,35.3,2.04,'small')
        else:front('Granite',x,u,34.04,.35,2.22,2.68)
        slab('Ashlar',x+.023,u,21.77,.28,1.78,.992)
        slab('Granite',x+.064,u,21.77,.25,1.52,.773)
    cornice(x-.06 if w>36 else x,y,w,28.99)
    band(x,y,w,[(36.11,.18,.24,'Trim'),(36.47,.54,.095,'Granite'),(36.8,.17,.39,'Trim')])
def pilaster(x,y,w):
    pedestal(x,y,12.57,w,1.4)
    for i in range(13):front('Granite',x,y,14.465+i*1.024,.57,w-.18,1.011)
    for z,h,d in [(27.36,.19,.08),(27.57,.18,.12),(27.89,.38,.06),(28.18,.16,.19),(28.36,.17,.25)]:front('Trim',x+d,y,z,.56,w+d,h)
    run('Carving',x+.17,y,27.89,w-.09,.31,.17,.145,.37)
for s in (-1,1):
    for u,w,x,centres in [(25.49,12.48,0,[s*v for v in (21.57,25.49,29.41)]),(36.865,10.27,.51,[s*36.865])]:
        base(x,s*u,w,centres,False)
        upstairs(x,s*u,w,centres,x>0,x==0)
    for a in (33.67,40.06):pilaster(.96,s*a,1.91)
    pilaster(.21,s*31.22,.73)
    crest(.84,s*36.865,34.03,1.11)
    for a in (32.28,41.45):pedestal(.755,s*a,31.89,.98,4.52)
    pedestal(.88,s*36.865,36.77,9.52,1.99)
    for a in (33.36,40.37):slab('Trim',1.06,s*a,37.79,.31,1.41,1.03)
    slab('Carving',1.07,s*36.865,37.79,.31,4.75,1.09)
    crest(1.09,s*36.865,38.62,.43)
    rail(-.04,s*25.42,12.1,36.83)
    for a in (21.57,25.49,29.41):pedestal(.47,s*a,36.82,1.01,1.51)
    frame(s*pi/2,-13.3,s*41.53)
    for j in (-1,0,1):
        u=8.96*j
        base(.31,u,8.96,[u-2.28,u+2.28],False)
        upstairs(.31,u,8.96,[u-2.28,u+2.28])
        pilaster(.61,u+4.07,.82)
    frame()
group='Portico'
upstairs(0,0,38.5,[-12,-6,0,6,12])
base(2.61,0,38.91,[-7.57,0,7.57],True)
for i in range(7):front('Granite' if i%2 else 'Trim',2.98+i*.38,0,1.29-i*.175,2.68,24.69+i*.34,.178)
for s in (-1,1):
    for y in [3.045,9.135,15.225,18.12]:column(s*y)
    pedestal(3.145,s*16.32,1.31,1.28,4.36)
    slab('Bronze',3.234,s*16.32,3.47,.26,1.09,4.01)
    slab('Iron',3.292,s*16.32,3.47,.26,.78,3.78)
    crest(3.06,s*16.32,6.59,.79)
    pedestal(4.794,s*13.537,.15,1.78,1.62)
    turn('Iron',4.03,s*13.537,1.77,[(0,.66),(.19,.66),(.26,.43),(.71,.32),(.85,.41),(1,.31),(1.31,.19),(3.87,.14),(4.03,.34),(4.17,.44),(4.28,.26)],12)
    ball('Lamp',4.03,s*13.537,6.52,.45,.51,12)
    ball('Bronze',4.03,s*13.537,7.07,.12)
for i in range(-2,3):rail(1.84,i*6.09,3.58,13.26)
front('Granite',2.31,0,13.17,2.69,38.86,.43)
crest(3.086,0,13.969,1.129)
front('Granite',2.53,0,34.045,4.1,38.72,3.65)
cornice(2.62,0,38.79,33.06)
for i in range(-2,3):
    for j in range(3):slab('Ashlar',2.32-j*.78,6.09*i,32.185,.61,4.37,.18)
front('Granite',3.11,0,36.35,3.59,38.82,.91)
rail(2.75,0,38.91,36.76)
for s in (-1,1):
    for a in (5.976,11.987):
        pedestal(3.13,s*a,36.79,5.61,1.62)
        slab('Carving',3.23,s*a,37.6,.221,4.45,.923)
    for a in (15.43,18.91):
        pedestal(3.36,s*a,36.74,1.81,2.59)
        ball('Carving',2.71,s*a,39.7,.48,.57)
        ball('Trim',2.71,s*a,40.29,.19)
group='Rotunda'
cx=-16.21
front('Granite',-.94,0,36.27,26.52,83.18,.82)
turn('Mortar',cx,0,34.9,[(0,17.45),(9.3,17.45)],16,pi/16)
for z,r,h,m in [(36.57,18,.24,'Trim'),(37.42,17.89,1.48,'Granite'),(38.23,18.16,.23,'Trim'),(42.18,17.92,.32,'Carving'),(42.43,18,.16,'Trim'),(42.77,18.13,.43,'Granite'),(43.21,18.55,.24,'Trim'),(43.39,18.47,.13,'Ashlar'),(44.13,18.07,1.38,'Granite'),(44.88,18.24,.17,'Trim')]:
    turn(m,cx,0,z-h/2,[(0,r),(h,r)],16,pi/16)
for j in range(16):
    frame(j*tau/16,cx,0)
    for u in (-1.91,0,1.91):window(17.53,u,38.39,41.92,1.65,'small')
    for s in (-1,1):
        for i in range(4):front('Granite',17.68,s*3.12,38.761+i*.92,.69,.784,.901)
        crest(17.68,s*3.13,41.692,.238)
    run('Trim',18.074,0,43.019,6.98,.71,.59,.285,.17)
    for u in (-2.36,0,2.36):
        slab('Ashlar',17.89,u,44.15,.42,2.27,.86)
        slab('Granite',17.955,u,44.15,.33,1.995,.655)
    if j%2==0:
        for s in (-1,1):pedestal(18.225,s*3.15,43.51,1.04,1.57)
    else:
        pedestal(18.46,0,38.28,2.08,4.41)
        crest(18.5,0,40.396,.519)
        pedestal(18.8,0,42.67,2.63,.78)
        pedestal(18.26,0,43.39,1.76,1.53)
        turn('Carving',17.675,0,44.9,[(0,.81),(.3,.71),(.42,.47),(.64,.61),(1.12,.72),(1.34,.61),(1.41,.73),(1.51,.73),(1.6,.52),(1.86,.12)],12)
        ball('Trim',17.675,0,46.897,.203)
        crest(18.236,0,45.925,.53)
frame()
def dome(z,r,h,stop,count):
    profile=[(h*sin(t),r*cos(t)) for t in np.linspace(0,stop,19)]
    turn('Copper',cx,0,z,profile,count*4)
    for n in range(count):
        a=tau*n/count
        for (b,u),(t,v) in zip(profile,profile[1:]):
            rod('Seam' if n%2 else 'Carving',(cx+u*cos(a),u*sin(a),z+b),(cx+v*cos(a),v*sin(a),z+t),.076 if r>4 else .05,5)
    for i in range(2,18,2):
        b,u=profile[i]
        turn('Seam',cx,0,z+b,[(-.024,u+.084),(.022,u+.058)],count*4)
dome(43.91,17.74,9.71,1.424,32)
turn('Iron',cx,0,53.405,[(0,2.36),(2.452,2.36)],8,pi/8)
for j in range(8):
    frame(j*tau/8,cx,0)
    window(2.38,0,53.71,55.22,1.44,'small')
    pedestal(2.51,.956,53.48,.381,2.07)
frame()
turn('Carving',cx,0,55.37,[(0,2.52),(.17,2.82),(.39,2.82),(.495,2.37)],8,pi/8)
dome(55.828,2.308,1.303,1.444,12)
turn('Brass',cx,0,56.97,[(0,.32),(.28,.43),(.37,.54),(.54,.45),(.69,.23),(.89,.14),(4.64,.079)],16)
ball('Brass',cx,0,61.77,.31,.32,16)
rod('Seam',(cx,0,62),(cx,0,63.096),.06,8,.012)

# Boxwood in cut stone troughs at the flanking entrance windows.
group='Forecourt'
N=512
material('Hedge','455022',pattern=noise(18)*10+noise(88)*15+noise(255)*13,size=3.18)
material('Leaf','7b842c')
for s in (-1,1):
    y=s*26.18
    box('Plinth',1.84,y,.295,1.86,12.88,.3)
    box('Ashlar',1.84,y,.639,1.74,12.652,.46)
    box('Trim',1.84,y,.902,1.86,12.81,.115)
    for i in range(8):
        slab('Granite',2.762,y+(i-3.5)*1.573,.627,.176,1.547,.458,.028)
        box('Hedge',1.86,y+(i-3.5)*1.516,1.468,1.328,1.502,1.068)
    for i in range(4380):
        u=random.uniform(-6.06,6.06)
        if i<2220:
            x=2.552+random.uniform(-.057,.068)
            z=random.uniform(1.001,1.983)
        else:
            x=random.uniform(1.19,2.532)
            z=2.018+random.uniform(-.032,.044)
        a=random.uniform(-pi,pi)
        dx=.053*cos(a);dy=.053*sin(a)
        dz=random.uniform(.063,.162)
        emit('Hedge' if random.random()>.186 else 'Leaf',[(x,y+u,z-.051),(x-dx,y+u-dy,z+.016),(x+.062,y+u+dy,z+dz),(x+dx,y+u+dy,z+.028)],[(0,1,2),(0,2,3)])

for (collection,m),(v,f) in batch.items():
    me=bpy.data.meshes.new(collection+' / '+m)
    me.from_pydata(v,[],f);me.materials.append(mats[m]);me.update()
    if m in tiles:
        uv=me.uv_layers.new(name='UVMap')
        vi=np.empty(len(me.loops),dtype=np.int32);me.loops.foreach_get('vertex_index',vi)
        normal=np.empty(3*len(f),np.float32);me.polygons.foreach_get('normal',normal)
        idx=np.abs(normal.reshape(-1,3)).argmax(axis=1).repeat([len(b) for b in f])
        a=np.asarray(v)[vi];res=np.stack((np.where(idx==0,a[:,1],a[:,0]),np.where(idx==2,a[:,1],a[:,2])),axis=-1)
        uv.data.foreach_set('uv',(res/tiles[m]).astype('f').ravel())
    o=bpy.data.objects.new(me.name,me)
    coll=bpy.data.collections.get(collection)
    if coll is None:
        coll=bpy.data.collections.new(collection);sc.collection.children.link(coll)
    coll.objects.link(o)
batch.clear()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'art/HSBC.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/'game/HSBC.glb'),export_format='GLB',export_cameras=False,export_lights=False,export_yup=True)
if 'render' in sys.argv:
    sc.render.engine='CYCLES'
    sc.render.resolution_x=1856;sc.render.resolution_y=1416
    sc.render.resolution_percentage=100
    sc.cycles.samples=5;sc.cycles.max_bounces=2;sc.cycles.use_denoising=False
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.world=bpy.data.worlds.new('Sky');sc.world.color=(.38,.47,.67)
    bpy.ops.object.light_add(type='SUN',location=(89,99,162))
    sun=bpy.context.object;sun.data.energy=5.3;sun.data.angle=.064;sun.data.color=(1,.877,.74)
    sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(279,-9,8),rotation=(pi/2,0,pi/2))
    cam=sc.camera=bpy.context.object;cam.data.lens=122;cam.data.shift_y=.247
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=96
    sc.render.filepath=str(tmp/'compare.jpg')
    bpy.ops.render.render(write_still=True)
