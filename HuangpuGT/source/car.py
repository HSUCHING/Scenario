"""Roadster geometry generator • Blender 5.3 • metres, +Y forward"""
from math import *
import os,sys
from pathlib import Path
import bpy,bmesh
from mathutils import Matrix as M,Vector as V,Euler
D=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def mat(name,c,m=0,r=.4,e=0,coat=0,a=1):
    ma=bpy.data.materials.new(name)
    ma.use_nodes=True
    b=ma.node_tree.nodes.get("Principled BSDF").inputs
    ma.diffuse_color=(*c,a)
    b["Base Color"].default_value=(*c,1)
    b["Metallic"].default_value=m
    b["Roughness"].default_value=r
    b["Coat Weight"].default_value=coat
    b["Coat Roughness"].default_value=.105
    if e:
        b["Emission Color"].default_value=(*c,1)
        b["Emission Strength"].default_value=e
    if a<1:
        ma.surface_render_method='BLENDED'
        b["Alpha"].default_value=a
    return ma
red=mat("Rosso • candy crimson",(.472,.006,.017),.57,.222,coat=.87)
rub=mat("P Zero • tread",(.014,.016,.019),0,.56)
coal=mat("Alcantara",(.012,.015,.019),0,.51)
gap=mat("Obsidian",(.002,.002,.003),0,.57)
carbon=mat("Graphite",(.018,.022,.029),.44,.247,coat=.41)
gloss=mat("Piano lacquer",(.005,.008,.012),.23,.144,coat=.64)
smoke=mat("Tint lens",(.024,.039,.05),.64,.126,coat=.83)
black=mat("Black titanium",(.06,.074,.083),.78,.238)
steel=mat("Anodised",(.18,.19,.2),.82,.285)
silver=mat("Diamond turned",(.61,.65,.68),.89,.171)
ivory=mat("Bone",(.73,.683,.59),.26,.29)
amber=mat("Calipers",(.96,.283,.018),.39,.24,coat=.73)
tail=mat("Stop LED",(1,.009,.002),.22,.24,2)
lens=mat("Ruby glass",(.174,.001,.003),.28,.143,coat=.87)
led=mat("Running LED",(.74,.89,1),.18,.2,3)
glass=mat("Windshield",(.081,.174,.212),.3,.115,a=.136)
tan=mat("Cognac",(.394,.134,.046),0,.433)
suede=mat("Saddle",(.227,.062,.018),0,.509)
thread=mat("Champagne piping",(.73,.432,.238),.13,.387)
ice=mat("Instruments",(.75,.886,1),.13,.353,1.1)
green=mat("Enamel",(.007,.095,.049),.21,.29)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def Rx(a):return M.Rotation(a,3,'X')
def Rz(a):return M.Rotation(a,3,'Z')
def Ry(a):return M.Rotation(a,3,'Y')
def obj(name,data=None):
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    return ob
def empty(name,p,par=None):
    ob=obj(name);ob.parent=par;ob.location=p
    ob.empty_display_size=.086
    return ob
root=empty('Vantage',(0,0,0))
P=root
buckets={}
group='Coachwork'
def push(ma,vs,fs,smooth=True,flip=False):
    v,f,sm,mt,ids=buckets.setdefault((P,group if ma!=glass else 'Glass'),([],[],[],[],[]))
    off=len(v)
    v.extend(vs)
    if ma not in mt:mt.append(ma)
    for face in fs:
        f.append(tuple(off+i for i in (reversed(face) if flip else face)))
    sm.extend([smooth]*len(fs) if isinstance(smooth,bool) else smooth)
    ids.extend([mt.index(ma)]*len(fs))
def finish():
    for (parent,tag),(v,f,sm,mt,ids) in buckets.items():
        me=bpy.data.meshes.new(tag);me.from_pydata(v,[],f)
        for m in mt:me.materials.append(m)
        me.polygons.foreach_set('material_index',ids)
        me.polygons.foreach_set('use_smooth',sm)
        me.update()
        ob=obj(tag,me);ob.parent=parent
        print(tag,len(f),len(v))
def grid(ma,rows,loop=False,flip=False,wrap=False,smooth=True):
    m,n=len(rows),len(rows[0]);fs=[];assert all(len(row)==n for row in rows)
    for j in range(m if wrap else m-1):
        a=j*n;b=((j+1)%m)*n
        for i in range(n if loop else n-1):
            k=(i+1)%n
            fs.append((a+i,a+k,b+k,b+i))
    push(ma,[p for row in rows for p in row],fs,smooth,flip)
