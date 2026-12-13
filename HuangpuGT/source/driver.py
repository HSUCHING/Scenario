"""Lian • original roadster driver. Build with blender -b -t 2 -P source/driver.py
Add -- review to render in the Vantage. Distances in mm before final assembly.
driver_head.json.gz is a cropped and morphed derivative of two CC0 assets:
https://github.com/makehumancommunity/makehuman/tree/master/makehuman/data
3dobjs/base.obj (hm08) + targets/macrodetails/asian-female-young.target (weight 1).
Face texture includes masked head-only UVs from CC0 Skins 01 by onlytheghosts
(young Eurasian female) and Toigo (light skin natural makeup).
https://static.makehumancommunity.org/assets/assetpacks/skins01.html
CC0 1.0, released Sep 2020 by the MakeHuman team, Data Collection AB, Joel
Palmius, Jonas Hauquier. https://creativecommons.org/publicdomain/zero/1.0/
"""
import gzip,json,random
from pathlib import Path
D=Path(__file__).resolve().parents[1]
exec((D/'source/car.py').read_text().split('def wing(')[0])
root.name='Driver'
random.seed(81)
rnd=random.uniform
skin=mat('Apricot',(.795,.454,.307),r=.5)
dark=mat('Espresso',(.008,.004,.004),r=.35)
gold=mat('Vermeil',(.91,.56,.233),.88,.19)
cloth=mat('Ecru twill',(.785,.691,.557),r=.76)
belt=mat('Seatbelt',(.021,.019,.018),r=.67)
def strand(m,pts,rs,n=8,res=3,aspect=1,up=Z):
    rows=[]
    path=sp([(*p,r) for p,r in zip(pts,rs)],res)
    for j,p in enumerate(path):
        d=(path[min(j+1,len(path)-1)].xyz-path[max(0,j-1)].xyz).normalized()
        if abs(d.dot(up))>.991:up=d.orthogonal().normalized()
        u=d.cross(up).normalized();up=u.cross(d)
        rows.append([p.xyz+p.w*(cos(a)*up+aspect*sin(a)*u) for a in angles(n)])
    grid(m,rows,True)
    for i in (0,-1):push(m,rows[i],[range(n)],False,i==0)
def section(m,spec,ex=1,n=32):
    def sc(t):return copysign(abs(t)**ex,t)
    grid(m,[[(r*sc(cos(a)),y+h*sc(sin(a)),z) for a in angles(n)] for z,y,r,h in sp(spec,4)],True)
def textured(label,path,rough=.5):
    m=mat(label,(.8,.5,.4),r=rough)
    tree=m.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(D/'source'/path))
    tex.image.pack()
    bs=tree.nodes['Principled BSDF']
    tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    return m
faceMat=textured('Porcelain • complexion','driver_skin.jpg')
hairMat=textured('Chestnut • gloss','driver_chestnut.jpg',.57)
for m in [skin,faceMat]:
    tree=m.node_tree
    bs=tree.nodes['Principled BSDF']
    bs.inputs['Subsurface Weight'].default_value=.1
    bs.inputs['Subsurface Scale'].default_value=.001
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=390
    bump=tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.16
    bump.inputs['Distance'].default_value=.00032
    tree.links.new(noise.outputs[0],bump.inputs['Height'])
    tree.links.new(bump.outputs[0],bs.inputs['Normal'])
