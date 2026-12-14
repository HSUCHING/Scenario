"""Winter skyline. Blender coordinates use the archive's compressed east bank.
Run with blender -b -t 3 -P source/pudong.py. Individual landmark objects
share material names used by the daylight and architectural lighting shader.
"""
from pathlib import Path
from collections import defaultdict
from math import cos, sin, pi, tau, sqrt
from mathutils import Vector
import bpy, random

ROOT = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
layers = defaultdict(lambda: ([], []))
rng = random.Random(1214)
colors = dict(Stone='bfbbad', Metal='aab7c5', Graphite='334357', Nickel='858990',
              Gold='bb926a', Rose='982751', Pearl='ecddd6', Cloisonne='bd4776',
              Ice='d1eeff', Lamp='ffb670', Halo='ffe4b3', Neon='40bfea',
              Crown='e9dbc7', Beacon='ff342a', Curtain='44718e', Jade='517c7b',
              Harbour='415c76', Steel='3c5368', Azure='277197', Silver='7b90a6',
              Lagoon='619399', Park='345142', Walk='84766a', Basalt='494756')
mats = {}
for name, hx in colors.items():
    m = bpy.data.materials.new('East_'+name)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    base = tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(hx)) + (1.,)
    m.diffuse_color = base
    p.inputs['Base Color'].default_value = base
    p.inputs['Roughness'].default_value = .21 if name in ('Curtain','Jade','Lagoon','Azure','Rose','Silver') else .44
    p.inputs['Metallic'].default_value = .32 if name not in ('Stone','Park','Walk') else .05
    if name in ('Halo','Lamp','Ice','Beacon','Neon'):
        p.inputs['Emission Color'].default_value = base
        p.inputs['Emission Strength'].default_value = 2.0
    mats[name] = m

def mesh(mat, points, faces):
    v, f = layers[section,mat]
    offset = len(v)
    v.extend(points)
    f.extend(tuple(offset+i for i in face) for face in faces)

def shell(mat, rings, caps=True):
    n = len(rings[0])
    fs = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
          for j in range(len(rings)-1) for i in range(n)]
    if caps:
        fs += [tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))]
    mesh(mat, [v for ring in rings for v in ring], fs)

def roundel(x,y,z,r,n=32,a=0,scale=1):
    return [(x+r*cos(tau*i/n+a), y+scale*r*sin(tau*i/n+a), z) for i in range(n)]

def drum(m,x,y,z,h,r,t=None,n=32,a=0,scale=1):
    shell(m,[roundel(x,y,z,r,n,a,scale),roundel(x,y,z+h,t if t is not None else r,n,a,scale)])