def vals(n,a=0,b=1):return [a+(b-a)*i/n for i in range(n+1)]
def angles(n):return vals(n,0,tau)[:-1]
def mix(a,b,t):return a+(b-a)*t
def clip(x):return max(0,min(1,x))
def ramp(x):
    t=clip(x);return t*t*(3-2*t)
def sp(ps,n=4,loop=False):
    a=list(map(V,ps))
    count=len(a)
    if loop:a=[a[-1]]+a+a[:2]
    else:a=[a[0]]+a+[a[-1]]
    seg=[]
    for i in range(1,len(a)-2):
        p,q,r,s=a[i-1:i+3]
        for t in vals(n)[:-1]:seg.append(q+.5*t*(r-p+t*(2*p-5*q+4*r-s+t*(3*(q-r)+s-p))))
    if not loop:seg.append(a[-2])
    return seg
def tube(ma,pts,r,n=7,loop=False,spline=0,up=None):
    a=sp(pts,spline,loop) if spline else list(map(V,pts))
    rows=[]
    for i,p in enumerate(a):
        d=(a[(i+1)%len(a)]-a[i-1]).normalized() if loop or (0<i<len(a)-1) else ((a[1]-p) if i==0 else (p-a[i-1])).normalized()
        if up is None:up=Z if abs(d.z)<.86 else X
        u=d.cross(up).normalized();up=u.cross(d)
        rows.append([p+r*(cos(t)*up+sin(t)*u) for t in angles(n)])
    grid(ma,rows,True,wrap=loop)
    if not loop:
        for k in [0,-1]:push(ma,rows[k],[range(n)],False,k==0)
def disk(ma,p,r,h,d=Z,n=24,r2=None):
    d=d.normalized();q=d.orthogonal().normalized();w=d.cross(q)
    a=[[V(p)+d*j*h*.5+(q*cos(t)+w*sin(t))*rad for t in angles(n)] for j,rad in [(-1,r),(1,r2 or r)]]
    grid(ma,a,True)
    for i in range(2):push(ma,a[i],[range(n)],False,i==0)
def ring(ma,p,r,h,d=Z,n=48,k=6):
    q=d.orthogonal().normalized();w=d.cross(q)
    tube(ma,[V(p)+r*(q*cos(t)+w*sin(t)) for t in angles(n)],h,k,True,up=d)
def sph(ma,p,size,R=M.Identity(3),n=20,k=10):
    grid(ma,[[V(p)+R@V((size[0]*cos(t)*cos(a),size[1]*sin(t)*cos(a),size[2]*sin(a))) for t in angles(n)] for a in vals(k,-pi/2,pi/2)],True)
def box(ma,p,size,b=0,R=M.Identity(3),n=3):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    bmesh.ops.scale(bm,vec=V(size),verts=bm.verts[:])
    if b:bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=min(b,min(size)*.498),segments=n,affect='EDGES',profile=.54)
    bm.verts.index_update()
    push(ma,[V(p)+R@v.co for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces], [max(map(abs,f.normal))<.99999 for f in bm.faces])
    bm.free()
def poly(ma,pts,delta):
    v=list(map(V,pts));w=[p+V(delta) for p in v]
    grid(ma,[v,w],True,smooth=False)
    for j,a in enumerate([v,w]):push(ma,a,[range(len(a))],False,j==0)
def letters(ma,string,p,height,R=Rx(pi/2),spacing=1):
    c=bpy.data.curves.new('temp','FONT')
    c.body=string;c.align_x='CENTER';c.align_y='CENTER';c.space_character=spacing;c.resolution_u=3
    ob=obj('temp',c)
    bpy.context.view_layer.update()
    me=ob.to_mesh();s=height/max(ob.dimensions.y,.001)
    push(ma,[V(p)+R@v.co*s for v in me.vertices],[list(f.vertices) for f in me.polygons],False)
    ob.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(c)
def wing(p,w,R=Rx(pi/2)):
    def pt(x,z,y=0):return V(p)+R@V((x*w,z*w,y*w))
    for s in [-1,1]:
        pts=[pt(s*x,z) for x,z in [(0,-.097),(.187,-.064),(.237,-.035),(.369,-.016),(.47,.049),(.5,.109),(.478,.121),(.15,.103),(.105,.066),(0,.061)]]
        poly(silver,pts,R@Z*.002)
        tube(ivory,pts,w*.006,5,True)
        for i in range(6):tube(steel,[pt(s*(.015+.026*i),-.055+i*.016,.015),pt(s*(.18+.048*i),.100,.015)],w*.004,4)
    box(green,pt(0,.012,.018),(w*.30,w*.068,.002),.0006,R,1)
    letters(ivory,'ASTON MARTIN',pt(0,.012,.033),w*.031,R)