group='DriverHead'
with gzip.open(D/'source/driver_head.json.gz','rt') as f:vs,fs=json.load(f)
with gzip.open(D/'source/driver_uv.json.gz','rt') as f:uvface=json.load(f)
def shape(x,y,z):
    cheek=exp(-((z+20)/23)**2-((abs(x)-40)/17)**2)
    chin=ramp((-z-30)/52)
    # Keep the hair, ears, neck and eyeball centres fixed. Redistribute
    # only the anterior cheek and lower face in millimetres.
    refx,refz=abs(x),z
    anterior=ramp((y-72)/33)
    y+=cheek*2.7+.4*chin*ramp((y-88)/20)
    tip=exp(-((z+37)/14)**2-(refx/16)**2)*anterior
    y-=2.4*tip
    x*=1.-.075*tip
    around_mouth=exp(-((z+62)/12)**2-(refx/26)**4)*anterior
    x*=1.-.025*around_mouth
    y-=.9*around_mouth
    z+=3.6*exp(-((z+62)/11)**2-((abs(x)-21)/11)**2)*ramp((y-105)/16)
    y-=1.05*exp(-((z+62)/12)**2)*ramp((y-105)/16)
    z+=z*.273*exp(-(z/11)**2-((abs(x)-28)/15)**4)*ramp((y-90)/20)
    # Slightly round the eye aperture and shorten the outer liner.
    z+=.84*exp(-((z-4)/5.3)**2-((refx-28)/11)**2)*ramp((y-92)/22)
    z-=.52*exp(-((z+4)/4.7)**2-((refx-29)/9)**2)*ramp((y-92)/22)
    z+=anterior*(3.6*ramp((-refz-11)/31)+4.25*ramp((-refz-47)/51))
    # Narrow the overlap under the jaw, inside the continuous neck.
    tuck=ramp((-z-79)/26)*ramp((96-y)/20)
    x*=1-.75*tuck
    y=mix(y,39,tuck*.85)
    return V((x*(1-.063*chin+.026*cheek),y,z))
points=[shape(*p) for p in vs]
push(faceMat,points,fs,True,True)
sclera=mat('Sclera',(.544,.456,.394),r=.26)
iris=textured("Reference • hazel iris","driver_iris.jpg",.27)
irisUV={}
catch=mat('Catchlight',(.94,.93,.90),e=.42)
liner=mat('Kohl',(.014,.005,.003),r=.63)
orbVerts=set();lashVerts=set()
for s in [-1,1]:
    orbStart=len(buckets[P,group][0])
    p=V((s*27.9,111.28,0))
    sph(sclera,p,(14.3,14.15,14.5),n=36,k=24)
    start=len(buckets[P,group][0])
    rows=[]
    for i,r in enumerate(vals(5,.005,6.68)):
        row=[]
        for j,a in enumerate(angles(44)):
            row.append(p+V((r*cos(a),sqrt(14.15**2-r*r)+.22,r*sin(a)+.13)))
            irisUV[start+i*44+j]=(.5-r*cos(a)/13.5,.5+r*sin(a)/13.5)
        rows.append(row)
    grid(iris,rows,True)
    sph(catch,p+V((-1.52,14.25,2.02)),(.74,.34,.68),n=10,k=6)
    sph(catch,p+V((.63,14.28,1.81)),(.27,.24,.27),n=8,k=5)
    lashStart=len(buckets[P,group][0])
    orbVerts.update(range(orbStart,lashStart))
    pts=[shape(s*x,y,z) for x,y,z in [(15,124,-1.9),(19,125.9,1.95),(25,127.45,3.75),(31,127.36,4.04),(36,125.4,3.17),(40,120,.7),(43.5,117,1.2),(45.5,114,2.5)]]
    strand(liner,pts,[.17,.36,.59,.72,.79,.81,.53,.025],8,5)
    for j,q in enumerate(sp(pts,6)[5:-7]):
        k=sin(j/36*pi)
        strand(liner,[q,q+V((s*1,1.7,.6)),q+V((s*(1+j*.11),2.9*k+.45,rnd(1.1,3.1)*k+.15))],[.24,.18,.025],3,2)
    lashVerts.update(range(lashStart,len(buckets[P,group][0])))
    sph(gold,(s*68,46,-36),(2.8,3,2.7))
    tube(gold,[(s*(68+4.8*sin(a)),46+(6-2*cos(a))*sin(a),-48+11*cos(a)) for a in angles(32)],1.3,7,True)
