"""Wukang Mansion, forecourt and streets. Blender -b -t 3 -P source/wukang.py.
Local station is distance from start of the Huaihai set; +Y in Blender faces down road.
"""
from pathlib import Path
from collections import defaultdict
from math import sin,cos,tau,pi,ceil,sqrt
from mathutils import Vector
import bpy, random
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
rand=random.Random(1924)
materials={}
groups=defaultdict(lambda:([],[],[]))
palette=dict(Brick="97402d",Brick2="713827",Buff="cfb693",Trim="e4d1ad",Stone="aa977e",
             Mortar="6d6052",Iron="262b2e",Wood="482d22",Zinc="564e46",Roof="40403c",
             Oak="754d34",Patina="3c554c",Glazing="233545",Amber="d79d5c",Ivory="f4e3bf",
             Canvas="84252b",Pine="174538",Wall="e6d4b3",Taupe="b8a890",Coral="b87b5f",
             Pavement="897f70",Curb="aaa596",Road="545150",Stripe="c6c4ad",Lane="ebad34",
             Lantern="fff1a2",Brass="c29345",Berry="be1827",Black="16171a",Topiary="405128",Pot="8a5036")
for m,hx in palette.items():
    a=bpy.data.materials.new("WK_"+m)
    materials[m]=a
    a.use_nodes=True
    p=a.node_tree.nodes['Principled BSDF']
    col=tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(hx))+(1.,)
    a.diffuse_color=col
    p.inputs['Base Color'].default_value=col
    p.inputs['Roughness'].default_value=.19 if m=='Glazing' else (.34 if m in ['Iron','Brass','Zinc','Berry'] else .74)
    if m in ['Glazing','Brass','Iron','Zinc']:p.inputs['Metallic'].default_value=.42
    if m in ['Lantern','Amber']:
        p.inputs['Emission Color'].default_value=col
        p.inputs['Emission Strength'].default_value=3.7 if m=='Lantern' else .43
    if m in ['Brick','Brick2','Stone','Pavement','Road']:
        tile={'Brick':'red_brick_03','Brick2':'red_brick_03','Stone':'stone_tile_wall','Pavement':'granite_tile','Road':'asphalt_02'}[m]
        nodes=a.node_tree.nodes
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(ROOT/('game/Bund_'+tile+'_diff.jpg')),check_existing=True)
        tex.image.name='Wukang_'+tile
        if not tex.image.packed_file:tex.image.pack()
        tex.location=(-490,300)
        a.node_tree.links.new(tex.outputs[0],p.inputs['Base Color'])
def add(m,vs,fs,uv=None):
    v,f,t=groups[group,m]; n=len(v)
    v.extend(vs)
    f.extend([tuple(n+i for i in face) for face in fs])
    if uv:t.extend(uv)
    else:t.extend([(0,0)]*len(vs))
# Clockwise ground plan with a continuous surface coordinate through the curved prow.
R=6.12
angle=2.60
front=R*angle
def mansion(u,d,h):
    a=min(0,max(-angle,u/R-angle))
    ext=u if u<0 else max(0,u-front)
    return (-19.12+(R+d)*cos(a)-ext*sin(a),67-184+(R+d)*sin(a)+ext*cos(a),h)
def line(x,s,side):
    def at(u,d,h):return x+side*d,s-184+side*u,h
    return at
def world(x,s,h):return x,s-184,h
def wall(m,a,b,d,back,l,h,k=1,top=None):
    # Extrude a profile, resampling along curved rails and stone stringcourses.
    pts=[];faces=[];uv=[]
    k=max(k,ceil((b-a)/.57)) if F==mansion and b>0 and a<front else k
    scale={'Brick':2.4,'Brick2':2.4,'Pavement':3.,'Stone':3.8,'Road':6.4}.get(m,3)
    for i in range(k+1):
        u=a+(b-a)*i/k
        for y,z in [(back,l),(d,l),(d+(top or 0),h),(back+(top or 0),h)]:
            pts.append(F(u,y,z));uv.append((u/scale,(y if m in ['Pavement','Road'] else z)/scale))
        if i:
            j=(i-1)*4
            faces+=[(j+l,j+4+l,j+4+(l+1)%4,j+(l+1)%4) for l in range(4)]
    j=k*4
    faces.extend([(0,1,2,3),(j+3,j+2,j+1,j)])
    add(m,pts,faces,uv)