# Cross-section loft. Data columns are longitudinal station, half-width, shoulder, crown.
A=1.3525
ST=[(-2.245,.841,.777,.876),(-2.15,.888,.804,.872),(-2.01,.932,.837,.836),(-1.79,.972,.884,.855),(-1.44,.994,.913,.895),(-1.26,.99,.914,.91),(-1.01,.959,.893,.912),(-.85,.934,.875,.897),(-.53,.907,.84,.849),(-.16,.906,.817,.833),(.26,.91,.815,.818),(.65,.925,.831,.823),(.96,.947,.846,.789),(1.32,.963,.849,.764),(1.58,.957,.826,.729),(1.85,.932,.776,.682),(2.02,.893,.721,.639),(2.16,.838,.658,.601),(2.245,.774,.594,.556)]
def dims(y):
    i=max(0,min(len(ST)-2,sum(y>=p[0] for p in ST)-1))
    p,q,r,s=ST[max(0,i-1)],ST[i],ST[i+1],ST[min(i+2,len(ST)-1)]
    l=r[0]-q[0];t=(y-q[0])/l
    return [mix(q[j],r[j],ramp(t))+t*(1-t)*l*((1-t)*(r[j]-p[j])/(r[0]-p[0])-t*(s[j]-q[j])/(s[0]-q[0])) for j in [1,2,3]]
def bend(y,x):
    return y- .154*ramp((y-1.73)/.515)*abs(x/.82)**3 + .115*ramp((-y-1.76)/.485)*abs(x/.84)**3
def lid(y,x):
    w,h,c=dims(y);u=abs(x)/(w-.092)
    muscle=.041*ramp((y-.57)/.61)+.019*ramp((-y-.86)/.4)
    z=mix(c,h,ramp((u-.55)/.45))-.025*u*u*(1-ramp((u-.59)/.4))
    z+=muscle*exp(-((u-.893)/.15)**2)
    z+=.013*ramp((y-.65)/.5)*exp(-((u-.48)/.08)**2)
    return V((x,bend(y,x),z))
def skin(y,t,s=1):
    w,h,c=dims(y)
    p=lid(y,w-.092)
    w0=w-.044*exp(-(y/.76)**4)
    dz=p.z-.155
    sec=[(p.x,p.z),(p.x+.041,p.z-.012),(w-.018,h-.046),(w-.004,h-.086),(w,h-.12),(w-.007,h-.157),(mix(w,w0,.5)-.014,.155+dz*.608),(w0-.023,.155+dz*.402),(w0-.033,.155+dz*.24),(w0-.026,.155+dz*.145),(w0-.005,.155+dz*.069),(w0,.155+dz*.027),(w0-.013,.155)]
    i=min(11,max(0,int(t)))
    a,b,c,d=[V(sec[j]) for j in [max(0,i-1),i,i+1,min(12,i+2)]]
    t-=i
    x,z=b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
    return V((s*x,bend(y,x),z))
def side(y,z,s=1):
    l,u=0.,12.
    for i in range(13):
        t=(l+u)*.5
        if skin(y,t).z>z:l=t
        else:u=t
    return skin(y,t,s)
arch=.396
def archlow(y):
    d=abs(abs(y)-A)
    return .155 if d>=arch else .345+sqrt(max(0,arch**2-d*d))
def steps(a,b,n):return vals(n,a,b)[:-1]
ys=steps(-2.245,-A-arch,15)
for center in [-A,A]:
    ys+=[center-arch*cos(t) for t in vals(42,0,pi)[:-1]]
    if center<0:ys+=steps(-A+arch,-.85,4)+steps(-.85,.65,27)+steps(.65,A-arch,7)