def box(m,x,y,z,dx,dy,h,angle=0,c=.0):
    a,b=dx*.5,dy*.5
    q=[(-a,-b),(a,-b),(a,b),(-a,b)] if not c else [
       (-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
    shell(m,[[(x+u*cos(angle)-v*sin(angle),y+v*cos(angle)+u*sin(angle),w) for u,v in q] for w in (z,z+h)])

def rod(m,p,q,r,n=5):
    p,q=Vector(p),Vector(q)
    d=(q-p).normalized()
    a=d.orthogonal().normalized()*r
    b=d.cross(a)
    shell(m,[[tuple(s+a*cos(i*tau/n)+b*sin(i*tau/n)) for i in range(n)] for s in (p,q)],False)

def sphere(m,x,y,z,r,n=36,k=18):
    shell(m,[roundel(x,y,z+r*sin(a),r*cos(a),n) for a in
             [1.563*(2*i/k-1) for i in range(k+1)]])

def rail(m,ring,r):
    for a,b in zip(ring,ring[1:]+ring[:1]): rod(m,a,b,r,4)

section='Oriental Pearl | tripods'
x,y=365,225
for i in range(3):
    a=tau*i/3+.23
    def leg(r,z,offset=0):
        return x+r*cos(a)-offset*sin(a),y+r*sin(a)+offset*cos(a),z
    rod('Pearl',leg(38,1),leg(5.1,51),2.44,16)
    rod('Nickel',leg(5.7,1),leg(5.7,123),2.27,18)
    for v in (-1,1):
        rod('Ice',leg(7.71,13,v*.82),leg(7.71,119,v*.82),.121)
        rod('Halo',leg(38,2,v*2.39),leg(5.5,50,v*2.39),.128)
    for j in range(6):
        r=13+.78*j
        drum('Silver' if j%2 else 'Stone',*leg(38,1+j*.7),.74,r*.32,n=12)
    for z in range(62,109,9):
        rod('Metal',leg(5.6,z),leg(5.6,z+5,2.2),.19)
for j in range(5):
    z=66+8.47*j
    sphere('Cloisonne',x-2,y,z,4.64,28,14)
    drum('Halo',x-2,y,z-.16,.32,4.69)
    drum('Graphite',x-2,y,z-.93,.5,4.62)
for z in (60,83,106):
    drum('Metal',x,y,z,.96,8.67)
    drum('Ice',x,y,z+.86,.24,8.76)
drum('Graphite',x,y,121,42,3.89,2.49)
for i in range(16):
    a=tau*i/16
    rod('Ice' if i%4==0 else 'Steel',(x+3.92*cos(a),y+3.92*sin(a),127),
        (x+2.48*cos(a),y+2.48*sin(a),161),.124)
for j,(z,r) in enumerate([(45.7,14.85),(120.4,12.62),(160.6,4.69)]):
    section='Oriental Pearl | observation deck %d'%(j+1)
    n=48 if j<2 else 32
    sphere('Rose',x,y,z,r,n,32)
    # Diamond lattice follows each sphere; the winter LED bands sit between the ribs.
    def pt(i,k):
        a=tau*(i+.5*(k%2))/n
        b=k*pi/22
        return x+(r+.047)*cos(b)*cos(a),y+(r+.047)*cos(b)*sin(a),z+(r+.047)*sin(b)
    for k in range(-9,9):
        if abs(k)<2: continue
        for i in range(n):
            for di in [0,1 if k%2 else -1]:
                rod('Nickel',pt(i,k),pt(i+di,k+1),.048 if j<2 else .025,3)
    for k in (-7,-5,-3,3,5,7):
        b=k*pi/22
        drum('Cloisonne',x,y,z+r*sin(b)-.1,.20,r*cos(b)+.16,n=n)
    for k in (-1,0,1):
        h=r*.135
        height=z+h*(k-.5)
        rad=r*(1.031-.017*abs(k))
        drum('Harbour',x,y,height,h,rad,n=n)
        drum('Ice' if k==0 else 'Halo',x,y,height,.12,rad+.09,n=n)
        for i in range(n):
            a=tau*i/n
            drum('Metal',x+rad*cos(a),y+rad*sin(a),height,h,.088,n=5)
    for k in (-1,1):
        drum('Pearl',x,y,z+k*r*.224-.24,.46,r*1.052,n=n)
        drum('Lamp',x,y,z+k*r*.224,.16,r*1.058,n=n)
section='Oriental Pearl | transmission mast'
drum('Pearl',x,y,164,12,1.68,1.25)
for j in range(13):
    z=176+j*3.03
    r=1.24-j*.082
    drum('Pearl' if j%2 else 'Cloisonne',x,y,z,3.04,r,r-.08,n=12)
    if j%2==0: drum('Ice',x,y,z,.32,r+.16,n=12)
sphere('Beacon',x,y,215.4,.49,10,6)
for j in range(4):
    drum(['Basalt','Stone','Graphite','Halo'][j],x,y,1+j*1.65,1.7,30-j*3.4)
section='Shanghai Tower | helical double skin'
def helix(u,a):
    r=(27.6-11.63*u)*(1+.095*cos(3*a))
    return 546+r*cos(a+2.08*u),-47+r*sin(a+2.08*u),287*u
def ring(u):
    return [helix(u,tau*i/60) for i in range(60)]
shell('Curtain',[ring(j/90) for j in range(91)])
for j in range(1,121):
    u=j/121
    if j%13 in (0,1) or j==120:
        rail('Neon' if j%13==1 or j==120 else 'Graphite',ring(u),.22 if j%13!=0 else .53)
    elif j%2==0: rail('Metal',ring(u),.066)
for i in range(60):
    a=tau*i/60
    for j in range(36):
        rod('Ice' if i%15==0 else 'Nickel',helix(j/36,a),helix((j+1)/36,a),.19 if i%15==0 else .094,4)
for u in (.952,.973,.998):
    rail('Ice',ring(u),.34)
drum('Steel',546,-47,287,1,9)
section='Jin Mao | tiered lantern'
x,y=462,32
z=0
for j,h in enumerate([27,24,22,20,18,16,14,12,10,8,6,5,4,3,2]):
    r=21.3-1.022*j
    drum('Silver',x,y,z,h,r,n=8,a=pi/8)
    for k in range(8):
        a=tau*k/8
        for n in (-1,1):
            a1=a+n*.171
            dx=x+r*cos(a1)*.965
            dy=y+r*sin(a1)*.965
            drum('Metal',dx,dy,z,h,.69,n=5)
        rod('Halo',(x+r*.932*cos(a),y+r*.932*sin(a),z),(x+r*.932*cos(a),y+r*.932*sin(a),z+h),.17)
    for i in range(1,round(h/2.4)):
        drum('Nickel',x,y,z+i*2.4,.215,r+.22,n=8,a=pi/8)
    drum('Crown',x,y,z+h-.87,.41,r+.66,n=8,a=pi/8)
    drum('Lamp',x,y,z+h-.46,.24,r+.82,n=8,a=pi/8)
    z+=h
drum('Gold',x,y,z,8,7,3,8)
drum('Crown',x,y,z+8,15,1.4,.25,8)
sphere('Beacon',x,y,z+23,.46,10,5)
section='SWFC | trapezoidal sky bridge'
x,y=528,99
def slab(z0,z1,lo0,hi0,lo1,hi1):
    def strip(z,lo,hi):
        w=15-z*.021
        return [(x-w,y+lo,z),(x+w,y+lo,z),(x+w,y+hi,z),(x-w,y+hi,z)]
    shell('Azure',[strip(z0,lo0,hi0),strip(z1,lo1,hi1)])
slab(0,187,-25,25,-16.6,16.6)
slab(214,222,-16,16,-15.45,15.45)
slab(187,214,-16.6,-7.4,-16,-12.4)
slab(187,214,7.4,16.6,12.4,16)
for s in (-1,1):
    for d in (-1,1):
        rod('Neon',(x+s*15,y+d*25,0),(x+s*10.35,y+d*15.45,222),.43)
        rod('Ice',(x+s*11.1,y+d*7.4,187),(x+s*10.5,y+d*12.4,214),.38)
        rod('Metal',(x+s*15,y+d*25,0),(x+s*11.1,y,187),.21)
    for z,w in [(187,7.4),(214,12.4),(221.72,15.53)]:
        rod('Ice',(x+s*(15-z*.021),y-w,z),(x+s*(15-z*.021),y+w,z),.39)
for k in range(1,17):
    z=11.2*k
    box('Steel',x,y,z,30.35-z*.042,50.32-z*.09,.39)
section='River | conference centre'
box('Basalt',602,0,-2,601,1850,2.38)
# Boulevards and park squares below the riverfront fly-by.
park_rng=random.Random(24)
for x in (341,424,505,598):
    box('Graphite',x,0,.39,9,1100,.12)
    for side in (-1,1):
        box('Walk',x+side*5.65,0,.42,2.3,1100,.17)
        for y in range(-383,406,8):
            if abs(y%96-48)<7:continue
            dx=x+side*6.1
            r=park_rng.uniform(1.85,3.25)
            sphere('Park',dx,y,r*.89,r,8,4)
            if y%40==1: sphere('Halo',dx,y,r*2+.55,.37,6,3)
for y in range(-336,351,96):
    box('Graphite',493,y,.4,322,8,.12)
    for side in (-1,1):
        box('Walk',493,y+side*4.67,.42,322,1.22,.17)
    for x in range(345,649,6):
        box('Stone',x,y,.52,2.65,.18,.015)
for cx,cy,r in [(365,225,41),(449,44,45),(530,154,41),(460,-66,39)]:
    drum('Park',cx,cy,.43,.15,r,n=48)
    for k in range(3):
        rail('Walk',roundel(cx,cy,.57,r-2-k*7,48),.68)
    for k in range(62):
        a=park_rng.random()*tau
        q=r*park_rng.uniform(.36,.95)
        sphere('Park',cx+q*cos(a),cy+q*sin(a),2.17,park_rng.uniform(1.6,3.7),8,4)
    if cy==225:
        drum('Stone',cx,cy,.48,.51,20,n=48)
        drum('Jade',cx,cy,.99,6,14,10,n=48)
        for z in (1,3,5,7):drum('Halo',cx,cy,z,.18,14.9-z*.64,n=48)
box('Walk',312,0,.26,24,1840,.26)
box('Stone',300,0,-.48,1.2,1820,1.58)
box('Halo',299.34,0,.52,.24,1820,.16)
box('Park',324,0,.45,14,1750,.35)
for y in range(-490,501,5):
    sphere('Park',324+rng.uniform(-2,2),y,2.22,rng.uniform(1.65,3.3),9,5)
    if y%15==0:
        drum('Steel',308,y,.55,3,.11,n=5)
        sphere('Halo',308,y,3.67,.35,8,5)
box('Jade',346,143,1,32,66,18,c=4)
for y in (115,171):
    sphere('Lagoon',346,y,15,13,32,18)
    for k in range(5):
        b=k*pi/11
        drum('Ice' if k==0 else 'Metal',346,y,15+13*sin(b),.17,13.16*cos(b))
for k in (5,9,13,17,19):
    box('Halo' if k==19 else 'Stone',346,143,k,32.55,66.8,.42,c=4)
# Curated podiums and background clusters leave sightlines for all four crowns.
sites=[(378,-216,88),(391,-170,61),(368,-115,72),(365,-65,47),(388,-19,65),
       (390,40,71),(413,79,92),(402,119,56),(403,163,85),(394,296,79),
       (375,357,64),(468,-170,105),(481,-105,133),(468,-53,78),(480,164,123),
       (491,273,94),(520,-237,79),(558,226,117),(571,34,122),(543,317,70)]
for i in range(2):
    for j in range(-10,11):
        sites.append((623+79*i+rng.uniform(-14,14),58*j+rng.uniform(-6,6),rng.uniform(31,121)))
for j in list(range(-9,-4))+list(range(7,11)):
    sites.append((381,62*j,rng.uniform(39,94)))
for i,(x,y,h) in enumerate(sites):
    section='Pudong | cluster %d'%(i//10)
    typ=i%5
    w=rng.uniform(22,31)
    m=['Jade','Harbour','Silver','Steel','Curtain'][typ]
    light=['Halo','Neon','Ice','Lamp','Metal'][typ]
    box('Graphite',x,y,.42,w+8,w+11,7,c=3)
    box(light,x,y,7.45,w+8.5,w+11.5,.23,c=3)
    if typ==0:
        drum(m,x,y,7,h-7,w*.62,n=24,scale=1.16)
        for k in range(16):
            a=k*tau/16
            drum('Nickel',x+w*.62*cos(a),y+w*.719*sin(a),7,h-7,.23,n=5)
        drum(light,x,y,h-.21,.53,w*.64,n=24,scale=1.16)
        drum('Graphite',x,y,h,4,w*.47,n=24)
    else:
        box(m,x,y,7,w,w*1.16,h-7,c=2.5)
        for k in range(2):
            box(light if k==0 else 'Metal',x,y,h-k*2,w+.39,w*1.16+.39,.45,c=2.5)
        for s in (-1,1):
            box(light,x-w/2-.1,y+s*(w*.58-2.8),7,.26,.36,h-7)
        if typ==2:
            for k in range(4):
                box('Crown' if k==3 else m,x,y,h+k*2.8,w-4-k*3,w-4-k*3,2.8,c=1.85)
        else:
            box('Graphite',x,y,h,w*.74,w*.74,4)
            drum('Metal',x,y,h+4,6,.21,n=6)
    if i%2==0: sphere('Beacon',x,y,h+10,.4,7,4)
# Distant residential blocks give the aerial shot a built horizon, with
# roof terraces and irregular spacing behind the main office clusters.
for i in range(14):
    section='Background | district %02d'%i
    for j in range(-20,21):
        if i<9 and abs(j)<12: continue
        x=350+i*45+park_rng.uniform(-8,8)
        y=j*46+park_rng.uniform(-6,6)
        h=park_rng.uniform(24,69)+park_rng.choice([0,0,0,10,30])
        w=park_rng.uniform(21,34)
        m=park_rng.choice(['Curtain','Jade','Silver','Harbour','Steel'])
        box(m,x,y,0,w,32,h,c=1)
        box('Graphite',x,y,h,w-4,22,3)
        if j%3==0:box('Ice',x,y,h-.5,w+.3,32.3,.33)
for (group,mat),(verts,faces) in layers.items():
    name=group+' | '+mat
    geo=bpy.data.meshes.new(name)
    geo.from_pydata(verts,[],faces)
    geo.materials.append(mats[mat])
    geo.update()
    obj=bpy.data.objects.new(name,geo)
    bpy.context.collection.objects.link(obj)
print('PUDONG',len(layers),sum(len(v) for v,f in layers.values()),'vertices',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'art/Pudong.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'game/Pudong.glb'),export_format='GLB',export_yup=True)