# Side-parted waves; individually swept hair ribbons with UVs aligned to the fibre.
hairUV={}
fine=[mat('Chestnut fibre '+str(i),(.036*k,.014*k,.008*k),r=.63) for i,k in enumerate([.43,.72,1.,1.48,2.1])]
def tress(spec,depth=.5,guide=Y,fly=6):
    pts=sp(spec,4);rows=[];width=guide
    start=len(buckets[P,group][0]);u0=rnd(0,.71)
    n=14
    for j,p in enumerate(pts):
        d=(pts[min(j+1,len(pts)-1)].xyz-pts[max(0,j-1)].xyz).normalized()
        if abs(d.dot(width))>.997:width=d.orthogonal()
        h=d.cross(width).normalized();width=h.cross(d)
        row=[]
        for i,a in enumerate(angles(n)):
            row.append(p.xyz+p.w*(width*cos(a)+h*sin(a)*depth))
            hairUV[start+j*n+i]=(u0+i*.031,j/(len(pts)-1))
        rows.append(row)
    grid(hairMat,rows,True)
    for k in range(fly):
        a=random.randrange(n)
        rr=rnd(.09,.28)
        flutter=rnd(.1,1)
        def offset(j,row):
            t=j/(len(rows)-1)
            return row[a]+(row[a]-pts[j].xyz).normalized()*(rnd(.1,.55)+flutter*(1.4+1.3*sin(t*9+k))*(3 if k==0 else 1))
        strand(random.choice(fine),[offset(j,row) for j,row in enumerate(rows) if j%2==0],[rr*.19]+[rr]*(len(rows)//2-1)+[.018],3,1)
# Hairline, temples and crown share one surface. Its longitudinal UV follows
# the direction of each lock. Narrow ridges trace smaller groups of strands.
def sweep(u,layer=0):
    a=u*1.51
    sa=sin(a);ca=max(0,cos(a))**.82
    part=exp(-((u+.275)/.11)**2)
    drift=10*tanh((u+.275)*8)*ca
    phase=cos(17*u)+.61*sin(38*u)+.34*cos(78*u)+.14*sin(145*u)
    h=phase+layer
    bend=2.8*sin(u*6)+5.2*ca
    points=[
        (62*sa,54+61*ca,4+41*ca+phase*2),
        (69*sa,50+69*ca+h,6+50*ca+phase*1.8),
        (73*sa+drift*.4,45+80*ca+h,10+(62+bend-6*part+h)*ca),
        (78*sa+drift,39+81*ca+h,6+(79+bend-8*part+h)*ca),
        (83*sa+drift,27+68*ca+h,1+(106-8*part+h)*ca),
        (84*sa+drift,11+48*ca+h,-10+(127-6*part+h)*ca),
        (85*sa+drift,-4+20*ca,-28+(137+h)*ca),
        (77*sa+drift,-18-10*ca,-35+(136+h)*ca),
        (66*sa+drift,-22-31*ca,-45+(116+h)*ca),
        (55*sa-5,-23-43*ca,-61+(82+h)*ca),
        (42*sa-9,-26-35*ca,-73+46*ca),
        (17*sa-22,-40-17*ca,-73+9*ca)]
    return sp(points,3)
start=len(buckets[P,group][0]);rows=[]
for j,u in enumerate(vals(196,-1,1)):
    row=sweep(u)
    for i in range(len(row)):
        hairUV[start+j*len(row)+i]=(j/196,i/(len(row)-1))
    rows.append(row)
grid(hairMat,rows,flip=False)
for j in range(210):
    u=rnd(-1,1)
    q=sweep(u,rnd(.25,1.9))
    shift=rnd(1,4.3) if j%6==0 else rnd(.04,1.1)
    for i,p in enumerate(q):
        t=i/(len(q)-1)
        p+=V((sin(u*1.5),cos(t*3.14),sin(t*3.14)))*shift*(.5+.5*sin(10*t+u*30))*sin(pi*t)
    q=q[::2]
    r=rnd(.085,.22)
    strand(random.choice(fine),q,[.045]+[r]*(len(q)-2)+[.01],3,1)
for s in [-1,1]:
    for j in range(8):
        a=j/7
        pts=[(48*s,84,41,2),(66*s,81-27*a,35+17*a,10),(74*s,60-19*a,17+17*a,10),(75*s,26-8*a,-3+14*a,11),(64*s,8-22*a,-29+12*a,12),(44*s,-9-22*a,-49+9*a,13),(20*s,-34,-62,12),(-21,-45,-75,6)]
        tress(pts,.53,Y,5)
    for j in range(21):
        u=rnd(-6,5)
        n=rnd(-20,15)
        strand(random.choice(fine),[(s*54,95,42),(s*(63+u*.32),89+u,26),(s*(68+u*.5),79+u,3),(s*(68+u*.8),68+u,-27),(s*(67+u),65+u,-48),(s*(74+u),56+n,-77+n)],[.1,.31,.35,.22,.135,.01],3,4)
    for j in range(5):
        u=rnd(-3,3)
        tress([(s*52,94,48,1),(s*63,88+u,31,1.6),(s*68,79+u,8,2.15),(s*(67+u),75+u,-20,1.6),(s*(67+u),68+u,-46,1.15),(s*(74+u),54+u*3,-85+rnd(-14,21),.035)],.48,Y,5)
# A narrow wrap and a low loose tail lying between shoulder and headrest.
for j in range(26):
    a=2.4*j;r=22*sqrt((j+1)/26)
    x=r*cos(a);y=r*sin(a)
    pts=[(x,-33,-52+y,9),(22+x*.62,-48+y*.65,-71,7),(42+x*.71,-52+y*.86,-85,8),(58+x,-48+y,-117,10),(68+x*1.2,-39+y,-157,10),(79+x*1.4,-44+y,-190,9),(89+x*1.3,-61+y,-236,7),(95+x*1.25,-54+y,-278+rnd(-16,14),5),(86+x*1.4,-27+y,-305+rnd(-34,18),.06)]
    tress([(-u,v+9,w,r) for u,v,w,r in pts],.83,X,6)
for i in range(4):
    axis=V((-.69,-.27,-.68)).normalized()
    ring(fine[1],V((-27,-38,-75))+axis*(i-1.5)*2.25,19.7,2.65,axis,26,6)
# Short, fine roots break up the front edge.
for j in range(192):
    a=rnd(-1,1)
    ps=sweep(a,rnd(1,2.7))[:10]
    pts=[q+V((rnd(-.37,.37),rnd(.2,1.1),-rnd(1.7,6.5)*max(0,1-i/7))) for i,q in enumerate(ps)]
    strand(random.choice(fine),pts,[.02,.10,.16,.21,.22,.24,.23,.19,.11,.01],3,1)
# Head coordinates relative to eye line
v=buckets[(P,group)][0]
v[:]=[V((0,-504,1096+14*ramp((p[2]+151)/62)))+V(p) for p in v]
group='DriverBody'
# Soft rib-knit top, neckline and cream pleated trousers.
trouser=mat('Oatmeal • crepe',(.686,.566,.427),r=.77)
knit=mat('Pearl • rib knit',(.858,.713,.532),r=.82)
welt=mat('Jersey hems',(.748,.591,.434),r=.79)
waist=mat('Cinnamon • saddle leather',(.34,.139,.052),r=.46)
glove=mat('Vermilion • nappa',(.475,.011,.009),r=.399,coat=.1)
piping=mat('Oxblood piping',(.183,.004,.003),r=.48)
section(trouser,[(426,-342,1,1),(453,-348,127,76),(522,-346,149,102),(603,-366,139,98),(637,-370,123,87),(650,-370,124,88)],.78)
for s in [-1,1]:
    strand(trouser,[(s*x,y,z) for x,y,z in [(69,-399,521),(73,-326,528),(78,-217,544),(87,-100,562),(92,7,576),(96,95,574),(93,127,557),(89,152,528),(81,203,475),(72,305,380),(65,353,352)]],[46,83,78,73,62,55,49,47,51,36,28],20,4)
    sph(cloth,(65*s,399,367),(44,103,42),Rx(.53))
    sph(cloth,(64*s,354,358),(37,43,46))
    tube(welt,[(s*73,-305,600),(s*78,-217,619),(s*87,-100,635),(s*92,7,637),(s*96,95,628)],1.6,6,spline=5)
section(waist,[(607,-366,141,101),(609,-366,142,102),(630,-370,132,95),(632,-370,131,93)],.78)
box(gold,(0,-263,620),(52,9,33),4,Rx(.24))
box(waist,(0,-258,620),(41,5,21),2,Rx(.24))
tube(gold,[(-23,-251,620),(5,-251,620)],2.5)
for s in [-1,1]:
    box(trouser,(s*62,-271,620),(13,8,47),3,Rx(.27))
    for i in range(3):sph(dark,(s*(31+9*i),-261-i*1.4,620),(1.55,1.2,1.6),n=8,k=4)
section(skin,[(846,-420,117,71),(884,-424,143,86),(914,-435,157,78),(930,-445,140,74),(943,-454,84,66),(954,-460,59,57),(970,-466,42,45),(994,-468,38,41),(1018,-470,38,41),(1038,-469,36,40),(1055,-469,26,28)],.95,52)
base=[(634,-371,120,83),(640,-372,131,95),(652,-374,137,101),(664,-374,130,98),(688,-381,119,90),(722,-388,119,91),(754,-393,124,94),(801,-392,138,107),(839,-395,145,116),(866,-411,146,103),(889,-421,143,95),(917,-434,145,86),(936,-442,144,76),(948,-450,137,67)]
def knitpt(a,z,y,r,h):
    def sc(u):return copysign(abs(u)**.864,u)
    front=max(0,sin(a))
    back=max(0,-sin(a))
    t=ramp((z-817)/131)
    t2=ramp((z-864)/84)
    z-=t*(front**5*71+back**5*23)
    y+=t*(front**5*23)
    h+=t*(front**5*21)
    z-=t2*(abs(cos(a))**19*27)
    x=sc(cos(a))*r;d=sc(sin(a))*h
    amp=(.92+.58*cos(a*5))*exp(-((z-695)/52)**2)
    fold=amp*(1.65*sin(z*.267+cos(a)*5.6)+1.46*sin(z*.176-cos(a)*4))
    return V((x+fold*cos(a),y+d+fold*sin(a),z))
rows=[]
for z,y,r,h in sp(base,3):
    row=[]
    for i,a in enumerate(angles(396)):
        rib=.82*cos(i*pi/2)+.24*sin(2*a+z*.07)
        row.append(knitpt(a,z,y,r+rib,h+rib))
    rows.append(row)
grid(knit,rows,True)
for i,b in enumerate([1,5,9]):
    tube(welt if i==0 else knit,[row-Z*b for row in rows[-1]],3.25,6,True)
from mathutils.bvhtree import BVHTree
vs,fs,*_=buckets[P,group]
bvh=BVHTree.FromPolygons(vs,fs)
def web(pts,dir):
    rows=[]
    for i,p in enumerate(sp(pts,6)):
        sideways=dir(i/((len(pts)-1)*6))
        row=[]
        for x in [-23,-21,-11,0,11,21,23]:
            q=p+sideways*x
            row.append(q)
        rows.append(row)
    for _ in range(3):
        rows=[rows[0]]+[[a*.25+b*.5+c*.25 for a,b,c in zip(pr,cr,nx)] for pr,cr,nx in zip(rows,rows[1:],rows[2:])]+[rows[-1]]
    # Use a continuous projection direction as the webbing wraps over the shoulder.
    # Lift the entire row by the clearance required by its closest edge.
    for j,row in enumerate(rows):
        mid=row[3]
        if mid.z<645 or mid.y<-493:continue
        a=pi*.5*ramp((mid.z-840)/107)
        norm=V((0,cos(a),sin(a)))
        clearance=0
        for q in row:
            hit,n,*_=bvh.ray_cast(q+norm*130,-norm)
            if hit is not None:clearance=max(clearance,(hit-q).dot(norm)+4)
        for q in row:q+=norm*clearance
    for _ in range(10):
        for j in range(1,len(rows)-1):
            for k,q in enumerate(rows[j]):
                if q.y>-470 and 646<q.z<973:
                    mid=(rows[j-1][k]+rows[j+1][k])*.5
                    q.y=max(q.y,mid.y)
                    q.z=max(q.z,mid.z)
    grid(belt,rows)
    for i in (0,1,5,6):tube(coal,[row[i] for row in rows],1.12 if i%6==0 else .52,5)
# Shoulder webbing passes through a metal guide on top of the seat shell.
box(coal,(-172,-657,923),(70,53,29),10,Rz(-.185))
box(black,(-172,-657,936),(65,39,10),4,Rz(-.185))
box(gap,(-172,-657,941),(53,17,4),2,Rz(-.185))
web([(-172,-657,936),(-170,-646,946),(-151,-568,952),(-128,-455,946),(-115,-393,940),(-99,-352,917),(-66,-314,887),(-35,-279,856),(-6,-270,829),(25,-279,797),(66,-305,753),(100,-322,713),(119,-321,666),(142,-332,604),(162,-345,530)],lambda t:V((.8,0,.6*ramp((t-.25)*5))).normalized())
web([(-168,-391,517),(-134,-288,571),(-87,-252,599),(0,-239,605),(90,-250,598),(134,-286,570),(162,-345,530)],lambda t:Z)
box(coal,(162,-345,530),(57,52,83),11)
box(red,(162,-345,572),(42,24,6),2)
group='DriverArms'
for s in [-1,1]:
    def side(pts):return [(s*x,y,z) for x,y,z in pts]
    strand(skin,side([(103,-439,918),(144,-428,895),(162,-400,865),(175,-358,826),(187,-320,788),(201,-264,735),(208,-226,710),(210,-206,709),(210,-179,721),(209,-141,739),(204,-95,763),(199,-48,786),(193,-9,809)]),[18,48,52,47,42,37,36,37,39,39,33,27,22],26,4,1,X)
    c=V((s*197,-31,794))
    a=V((-s*.044,.878,.477)).normalized()
    strand(glove,side([(199,-46,786),(199,-43,787),(197,-31,794),(195,-16,801),(193,-6,808),(190,18,818)]),[30,31,29,28,26,21],24,3,1,X)
    for r,h,ma in [(31,-12,piping),(30,-9,glove),(28.5,9,piping),(28,13,glove)]:
        ring(ma,c+a*h,r,.83,a,32,5)
    sph(gold,c+Z*25-Y*14,(3.1,3,2))
    group="Hands"
    strand(skin,side([(196,-33,795),(193,-3,810),(187,34,825),(184,60,831),(183,76,836)]),[25,24,28,34,22],18,4,.68,Z)
    for i in range(4):
        z=806+18*i
        x=168-(z-800)**2*.00295
        y=67+(z-797)*.38
        r=[8.2,9.3,9.55,9.1][i]
        strand(skin,side([(x+15,y-25,z-6),(x+26,y-5,z-2),(x+24,y+15,z),(x+12,y+27,z+1),(x-6,y+28,z-1),(x-17,y+19,z-3),(x-20,y+12,z-4)]),[r*1.25,r*1.1,r,r*.97,r*.93,r*.81,.6],10,4)
    strand(skin,side([(185,17,821),(168,40,837),(148,53,850),(139,68,861),(138,85,860),(141,91,855)]),[17,17,13,11,10,2],14,4)
    group="DriverArms"
# Fuse overlapping palm and finger volumes before calculating steering poses.
v,f,*_=buckets.pop((P,"Hands"))
me=bpy.data.meshes.new('Palm volumes')
me.from_pydata(v,[],f)
ob=obj('Palm volumes',me)
bpy.context.view_layer.objects.active=ob
ob.select_set(True)
me.remesh_voxel_size=3.15
bpy.ops.object.voxel_remesh()
bm=bmesh.new()
bm.from_mesh(ob.data)
for _ in range(4):
    bmesh.ops.smooth_vert(bm,verts=bm.verts[:],factor=.81,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.verts.index_update()
push(glove,[tuple(v.co) for v in bm.verts],[[v.index for v in face.verts] for face in bm.faces])
bm.free()
bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.meshes.remove(me)
pivot={'DriverHead' :V((0,-483,973)),'DriverArms':V(),'DriverBody':V()}
for (_,tag),(v,*_) in buckets.items():
    v[:]=[(V(p)-pivot[tag])*.001 for p in v]
finish()
me=bpy.data.objects['DriverHead'].data
uv=me.uv_layers.new(name='UVMap')
for i,loop in enumerate(me.loops):
    uv.data[i].uv=uvface[i] if i<len(uvface) else irisUV.get(loop.vertex_index,hairUV.get(loop.vertex_index,(0,0)))
# Box-map the other meshes for glTF tangent-space generation.
for name in ('DriverBody','DriverArms'):
    me=bpy.data.objects[name].data
    uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        axis=max(range(3),key=lambda k:abs(poly.normal[k]))
        for i in poly.loop_indices:
            pt=me.vertices[me.loops[i].vertex_index].co
            uv.data[i].uv=(pt[(axis+1)%3]+.5,pt[(axis+2)%3]+.5)
for o in root.children:o.location=pivot[o.name]*.001-X*.395
# Keep the lash line and the eyelids together during a blink. Both lids
# follow the curvature of the eye, converging slightly below the iris.
head=bpy.data.objects['DriverHead']
head.shape_key_add(name='Basis')
closed=head.shape_key_add(name='Blink')
for i,pt in enumerate(closed.data):
    if i>=max(lashVerts)+1:break
    x,y,z=pt.co*1000-V((0,-21,137))
    u=abs(x)
    if i in orbVerts:
        pt.co.y-=.004
        continue
    if u<10 or u>49 or y<96 or abs(z)>15:continue
    a=(u-28)/14
    reach=clip(1-a*a)**.62
    mid=-.77+.88*a
    seam=mid-1.08*reach
    if i in lashVerts:
        delta=seam+max(0,z-6.1)*.16-z
        pt.co.z+=delta*.001*ramp((u-13)/4)*ramp((48-u)/8)
        pt.co.y+=.00024
    else:
        fall=ramp((15-abs(z))/8)*ramp((y-96)/19)*ramp((u-12)/5)*ramp((45-u)/6)
        if z>mid:
            target=seam-.31+max(0,z-5.15*reach-mid)*.48
        else:
            target=seam+.29+min(0,z+4.65*reach-mid)*.53
        pt.co.z+=fall*(target-z)*.001
        pt.co.y+=fall*.00057*reach
arms=bpy.data.objects['DriverArms']
arms.shape_key_add(name='Basis')
C=V((0,.067,.797))
for sign,name in [(1,'SteerLeft'),(-1,'SteerRight')]:
    key=arms.shape_key_add(name=name)
    for vert in key.data:
        p=vert.co
        amount=ramp((p.y+.37)/.37)
        vert.co=C+Rx(-.365)@Ry(-sign*.5*amount)@Rx(.365)@(p-C)
bpy.context.preferences.filepaths.save_version=0
if 'testface' not in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=str(D/'art/Driver.blend'),compress=True)
if 'testface' not in sys.argv:bpy.ops.export_scene.gltf(filepath=str(D/'game/Driver.glb'),export_format='GLB',export_yup=True,export_morph=True)
if 'review' in sys.argv:
    bpy.ops.import_scene.gltf(filepath=str(D/'game/car.glb'))
    scene.render.engine='CYCLES'
    scene.cycles.samples=6
    scene.cycles.use_denoising=False
    scene.world=bpy.data.worlds.new('Daylight');scene.world.use_nodes=True
    tree=scene.world.node_tree
    sky=tree.nodes.new('ShaderNodeTexEnvironment');sky.image=bpy.data.images.load(str(D/'game/day.hdr'))
    tree.links.new(sky.outputs[0],tree.nodes['Background'].inputs[0])
    scene.view_settings.view_transform='AgX'
    scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    views=[('cockpit',(-.395,-.524,1.079),(-.395,.067,.816),37),('turn',(-.395,-.524,1.079),(-.395,.067,.816),37),('portrait',(-.713,-.017,1.158),(-.395,-.47,1.079),49),('side',(.56,-.19,1.38),(-.395,-.225,.924),45),('rear',(-1.11,-1.4,1.5),(-.39,-.392,1.02),54)]
    if 'testface' in sys.argv or 'check' in sys.argv:
        views=[('body',(-1.61,.003,1.24),(-.394,-.328,.939),53),('profile',(-1.25,-.044,1.21),(-.394,-.438,1.082),92),('blink',(-.608,-.006,1.18),(-.395,-.458,1.085),59),('frontal',(-.608,-.006,1.18),(-.395,-.458,1.085),50)]
        scene.cycles.samples=4;scene.render.resolution_percentage=78
    for name,loc,aim,lens in reversed(views):
        for node in ('DriverHead','DriverBody'):
            bpy.data.objects[node].hide_render=name in ['cockpit','turn']
        closed.value=1 if name=='blink' else 0
        steering=bpy.data.objects['Steering']
        angle=-.5 if name=='turn' else 0.
        steering.rotation_mode='QUATERNION'
        steering.rotation_quaternion=(Rx(-.365)@Ry(angle)).to_quaternion()
        arms.data.shape_keys.key_blocks['SteerLeft'].value=abs(angle)*2
        cam.location=loc;cam.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_start=.01
        scene.render.filepath=str(D/f'review/driver/{name}.png')
        bpy.ops.render.render(write_still=True)