ys+=vals(15,A+arch,2.245)
for s in [-1,1]:
    for a,b,cabin in [(-2.245,-.85,False),(-.85,.65,True),(.65,2.245,False)]:
        grid(red,[[lid(y,s*x) for x in vals(9 if cabin else 34,.713 if cabin else 0,dims(y)[0]-.092)] for y in ys if a-1e-5<=y<=b+1e-5],flip=s<0)
    for a,b,cut in [(-2.245,-A-arch,0),(-A-arch,-A+arch,1),(-A+arch,A-arch,0),(A-arch,A+arch,1),(A+arch,2.245,0)]:
        rows=[]
        for y in ys:
            if y<a-1e-5 or y>b+1e-5:continue
            z=.345+sqrt(max(0,arch**2-(abs(y)-A)**2)) if cut else .155
            pts=[skin(y,t,s) for t in vals(24,0,12)]
            # Shorten the spans along front and rear wheel openings
            if cut:
                lo,hi=0,12
                for i in range(12):
                    t=.5*(lo+hi)
                    if skin(y,t).z>z:lo=t
                    else:hi=t
                pts=[skin(y,t,s) for t in vals(24,0,t)]
            rows.append(pts)
        grid(red,rows,flip=s<0)
        if cut:
            edge=[side(a,t,s) for t in steps(.155,.345,5)]+[p[-1] for p in rows]+[side(b,t,s) for t in vals(5,.31,.155)]
            tube(red,edge,.008)
            grid(carbon,[edge,[p-X*s*.232 for p in edge]],flip=s>0)
            tube(gap,[p-X*s*.008 for p in edge],.009)
    grid(carbon,[[skin(y,12,s)+V((s*dx,0,dz)) for dx,dz in [(-.08,.05),(.015,.023),(.041,-.009),(.037,-.027),(-.11,-.03)]] for y in vals(24,-.952,.952)],flip=s<0)
    seam=sp([(-.77,.874),(-.827,.679),(-.762,.382),(-.627,.247),(.285,.238),(.513,.287),(.625,.542),(.594,.765),(.563,.81)],6)
    tube(gap,[side(y,z,s) for y,z in seam],.0027,5)
    tube(carbon,[side(y,.72,s) for y in vals(8,-.633,-.456)],.012)
    tube(steel,[side(y,.724,s)+X*s*.011 for y in vals(8,-.617,-.467)],.005)
    # side strake
    sl=sp([(.882,.633),(.778,.662),(.5,.632),(.317,.595),(.659,.561),(.789,.414),(.853,.381)],5,True)
    lip=[side(y,z,s)+X*s*.006 for y,z in sl]
    grid(gloss,[lip,[side(mix(y,.754,.53),mix(z,.594,.53),s)+X*s*.017 for y,z in sl],[side(.754,.594,s)+X*s*.019]*len(sl)],True)
    tube(carbon,lip,.006,6,True)
    tube(silver,[side(y,z,s)+X*s*.022 for y,z in sp([(.87,.57),(.828,.61),(.63,.614),(.36,.596)],4)],.007)
    tube(gap,[lid(y,s*(.46+.145*(2.24-y)/1.6)) for y in vals(32,.65,2.207)],.0025)
    for j in range(6):
        y=1.07+j*.054
        tube(gloss,[lid(y,s*x) for x in vals(10,.254+j*.009,.434-j*.004)],.017,8)
        tube(black,[lid(y,s*x)+.014*Z for x in vals(10,.254+j*.009,.434-j*.004)],.005,6)
box(gap,(0,0,.18),(1.36,4.22,.102),.042)
# Tapered nose and tail
for end in [-1,1]:
    y=end*2.245
    for s in [-1,1]:
        top=[lid(y,s*x) for x in vals(30,0,dims(y)[0]-.092)]
        rows=[top]
        for t in vals(24,.5,12):
            p=skin(y,t,s)
            rows.append([V((p.x*u,bend(y,p.x*u),mix(q.z,p.z,clip(t/4))+(p.z-top[-1].z)*(1-clip(t/4)))) for q,u in zip(top,vals(30))])
        grid(red,rows,flip=s*end>0)
        grid(carbon,[[V((x*s,bend(y,x)+end*d,z)) for d,z in [(-.16,.178),(.02,.176),(.064,.147),(.058,.121),(-.14,.116)]] for x in vals(28,0,abs(rows[-1][-1].x)+.028)],flip=s*end>0)
group='Fascias'
def face(end,x,z,d):return V((x,bend(2.245*end,x)+d*end,z))
def applique(ma,end,pts,d,r=.006,edge=None):
    cx,cz=sum((V(p) for p in pts),V((0.,0.)))/len(pts)
    rows=[[face(end,mix(x,cx,t),mix(z,cz,t),d) for x,z in pts] for t in vals(6)]
    grid(ma,rows,True)
    if r:tube(edge or ma,rows[0],r,7,True)