def bar(m,a,b,r,n=6):
    p,q=map(Vector,(a,b));direction=(q-p).normalized()
    ax=direction.orthogonal().normalized()*r;ay=direction.cross(ax)
    add(m, [v+ax*cos(j*tau/n)+ay*sin(j*tau/n) for v in (p,q) for j in range(n)],
        [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
def rail(m,a,b,r,n=5):
    bar(m,F(*a),F(*b),r,n)
def turned(m,x,d,profile,n=8):
    add(m,[F(x+r*cos(j*tau/n),d+r*sin(j*tau/n),h) for h,r in profile for j in range(n)],
        [(n*i+j,n*(i+1)+j,n*(i+1)+(j+1)%n,n*i+(j+1)%n) for i in range(len(profile)-1) for j in range(n)])
def fan(m,pts,d,back):
    n=len(pts)
    if sum(u*pts[(i+1)%n][1]-z*pts[(i+1)%n][0] for i,(u,z) in enumerate(pts))<0:
        pts=list(reversed(pts))
    add(m,[F(u,b,z) for b in (back,d) for u,z in pts],
        [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)])
def frame(x,y,z,w,h,detail,shutters=False):
    a,b=x-w/2,x+w/2
    wall('Wood',a-.05,b+.05,y,y-.16,z-.03,z+h+.04)
    wall('Glazing',a+.047,b-.047,y+.015,y,z+.045,z+h-.034)
    for u in ([.25,.5,.75] if detail else [.5]):
        i=a+u*w;wall('Wood',i-.023,i+.023,y+.062,y+.012,z,z+h)
    for v in ([.32,.63,.82] if detail else [.67]):
        j=z+v*h;wall('Wood',a,b,y+.045,y+.01,j-.019,j+.019)
    if detail:
        for s in [-1,1]:
            q=x+(w*.5+.11)*s
            wall('Buff',q-.055,q+.055,y+.058,y-.17,z-.07,z+h+.125)
            if shutters:
                c=q+s*.25
                wall('Zinc',c-.18,c+.18,y+.083,y,z,z+h)
                for j in range(1,11):
                    u=z+h*j/11;wall('Wood',c-.17,c+.17,y+.101,y+.075,u-.016,u+.016)
        wall('Trim',a-.21,b+.21,y+.13,y-.14,z+h+.044,z+h+.14)
    wall('Trim',a-.21,b+.21,y+.22,y-.19,z-.12,z+.025)
def balcony(x,z,w,deep=True,stone=False):
    a,b=x-w*.5,x+w*.5
    d=.93 if deep else .49
    wall('Stone',a,b,d,-.09,z-.21,z)
    wall('Trim',a-.055,b+.055,d+.046,-.1,z-.118,z+.027)
    for s in [-1,1]:
        u=x+s*(.5*w-.26)
        for k in range(4):
            wall('Buff' if k%2 else 'Stone',u-.13-.014*k,u+.13+.014*k,(.2+k*.16)*(1 if deep else .66),-.04,z-.85+.165*k,z-.675+.165*k)
        for j in range(4):
            v=(j+.5)*d/4
            rail('Iron',(x+s*w/2,v,z),(x+s*w/2,v,z+.89),.023)
        rail('Iron',(x+s*w/2,0,z+.91),(x+s*w/2,d,z+.91),.035)
    if stone:
        wall('Trim',a,b,d+.025,d-.26,z+.76,z+.94)
        for j in range(9):
            u=a+(j+.5)*w/9
            turned('Buff',u,d-.13,[(z,.096),(z+.12,.092),(z+.28,.054),(z+.58,.115),(z+.76,.076)])
    else:
        for dz,r in [(.12,.022),(.74,.022),(.9,.049)]:wall('Iron',a,b,d,d-.05,z+dz-r,z+dz+r)
        count=round(w/.159)
        for j in range(count+1):
            u=a+w*j/count
            rail('Iron',(u,d-.032,z),(u,d-.032,z+.93),.021 if j%3 else .033)
            if deep and j%3==1:
                for side in (-1,1):
                    rail('Iron',(u,d-.03,z+.18),(u+.132*side,d-.03,z+.45),.016,4)
                    rail('Iron',(u,d-.03,z+.74),(u+.132*side,d-.03,z+.45),.016,4)
        if rand.random()<.43:
            wall('Pot',x-.49,x+.49,d-.17,d-.54,z+.12,z+.43)
            for j in range(8):
                u=x-.47+j*.13
                turned('Topiary',u,d-.31,[(z+.34,.10),(z+.51,.19),(z+rand.uniform(.6,.89),.035)],5)
def arch(u,w):
    r=w/2-.39
    floor=.16; spring=3.37
    def point(theta,r):return u+r*cos(theta),spring+r*sin(theta)
    for j in range(18):
        a=pi*j/18;b=pi*(j+1)/18
        fan('Buff',[point(a,r),point(b,r),(u+r*cos(b),5.81),(u+r*cos(a),5.81)],.0,-.9)
        fan('Trim' if j%3 else 'Stone',[point(a+.003,r-.038),point(a+.003,r+.255),point(b-.003,r+.255),point(b-.003,r-.038)],.112,-.012)
    fan('Trim',[(u-.13,spring+r-.125),(u+.13,spring+r-.125),(u+.22,5.66),(u-.22,5.66)],.186,.05)
    for s in [-1,1]:
        a,b=sorted([u+s*r,u+s*w/2])
        wall('Buff',a,b,.01,-.95,floor,5.81)
        for j in range(8):
            k=.2+j*.394
            wall('Stone',a,b,.044,-.035,k,k+.376)
        for z,h,d in [(.16,.34,.126),(.5,.12,.18),(3.22,.12,.14),(3.34,.1,.085)]:
            wall('Trim',a-.06,b+.06,d,-1,z,z+h)
    wall('Mortar',u-w*.5,u+w*.5,-1.65,-2.,.16,5.83)
    frame(u,-1.59,.31,w-.83,4.04,True)
    for z in [1.04,2.83]:wall('Brass',u-r,u+r,-1.45,-1.6,z,z+.053)
    for s in (-.85,.85):
        rail('Iron',(u+s,-.6,4.79),(u+s,-.6,3.92),.021)
        turned('Lantern',u+s,-.6,[(3.53,.03),(3.62,.147),(3.93,.116),(4.,.03)])
F=mansion
for i,(a,b,count) in enumerate([(-72,0,16),(0,front,4),(front,front+117,26)]):
    group=['West wing','Rounded bow','Huaihai arcade'][i]
    width=(b-a)/count
    wall('Brick',a,b,-.02,-3,5.8,27.07)
    wall('Stone',a,b,0,-3,5.75,9.5)
    wall('Roof',a,b,.29,-4.5,27.03,30.16,top=-1.85)
    wall('Zinc',a,b,-1.48,-3.3,30.1,30.32)
    for h,th,d,m in [(5.62,.28,.17,'Stone'),(5.91,.19,.4,'Trim'),(6.08,.23,.22,'Stone'),(9.33,.18,.29,'Trim'),(9.52,.23,.11,'Buff'),(16.21,.13,.085,'Buff'),(23.11,.18,.10,'Buff'),(26.24,.24,.21,'Trim'),(26.65,.26,.46,'Buff'),(26.91,.16,.68,'Trim'),(27.07,.08,.71,'Zinc')]:
        wall(m,a,b,d,-.58,h,h+th)
    for j in range(count):
        u=a+width*(j+.5)
        arch(u,width)
        detail=i==1 or (i==2 and j<22) or (i==0 and j>count-5)
        for k in range(6):
            z=6.3+k*3.4
            on=(i==1 and j in [1,2]) or (i!=1 and j%3!=1 and (k<5 or j%2))
            frame(u,.036,z+(.14 if on else .62),1.84 if on else 1.69,2.48 if on else 1.97,detail,not on and detail)
            if on:balcony(u,z+.04,2.92 if i==1 else 2.68,detail,k==0)
        for k in range(5):
            pos=u+width*(k-2)/5
            wall('Trim',pos-.103,pos+.103,.439,.012,26.32,26.71,top=.083)
        if j%2 or i==1:
            wall('Buff',u-1.05,u+1.05,-.23,-2.,27.28,29.82)
            wall('Zinc',u-1.18,u+1.18,-.07,-2.,29.81,30.06)
            frame(u,-.145,27.49,1.37,1.98,False)
        if not j%4:wall('Brick2',u-.5,u+.5,-2.31,-3.52,28.,31.42)
        if j%4==0:
            wall('Iron',u-width*.5,u-width*.5+.085,.076,.01,6.11,26.34)
            for z in range(7,26,3):wall('Zinc',u-width*.5-.034,u-width*.5+.13,.121,0,z,z+.081)
    wall('Stone',a,b,2.15,-1.75,.01,.145)
# Opaque roof deck and party walls bridge the two runs.
group='Roof and courtyard'
a=mansion(-72,-1,26.97); b=mansion(front+117,-1,26.97)
u=[mansion(-72,-1,26.97)]+[mansion(front*i/24,-1,26.97) for i in range(25)]+[b,(a[0],b[1],a[2])]
add('Roof',u,[tuple(range(len(u)))])
add('Brick2',[(a[0],a[1],0),a,u[-1],(a[0],b[1],0)],[(0,1,2,3)])
wall('Pavement',-72,front+117,4.37,-.31,.018,.14,40)
wall('Curb',-72,front+117,4.44,4.19,.0,.157,40)
# Terraces of late 1920s shop houses. Recesses, glazed bays, striped canvas,
# projecting balconies, rooftop coping and the occasional tiled hip.
def terrace(x,s,side,n,storeys,i):
    global F
    F=line(x,s,side) if side else lambda u,d,h:world(x-.86*u+.51029*d,s+.51029*u+.86*d,h)
    w=4.24
    b=n*w/2
    top=4.49+3.31*storeys
    m=['Wall','Brick2','Coral','Wall','Brick','Taupe'][i%6]
    wall(m,-b,b,-.23,-12.,.16,top)
    wall('Roof',-b,b,-.38,-12.1,top,top+.34)
    wall('Trim',-b,b,.12,-.7,top-.22,top+.06)
    wall('Stone',-b,b,.18,-.6,4.03,4.48)
    wall('Trim',-b,b,.25,-.49,4.31,4.47)
    if i%3==0:wall('Brick2',-b,b,0,-6.5,top+.17,top+2.05,top=-4.4)
    for j in range(n):
        a=-b+j*w
        u=a+w/2
        style=['Pine','Canvas','Patina','Wood','Oak'][i%5]
        wall('Stone',a,a+.32,.135,-.44,.16,4.17)
        wall('Trim',a-.05,a+.365,.186,-.12,.23,.82)
        frame(u,-.18,.3,3.32,3.37,False)
        for k in [-1,1]:wall('Iron',u+k*1.05-.028,u+k*1.05+.028,-.008,-.21,.25,3.7)
        wall(style,a+.28,a+w,.08,-.28,3.32,4.01)
        wall('Brass',a+.27,a+w,.104,-.1,3.91,3.969)
        if (j+i)%3 or n==4:
            stripes=9 if i%2 else 1
            for k in range(stripes):
                l=a+.35+(w-.39)*k/stripes;h=l+(w-.39)/stripes
                ma='Ivory' if k%2 else style
                wall(ma,l,h,1.34,1.26,2.84,3.36,top=-1.253)
                wall(ma,l,h,1.35,1.28,2.62,2.858)
        if i%2==0 and j%2:
            for t in [-1,1]:turned('Pot',u+1.36*t,.74,[(.18,.18),(.66,.245),(.69,.27)])
            for t in [-1,1]:turned('Topiary',u+1.36*t,.74,[(.64,.12),(1.12,.38),(1.85,.03)])
        for k in range(storeys):
            z=4.58+k*3.31
            deep=(i+j+k)%4==0
            frame(u,-.151,z+(.24 if deep else .65),1.88,2.43 if deep else 1.93,False)
            for side in [-1,1]:
                outside=u+side*1.18
                wall('Zinc' if i%2 else 'Trim',outside-.146,outside+.146,-.066,-.25,z+.57,z+2.65)
            wall('Trim',u-1.23,u+1.23,-.018,-.3,z+2.63,z+2.77)
            if deep:balcony(u,z+.06,2.77,False,False)
            if i%3==1:wall('Trim',a,a+.26,-.053,-.31,z-.14,z+3.17)
        if j%2==1:wall('Brick2',u-.7,u+.7,-2.2,-3.2,top,top+2.2)
for side in (-1,1):
    for i in range(-4,22):
        s=i*25.44+2
        if side==1 and 23<s<196:continue
        group='Shopfront %d %02d'%(side,i//4)
        terrace(-side*(14.15+rand.random()*.64),s,side,6,rand.choice([2,2,3,3,4]),i+side)
group='City blocks'
for side in [-1,1]:
    for j in range(30):
        x=side*rand.uniform(51,75);s=j*24-65
        if side<0 and 60<s<173:continue
        F=line(x,s,1)
        h=rand.uniform(12,34)
        wall(rand.choice(['Taupe','Brick2','Wall']),-10,10,0,-15,0,h)
        wall('Roof',-10.1,10.1,.1,-15.1,h,h+.41)
        for k in range(3,int(h)-2,3):
            for j in [-8,-4,0,4,8]:wall('Glazing',j-1.06,j+1.06,.05,-.11,k,k+1.72)
# Street grid and road markings.
group='Huaihai Road'
F=line(0,0,1)
wall('Road',-200,800,115,-115,-.15,0)
for side in [-1,1]:
    for a,b in ([(-160,23),(184,620)] if side<0 else [(-160,620)]):
        F=line(0,0,1)
        l,h=sorted([side*8.54,side*15.23])
        wall('Pavement',a,b,h,l,0,.142)
        l,h=sorted([side*8.43,side*8.72])
        wall('Curb',a,b,h,l,0,.16)
        for j in range(a,b,2):wall('Mortar',j,j+.019,h,l,.159,.164)
    x=side*8
    wall('Stripe',-80,510,x+.06,x-.06,.002,.004)
    for j in range(-40,520,7):
        if any(abs(j-p)<5 for p in [43,60,178,246,337]):continue
        wall('Stripe',j,j+3,side*4.12+.071,side*4.12-.071,.002,.004)
    wall('Lane',-80,510,side*.149+.058,side*.149-.058,.001,.004)
for s in [44,60,183,252,332]:
    for i in range(22):
        l=-8.14+i*.75;wall('Stripe',s-1.83,s+1.83,l+.41,l,.005,.007)
    for side in [-1,1]:
        x=side*4.12
        wall('Stripe',s+side*2.53,s+side*2.76,x+3.79,x-3.79,.003,.006)
for side in [-1,1]:
    for j in range(20,440,26):
        if side<0 and j in [46,72]:continue
        x=side*8.88
        bar('Iron',world(x,j,.14),world(x,j,6.37),.092,10)
        bar('Patina',world(x,j,.14),world(x,j,1.25),.174,10)
        bar('Brass',world(x,j,1.16),world(x,j,1.24),.185,9)
        bar('Iron',world(x+.78,j,5.8),world(x-.78,j,5.8),.083)
        for k in [-.73,0,.73]:
            h=6.31 if k==0 else 5.89
            turned('Lantern',j,x+k,[(h,.083),(h+.08,.183),(h+.43,.247),(h+.58,.12),(h+.64,.015)],12)
            turned('Iron',j,x+k,[(h+.46,.255),(h+.65,.084),(h+.76,.014)],12)
    for j in range(12,399,4):
        if side<0 and 23<j<60:continue
        x=side*8.89
        bar('Iron',world(x,j,.15),world(x,j,.93),.072)
        bar('Brass',world(x,j,.72),world(x,j,.77),.076)
    for j in [16,80,111,148,199,232,277,301,358]:
        x=side*10.56
        for k in range(5):wall('Oak',j-.95,j+.95,x+k*.103,x+k*.103-.082,.52,.579)
        for k in [-.78,.78]:
            wall('Iron',j+k-.055,j+k+.055,x+.42,x-.05,.14,.547)
        for k in range(3):wall('Oak',j-.95,j+.95,x+.5*side+.058,x+.5*side,.68+k*.124,.78+k*.124)
        for k in [-.78,.78]:wall('Iron',j+k-.042,j+k+.042,x+.5*side+.029,x+.5*side-.041,.16,1.02)
# Streets and gateposts on the far side of the fork.
F=line(-27,0,1)
wall('Pavement',-65,41,17,-90,.01,.144)
wall('Buff',-65,36,4,-66,.14,2.63)
wall('Trim',-65,36,4.13,3.5,2.65,2.84)
for j in range(-5,37,5):
    wall('Stone',j-.23,j+.23,4.19,3.49,.15,3.12)
    wall('Trim',j-.295,j+.295,4.26,3.45,3.11,3.22)
# Return along the opposite edge of Wukang Road, around the fork.
for j in range(5):
    group='Wukang cross street %02d'%j
    u=12.72+25.44*j
    terrace(-24.-.86*u,42.+.51029*u,0,6,[3,4,3,2,5][j],j+1)
    wall('Pavement',-12.72,12.72,4.55,-1,.0,.144)
    wall('Curb',-12.72,12.72,4.65,4.44,.0,.16)
    wall('Stripe',-12.72,12.72,11.18,11.06,.002,.006)
    wall('Lane',-12.72,12.72,11.47,11.34,.002,.006)
# Articulated end wall visible from Huaihai Road.
group='Corner townhouse'
F=lambda u,d,h:world(-24.+.86*d+.51029*(u-6),42.-.51029*d+.86*(u-6),h)
wall('Brick',-5.99,5.99,.08,-.2,.14,14.42)
for z in [3.87,4.38,7.31,10.63,14.29]:
    wall('Trim',-6,6,.31,-.2,z,z+.19)
for u in [-4.12,0,4.12]:
    for k in range(4):
        z=[.48,5.,8.29,11.63][k]
        frame(u,.13,z,2.33,1.97 if k else 2.83,False)
        wall('Trim',u-1.37,u+1.37,.39,.11,z-.17,z+.03)
        wall('Stone',u-1.41,u+1.41,.45,.09,z+(2. if k else 2.83),z+(2.22 if k else 2.98))
        if k==2:balcony(u,z-.19,2.91,True,False)
    wall('Pine',u-1.58,u+1.58,1.38,.04,3.02,3.53,top=-.95)
    wall('Pine',u-1.58,u+1.58,1.38,1.29,2.88,3.03)
# Close the long street vistas with successive layers of midrise neighbours.
group='Distant courtyard'
for x,s in [(-103,102),(-108,132),(-86,172),(-73,210)]:
    terrace(x,s,1,7,5,4)
for x,s,sgn in [(0,-115,1),(0,590,-1)]:
    for j in range(-2,3):
        F=lambda u,d,h:world(x+25*j+sgn*u,s+sgn*d,h)
        height=17+5*(j%4)
        wall('Wall',-12,12,0,-10,0,height)
        for z in range(2,height-1,3):
            for u in range(-10,12,4):wall('Glazing',u-.9,u+.9,.09,-.1,z,z+1.68)
        wall('Zinc',-12.1,12.1,.18,-10.2,height,height+.5)
# Export one surface per material and city block.
for (block,m),(verts,faces,uv) in groups.items():
    name=block+' | '+m
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces);mesh.update()
    mesh.materials.append(materials[m])
    if m in ['Brick','Brick2','Road','Pavement','Stone']:
        import numpy as np
        i=np.empty(len(mesh.loops),dtype=np.int32)
        mesh.loops.foreach_get('vertex_index',i)
        mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(uv,dtype='f')[i].ravel())
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
print('WUKANG',len(groups),sum(len(v) for v,f,t in groups.values()),'vertices')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'art/Wukang.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'game/Wukang.glb'),export_format='GLB',export_yup=True)