g=[(0,.511),(.238,.506),(.346,.483),(.404,.451),(.59,.434),(.611,.396),(.543,.261),(.465,.197),(.312,.183),(0,.181)]
def sym(a):return a+[(-x,z) for x,z in reversed(a[1:-1])]
gr=sp(sym(g),6,True)
applique(gap,1,gr,.014,.021,gloss)
tube(silver,[face(1,x,z,.033) for x,z in gr],.0065,7,True)
for i,u in enumerate([.474,.535,.553,.572,.594,.592,.51,.359,.271]):
    z=.211+i*.035
    tube(black,[face(1,x,z,.026) for x in vals(28,-u,u)],.0085)
    tube(steel,[face(1,x,z+.004,.033) for x in vals(28,-u,u)],.0023,5)
for i in range(-14,15):
    x=i*.04
    tube(carbon,[face(1,x,.201+.13*(abs(x)/.59)**8,.021),face(1,x,.49-.071*ramp((abs(x)-.24)/.19),.021)],.005,5)
for s in [-1,1]:
    applique(carbon,1,sp([(x*s,z) for x,z in [(.553,.20),(.653,.397),(.731,.437),(.743,.323),(.716,.212)]],5,True),.013,.009,gloss)
    for i in range(4):
        tube(black,[face(1,s*x,.24+i*.041,.025) for x in vals(6,.613+.016*i,.734)],.009)
    # Headlamps draped over crown of fender
    def head(x,y,h):
        p=lid(y,min(x,dims(y)[0]-.092))
        if x>p.x:
            p=skin(y,(x-p.x)*23)
        return V((s*p.x,p.y,p.z+h))
    outline=sp([(.505,2.151),(.564,2.197),(.671,2.188),(.743,2.127),(.816,1.934),(.802,1.849),(.699,1.846),(.606,1.931)],6,True)
    grid(smoke,[[head(mix(x,.677,u),mix(y,2.016,u),.011+.017*sin(u*pi/2)) for x,y in outline] for u in vals(9)],True)
    tube(gloss,[head(x,y,.01) for x,y in outline],.009,7,True)
    for k in range(2):
        tube(led,[head(x,y,.024) for x,y in sp([(.526+k*.019,2.134-k*.023),(.57,2.168-k*.027),(.658,2.162-k*.028),(.724-k*.009,2.105-k*.036),(.783-k*.023,1.928)],6)],.006)
    for k in range(3):
        p=head(.628+k*.05,2.054-k*.048,.031)
        sph(gloss,p,(.031,.045,.016),Ry(s*.12)@Rx(-.35),14,6)
        tube(led,[p+V((x,0,.016)) for x in [-.021,.021]],.009,8)
wing((0,2.206,.589),.147,Rz(pi)@Rx(.482))
# Ducktail
def aft(x,z,d):return face(-1,x,z,d)
for s in [-1,1]:
    rows=[]
    for x in vals(40,0,.808):
        z=lid(-2.245,min(x,.749)).z-.04*ramp((x-.75)/.058)
        rows.append([aft(s*x,z+dz,d) for d,dz in [(-.11,-.026),(-.059,.002),(.004,.023),(.029,.019),(.034,.002),(.004,-.036),(-.02,-.034)]])
    grid(red,rows,flip=s<0)
    a=sp([(s*x,z) for x,z in [(.003,.731),(.244,.729),(.44,.699),(.675,.695),(.807,.714),(.823,.683),(.75,.592),(.584,.574),(.397,.599),(.264,.67),(.003,.68)]],4,True)
    applique(gloss,-1,a,.016,.006)
    band=sp([(s*x,z) for x,z in [(0,.717),(.212,.717),(.378,.694),(.521,.668),(.698,.674),(.81,.699),(.768,.628),(.664,.597),(.513,.601),(.381,.632)]],6)
    tube(lens,[aft(x,z,.033) for x,z in band],.016,9)
    tube(tail,[aft(x,z,.047) for x,z in band],.0067,8)
    tube(lens,[aft(s*x,.346,.012) for x in vals(12,.57,.79)],.017)
    tube(tail,[aft(s*x,.346,.025) for x in vals(12,.591,.779)],.0045)
wing((0,-2.292,.649),.18)
letters(silver,"A S T O N   M A R T I N",(0,-2.264,.571),.024,spacing=1.05)
box(carbon,(0,-2.253,.429),(.504,.033,.155),.015)
box(black,(0,-2.272,.429),(.469,.013,.124),.005)
letters(ivory,'V A N T A G E',(0,-2.28,.429),.047)
applique(carbon,-1,sp(sym([(0,.283),(.312,.277),(.405,.303),(.752,.297),(.792,.258),(.785,.151),(.695,.114),(0,.108)]),5,True),.025,.013,gloss)
for s in [-1,1]:
    for x in [.504,.657]:
        p=aft(x*s,.219,.044)
        disk(silver,p,.074,.083,-Y,40)
        disk(gap,p-.042*Y,.064,.01,-Y,40)
        ring(black,p-.049*Y,.058,.004,Y,36)
    for x in [.061,.201,.346,.401]:
        poly(gloss,[(s*x,-1.91,.123),(s*x,-2.281,.218),(s*x,-2.322,.132),(s*x,-2.256,.083),(s*x,-2.098,.079)],X*.015)
    tube(black,[aft(x*s,.259,.035) for x in vals(10,0,.349)],.006)
# wheels
for s in [-1,1]:
    for k in [-1,1]:
        hub=V((s*.82,k*A,.351))
        P=empty('Wheel'+('F' if k==1 else 'R')+('R' if s==1 else 'L'),hub,root)
        group='Alloy & tyre'
        w=.144 if k>0 else .156
        def polar(a,r,h=0):return X*s*(w+h)+Y*cos(a)*r+Z*sin(a)*r
        def barrel(ma,prof,n=72):
            grid(ma,[[polar(a,r,x-w) for a in angles(n)] for x,r in prof],True,flip=s<0)
        prof=[(-w+.023,.25),(-w,.274),(-w,.312),(-w+.014,.337),(-w+.037,.348),(-.071,.35),(-.066,.341),(-.058,.341),(-.054,.351),(-.006,.351),(-.003,.34),(.005,.34),(.008,.351),(.06,.351),(.064,.341),(.071,.341),(.075,.35),(w-.024,.348),(w-.01,.338),(w,.317),(w+.001,.296),(w,.275),(w-.01,.267),(w-.03,.255)]
        barrel(rub,prof)
        for a in angles(62):
            for d in [-1,1]:
                tube(gap,[polar(a+u*.039,.349-u**6*.008,d*(.076+.055*u)-w) for u in vals(3)],.0018,4)
        barrel(black,[(-w,.252),(-w,.262),(w,.267),(w+.005,.261),(w,.25),(-w,.25)])
        for r,h,b,m in [(.26,.005,.005,silver),(.279,.001,.002,coal),(.32,.001,.002,coal),(.305,.003,.001,coal),(.247,.001,.002,steel)]:ring(m,polar(0,0,h),r,b,X,72)
        disk(steel,X*s*(w-.081),.213,.021,X,56)
        disk(black,X*s*(w-.061),.112,.04,X,36)
        for a in angles(33):
            for j in range(3):
                disk(gap,polar(a+j*.043,.15+.024*j,-.069),.005,.002,X,6)
        P=root;group='Calipers'
        box(amber,hub+polar(pi if k>0 else 0,.167,-.065),(.091,.09,.219),.033)
        P=next(o for o in root.children if (o.location-hub).length<.0001)
        group='Alloy & tyre'
        for a in angles(10):
            for d in [-1,1]:
                pts=[polar(a+d*da,r,h) for r,da,h in [(.048,.0,-.033),(.131,.055,-.002),(.251,.211,.006),(.255,.321,.001),(.128,.165,-.009),(.056,.256,-.043)]]
                poly(black,pts,-X*s*.028)
                tube(silver,[polar(a+d*da,r,h) for r,da,h in [(.065,.103,-.027),(.126,.108,-.001),(.197,.18,.006),(.248,.239,.009)]],.006,6,spline=2)
        disk(black,polar(0,0,-.043),.076,.043,X,42)
        disk(gloss,polar(0,0,-.02),.04,.014,X,36)
        ring(silver,polar(0,0,-.011),.038,.002,X,36)
        for a in angles(5):disk(silver,polar(a,.056,-.02),.009,.014,X,6)
        wing(polar(0,0,-.01),.061,Rz(-s*pi/2)@Rx(pi/2))
P=root
exec((D/"source/car_cabin.py").read_text())
exec((D/"source/car_finish.py").read_text())
