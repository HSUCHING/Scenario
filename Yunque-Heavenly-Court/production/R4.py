"""Snowbound • original metric architecture and art direction. Run via Blender --background."""
import os,sys,math,random,time
from math import pi, tau, sin, cos, sqrt, atan, exp
import bpy, bmesh
from mathutils import Vector as V, Matrix, noise as N
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,root+'/production')
from camera import sc,cameras,FPS
ver=int(sys.argv[-1]); draft=ver==0
start=time.time()
def say(*args):print(round(time.time()-start,1),*args,flush=True)
bpy.context.preferences.filepaths.save_version=0
cameras()
R=random.Random(762);u=R.uniform;pick=R.choice
materials={}
def col(name):
    global C
    C=bpy.data.collections.new(name);sc.collection.children.link(C)
def link(obj):C.objects.link(obj);return obj
def mesh(name,verts,faces,mats,ids=None,smooth=False,bevel=0):
    ge=bpy.data.meshes.new(name);ge.from_pydata(verts,[],faces)
    for m in mats:ge.materials.append(materials[m])
    if ids:ge.polygons.foreach_set('material_index',np.array(ids,dtype='i'))
    if smooth:ge.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    if shading:
        attr=ge.attributes.new('Light through paper','FLOAT','POINT')
        for idx,val in shading:attr.data[idx].value=val
        shading.clear()
    ge.update()
    o=link(bpy.data.objects.new(name,ge))
    if bevel:
        mod=o.modifiers.new('磨圆的边 • radius','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.harden_normals=True
    return o
vs=[];fs=[];mi=[];ma=[];shading=[]
def flush(name,sm=False,b=0):
    if not vs:return
    o=mesh(name,vs,fs,ma,mi,sm,b);vs.clear();fs.clear();mi.clear();ma.clear()
    return o
def add(v,f,m):
    a=len(vs);vs.extend(v)
    if m=='灯笼':
        zmin=min(p[2]for p in v);zmax=max(p[2]for p in v)
        atten=.86+.37*math.sin(7*v[0][0]+v[0][1])
        for i,p in enumerate(v):
            z=(p[2]-zmin)/(zmax-zmin)
            shading.append((a+i,atten*(.093+1.36*sin(pi*z)**1.64)*(.92+.08*sin(i*1.4))))

    if m not in ma:ma.append(m)
    k=ma.index(m);fs.extend([tuple(x+a for x in q) for q in f]);mi.extend([k]*len(f))
def box(p,size,m,rot=0):
    x,y,z=p; dx,dy,dz=[w*.5 for w in size]; c=cos(rot);s=sin(rot)
    add([(x+c*i-s*j,y+s*i+c*j,z+k) for k in (-dz,dz) for i,j in [(-dx,-dy),(dx,-dy),(dx,dy),(-dx,dy)]],
      [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def beam(a,b,w,h,m):
    A=V(a);B=V(b);t=(B-A).normalized();r=t.cross(V((0,0,1))).normalized()*w*.5
    if r.length<1e-7:r=V((w*.5,0,0))
    q=t.cross(r).normalized()*(h*.5)
    add([tuple(p+i*r+j*q)for p in [A,B] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def strip(n,k,wrap=False):
    return [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n if wrap else n-1)]
rings={}
def trig(n):
    if n not in rings:rings[n]=[(cos(tau*j/n),sin(tau*j/n)) for j in range(n)]
    return rings[n]
def tube(a,b,r,m,n=8,r2=None,cap=True):
    x,y,z=a;dx,dy,dz=b[0]-x,b[1]-y,b[2]-z
    if dx==dy==0:i,j,k=1,0,0;l,q,h=0,1 if dz>=0 else -1,0
    else:
        d=sqrt(dx*dx+dy*dy);e=sqrt(d*d+dz*dz)
        i,j,k=dy/d,-dx/d,0;l,q,h=dz*dx/d/e,dz*dy/d/e,-d/e
    if r2 is None:r2=r
    v=[(X+rad*(i*c+l*s),Y+rad*(j*c+q*s),Z+rad*(k*c+h*s)) for (X,Y,Z),rad in [(a,r),(b,r2)] for c,s in trig(n)]
    f=strip(n,2,True)
    if cap:f.extend([tuple(reversed(range(n))),tuple(range(n,n+n))])
    add(v,f,m)
def lathe(p,prof,m,n=24,sx=1,sy=1):
    x,y,z=p
    add([(x+r*c*sx,y+r*s*sy,z+h) for h,r in prof for c,s in trig(n)],strip(n,len(prof),True),m)
def ball(p,scale,m,n=10):
    a,b,c=scale
    lathe(p,[(c*sin(pi*(j/(n//2)-.5)),cos(pi*(j/(n//2)-.5))) for j in range(n//2+1)],m,n,a,b)
def path(points,r,m,n=8):
    for a,b in zip(points,points[1:]):tube(a,b,r,m,n,cap=False)
def light(name,p,power,color=(1,.32,.08),radius=.24,target=None,kind='POINT'):
    d=bpy.data.lights.new(name,kind);d.color=color;d.energy=power
    o=link(bpy.data.objects.new(name,d));o.location=p
    if kind=='SUN':d.angle=radius
    elif kind=='AREA':d.shape='DISK';d.size=radius
    else:d.shadow_soft_size=radius
    if target:o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    return o
def shader(tree):
    def node(typ,x,y,**props):
        n=tree.nodes.new(typ);n.location=(x,y)
        for k,v in props.items():setattr(n,k,v)
        return n
    def wire(val,n,socket=0):
        if hasattr(val,'node'):tree.links.new(val,n.inputs[socket])
        else:n.inputs[socket].default_value=val
        return n.outputs[0] if n.outputs else None
    return node,wire
def ramp(n,stops):
    cr=n.color_ramp
    for k,(t,c) in enumerate(stops):
        el=cr.elements[k] if k<2 else cr.elements.new(t);el.position=t;el.color=(*c,1)
    return n
def mat(m,base,rough=.6,metal=0,texture=None,scale=1,bump=.02,glow=0,coord=(1,1,1),weather=.5):
    a=materials[m]=bpy.data.materials.new(m);a.use_nodes=True
    tree=a.node_tree;node,wire=shader(tree);tree.nodes.clear()
    bs=node('ShaderNodeBsdfPrincipled',620,250);out=node('ShaderNodeOutputMaterial',950,240);wire(bs.outputs[0],out)
    a.diffuse_color=(*[min(1,k) for k in base],1)
    wire(rough,bs,'Roughness');wire(metal,bs,'Metallic')
    if glow:wire((*base,1),bs,'Emission Color');wire(glow,bs,'Emission Strength')
    if bump==0:wire((*base,1),bs,'Base Color');return
    geo=node('ShaderNodeNewGeometry',-1310,380)
    vec=node('ShaderNodeVectorMath',-1100,310,operation='MULTIPLY')
    wire(geo.outputs['Position'],vec);p=wire(tuple(t/scale for t in coord),vec,1)
    no=node('ShaderNodeTexNoise',-870,570);wire(p,no);wire(2.75,no,'Scale');wire(6.,no,'Detail');wire(.68,no,'Roughness')
    noise=no.outputs[0]
    var=node('ShaderNodeValToRGB',-590,620)
    ramp(var,[(.22,tuple(b*(1-weather*.93)for b in base)),(.7,tuple(b*(1+weather*.63)for b in base))])
    rgb=wire(noise,var)
    height=noise
    if texture:
        def tex(k,y):
            ti=node('ShaderNodeTexImage',-820,y,projection='BOX',projection_blend=.23)
            ti.image=bpy.data.images.load(root+'/assets/'+texture+'-'+k+'.jpg',check_existing=True)
            if k!='Diffuse':ti.image.colorspace_settings.name='Non-Color'
            return wire(p,ti)
        mix=node('ShaderNodeMixRGB',-215,550,blend_type='MULTIPLY');wire(1.,mix);wire(rgb,mix,1);rgb=wire(tex('Diffuse',200),mix,2)
        height=tex('Displacement',-80)
        mult=node('ShaderNodeMath',-164,-340,operation='MULTIPLY_ADD');wire(tex('Rough',-390),mult);wire(rough*.78,mult,1);wire(.33*rough,mult,2);wire(mult.outputs[0],bs,'Roughness')
    if m in ('岩层','古铜','朱漆','鎏金'):
        if m=='岩层':
            sep=node('ShaderNodeSeparateXYZ',-460,930);wire(geo.outputs['Normal'],sep)
            nd=node('ShaderNodeMath',-280,890,operation='MULTIPLY_ADD');wire(noise,nd,0);wire(1.49,nd,1);wire(sep.outputs[2],nd,2)
            mask=node('ShaderNodeMapRange',0,920);wire(1.392,mask,1);wire(1.724,mask,2);fac=wire(nd.outputs[0],mask);end=(.59,.72,.87,1)
        else:
            mask=node('ShaderNodeMapRange',-75,800);wire(.57 if m=='朱漆' else .512,mask,1);wire(.64,mask,2);fac=wire(noise,mask)
            end={'古铜':(.013,.058,.041,1),'朱漆':(.054,.022,.011,1),'鎏金':(.064,.084,.062,1)}[m]
        mix=node('ShaderNodeMixRGB',280,520);wire(fac,mix,0);wire(rgb,mix,1);rgb=wire(end,mix,2)
    wire(rgb,bs,'Base Color')
    bu=node('ShaderNodeBump',313,-80);wire(.65,bu,'Strength');wire(bump,bu,'Distance');wire(height,bu,'Height');wire(bu.outputs[0],bs,'Normal')
    if m in ('灯笼','窗纸'):
        ink=node('ShaderNodeTexNoise',-341,-816)
        wire(geo.outputs['Position'],ink);wire(21. if m=='灯笼' else 2.75,ink,'Scale');wire(5.,ink,'Detail')
        pigment=node('ShaderNodeValToRGB',-60,-778)
        ramp(pigment,[(.21,(.22,.029,.003)),(.54,(.81,.198,.044)),(.83,(1.,.54,.191))])
        wire(ink.outputs[0],pigment)
        wire(pigment.outputs[0],bs,'Emission Color')
        if m=='灯笼':
            fl=node('ShaderNodeAttribute',-35,-1010,attribute_name='Light through paper')
            intensity=node('ShaderNodeMath',242,-870,operation='MULTIPLY')
            wire(fl.outputs['Fac'],intensity);wire(3.57,intensity,1)
            wire(intensity.outputs[0],bs,'Emission Strength')
            lp=node('ShaderNodeLightPath',574,830)
            tx=node('ShaderNodeBsdfTransparent',884,538);wire((.87,.64,.37,1),tx,0)
            comb=node('ShaderNodeMixShader',1193,381)
            wire(lp.outputs['Is Shadow Ray'],comb);wire(bs.outputs[0],comb,1);wire(tx.outputs[0],comb,2)
            out.location=(1411,242);wire(comb.outputs[0],out)
    if m=='伞纸':wire(.16,bs,'Transmission Weight');wire(.2,bs,'Subsurface Weight')
    if m=='烛蜡':wire(.39,bs,'Subsurface Weight');wire(.022,bs,'Subsurface Scale')
mat('岩层',(.61,.73,.82),.93,0,'rock_face_03',4.6,.38,coord=(1,1,1.4))
mat('雪',(.88,1.04,1.22),.84,0,'snow_02',2.8,.034,weather=.14)
mat('霜',(.62,.77,.98),.76,scale=.44,bump=.007,weather=.17)
mat('夯雪',(.36,.405,.46),.46,0,'snow_02',.87,.022)
mat('墙',(.72,.71,.69),.89,0,'granite_wall',4,.11)
mat('青石',(.65,.67,.7),.74,0,'rock_face_03',1.65,.021)
mat('石板',(.97,.98,1.1),.47,0,'slate_floor_02',3.4,.021)
mat('融水',(.064,.079,.092),.105,.13,scale=.6,bump=.002)
mat('地板',(.51,.33,.22),.41,0,'old_wooden_floor_02',2.7,.018)
mat('檀木',(.51,.28,.174),.52,0,'rough_wood',1.75,.012)
mat('梁',(.44,.22,.129),.57,0,'rough_wood',1.78,.019,coord=(.42,1,2.2))
mat('朱漆',(.325,.042,.018),.42,scale=1.28,bump=.006,coord=(2.9,2.9,.5),weather=.81)
mat('青绿',(.019,.095,.092),.58,scale=.5,bump=.005)
mat('墨瓦',(.022,.035,.043),.385,.09,scale=.6,bump=.015)
mat('古铜',(.17,.089,.041),.47,.72,scale=.19,bump=.00125,weather=.98)
mat('鎏金',(.56,.323,.097),.49,.77,scale=5.65,bump=.025,weather=.83,coord=(1.7,1.7,.51))
mat('黄铜',(.48,.263,.073),.32,.83,scale=.17,bump=.00068)
mat('枝',(.055,.029,.018),.78,scale=1.2,bump=.027)
mat('松',(.012,.035,.024),.72,bump=0)
mat('朱绸',(.39,.018,.012),.56,scale=.27,bump=.0015)
mat('竹',(.46,.207,.066),.49,scale=.3,bump=.002)
mat('伞纸',(.79,.65,.45),.76,scale=.36,bump=.001,weather=.17)
mat('棉纸',(.54,.381,.182),.85,scale=.086,bump=.00025)
mat('炭',(.011,.007,.005),.65,bump=0)
mat('灰',(.195,.167,.144),.94,scale=.022,bump=.0026)
mat('烛蜡',(.36,.024,.011),.48,scale=.21,bump=.0006)
mat('莲台铜',(.31,.18,.069),.56,.67,scale=5.72,bump=.046,weather=.98,coord=(1.6,1.6,.49))
mat('积蜡',(.51,.093,.042),.56,scale=.126,bump=.00057)
mat('熔池',(.16,.019,.007),.13,scale=.068,bump=.00004)
mat('烟垢',(.043,.029,.019),.68,.27,scale=.041,bump=.00024)
mat('素纸',(.62,.474,.305),.83,scale=.042,bump=.00022)
mat('火芯',(1,.61,.16),bump=0,glow=7.25)
mat('焰根',(.081,.19,.45),bump=0,glow=1.71)
mat('焰尖',(1,.213,.009),bump=0,glow=3.78)
mat('火苗',(1,.165,.012),bump=0,glow=3.25)
mat('灯笼',(1,.217,.025),.72,scale=.26,bump=.0015,glow=1.82)
mat('窗纸',(1,.314,.067),.75,scale=2,bump=.0002,glow=.91)
mat('窗影',(.18,.117,.065),.61,bump=0,glow=.35)
mat('雪片',(.82,.92,1),.9,bump=0,glow=.37)
col('01   天光   •   Cold front')
w=sc.world=bpy.data.worlds.new('暮雪 · Snow Field');w.use_nodes=True
tree=w.node_tree;node,wire=shader(tree);tree.nodes.clear()
env=node('ShaderNodeTexEnvironment',-570,0);env.image=bpy.data.images.load(root+'/assets/snow_field.hdr')
mix=node('ShaderNodeMixRGB',-180,0,blend_type='MULTIPLY');wire(1.,mix);wire(env.outputs[0],mix,1);wire((.53,.878,1.27,1),mix,2)
bg=node('ShaderNodeBackground',40,0);wire(mix.outputs[0],bg);wire(1.13,bg,1);wire(bg.outputs[0],node('ShaderNodeOutputWorld',300,0))
light('日光 · 穿云',(-55,-12,67),1.7,(.83,.88,1.),.112,(0,0,0),'SUN')
sc.view_settings.exposure=.51
light('雪地反射补光',(-2,-3,13),1375,(.68,.83,1),15,(0,2,1),'AREA')
def volume(m,density,color,anis=.1):
    a=materials[m]=bpy.data.materials.new(m);a.use_nodes=True;tree=a.node_tree;tree.nodes.clear();node,wire=shader(tree)
    vol=node('ShaderNodeVolumeScatter',300,0);wire((*color,1),vol);wire(density,vol,1);wire(anis,vol,2)
    wire(vol.outputs[0],node('ShaderNodeOutputMaterial',575,0),1)
    return node,wire,vol
volume('寒岚',.0043,(.49,.71,.99),.19)
box((0,40,35),(280,285,118),'寒岚');flush('山岚 • participating medium').display_type='WIRE'
say('materials')
def fnoise(x,y,z=0):
    return N.fractal(V((x,y,z)),.88,2.13,5,noise_basis='PERLIN_NEW')
col('02   峰林   •   winter watershed')
def crag(x,y,z,rx,ry,h,n,k):
    if y>=95 or (n>35 and 25<y<90):n=int(n*2.6);k=int(k*3.1)
    shift=u(-.28,.28);phase=u(0,21);turn=u(-.23,.23)
    v=[]
    for j in range(k):
        t=j/(k-1);r=(1-.34*t**.7-.63*t**13)
        for i,(c,s) in enumerate(trig(n)):
            g=fnoise(c*2+phase,s*2,2*t+phase)
            q=fnoise(c*5+phase,s*5,14*t)
            fracture=fnoise(c*10+phase,s*10,t*9)
            cleft=.039*max(0,1-abs(fracture)*5.9)
            w=r*(1+.25*g+.087*q+.09*sin(8*t+phase)+.027*fracture-cleft+.041*sin(t*54+c*1.5))
            v.append((x+rx*(w*c+shift*t),y+ry*(w*s+turn*t),z+h*(t+.026*g+.009*q)))
    add(v,strip(n,k,True)+[tuple(range(n*(k-1),n*k)),tuple(reversed(range(n)))],'岩层')
for s in (-1,1):
    for j in range(17):
        y=-35+10*j+u(-4,4)
        if y>90:y+=26
        h=u(43,83) if s>0 else u(31,59)
        crag(s*u(39,52),y,-8,u(12,19),u(10,21),h,52,53)
        crag(s*u(72,93),y,-10,u(20,28),u(18,25),u(79,144),44,42)
    for j in range(7):
        crag(s*u(16,48),u(135,157),-8,u(14,25),u(14,23),u(62,117),37,43)
    for j in range(23):
        crag(s*u(7,11),j*1.16,-2,u(2.1,3.1),u(1.3,3.6),j*.46+u(3,6),16,16)
    for j in range(15):
        crag(s*u(22,29),j*6,-3,u(3,8),u(3,7),u(15,34),22,27)
    flush('东岭' if s>0 else '西岭',True)
for j in range(20):
    crag(u(-55,55),u(-90,-54),-10,u(13,31),u(12,26),u(38,95),26,31)
crag(3,142,-9,37,22,52,46,53)
flush('南山与谷底',True)
col('02B   山壁   •   photogrammetry')
def excarp(name,pos,scales,degrees):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=root+'/assets/'+name+'.gltf')
    ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
    ob.scale=scales;ob.rotation_euler.z=math.radians(degrees);ob.location=pos
    for c in list(ob.users_collection):c.objects.unlink(ob)
    link(ob)
    ob['source']='CC0   https://polyhaven.com/a/'+name
    # Give the outcrop physical thickness, into the closed rock behind the summit.
    sub=ob.modifiers.new('山体背衬','SOLIDIFY');sub.thickness=.45;sub.offset=-1;sub.material_offset=1
    sub.material_offset_rim=1;ob.data.materials.append(materials['岩层'])
    m=ob.data.materials[0];tree=m.node_tree;node,wire=shader(tree)
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    original=bs.inputs['Base Color'].links[0].from_socket
    tint=node('ShaderNodeMixRGB',-443,620,blend_type='MULTIPLY')
    wire(1.,tint);wire(original,tint,1);wire((.51,.62,.75,1),tint,2)
    geo=node('ShaderNodeNewGeometry',-1260,1140);sep=node('ShaderNodeSeparateXYZ',-1010,1150);wire(geo.outputs['Normal'],sep)
    micro=node('ShaderNodeTexNoise',-1010,882);wire(geo.outputs['Position'],micro);wire(1.76,micro,'Scale');wire(5.5,micro,'Detail')
    slope=node('ShaderNodeMath',-672,1105,operation='MULTIPLY_ADD');wire(micro.outputs[0],slope);wire(.65,slope,1);wire(sep.outputs[2],slope,2)
    mask=node('ShaderNodeMapRange',-444,1066);wire(.825,mask,1);wire(1.09,mask,2);wire(slope.outputs[0],mask)
    snow=node('ShaderNodeMixRGB',-126,850);wire(mask.outputs[0],snow);wire(tint.outputs[0],snow,1);wire((.64,.734,.86,1),snow,2);wire(snow.outputs[0],bs,'Base Color')
    return ob
excarp('coastal_cliff_02',(1,104,1.1),(2.48,2.08,4.25),-1.9)
excarp('mountainside',(-15.8,109,21),(3.93,3.07,4.62),9)
excarp('namaqualand_cliff_02',(14.1,111,28),(2.37,2.08,4.21),-8.1)
excarp('namaqualand_cliff_01',(25.9,97,9),(3.84,3.01,5.61),-22)
# The backs of the strata are bedded into the ridge.
for j in range(13):
    x=-44+7*j
    crag(x,122+3.6*sin(j),-2,9.4,10.83,43+8*sin(1.43*j),21,26)
flush('背坡与崖根',True)
col('03   雪径   •   steps, meltwater, terraces')
box((0,38,-2),(265,272,3.72),'青石')
box((0,74,5.27),(67,100,10.54),'墙')
for s in [-1,1]:
    for y,z,w in [(7.8,3.65,9.2),(17.3,7.75,9.8),(22.8,10.14,2)]:
        box((s*17.1,y,z/2),(17.7,w,z),'墙')
        box((s*17.1,y,z),(18,w+.28,.18),'雪')
    box((s*21,64,11.25),(15,45,1.75),'墙')
    box((s*21,64,12.15),(15.24,45.2,.19),'雪')
box((0,32,10.62),(24,11,.33),'地板')
box((0,80,13.06),(26,24,4.99),'墙')
for i in range(5):
    box((0,81,15.62+i*.49),(25-i*.6,24-i*.6,.53),'青石')
    box((0,81,15.91+i*.49),(25.12-i*.6,24.12-i*.6,.09),'霜')
for i in range(24):box((0,58.6+i*.401,10.58+.104*i),(13,.41,.21*(i+1)),'青石')
flush('山体驳岸与莲台',False,.042)
# Each footfall is a compressed boot print in the snow surface.
tracks=[]
for i in range(26):
    y=-12.56+i*u(.502,.512)
    tracks.append((.16+.54*sin(y*.65)+(-1)**i*.117,y,u(-.28,.28)))
def snowbase(x,y):
    z=.022+.114*fnoise(x*.94,y*.57)+.021*fnoise(x*7,y*7)
    z+=min(.32,.052*(x-.4)**2)*(.9+.4*sin(y+x))
    near=max(0,1-abs(x-.39-.39*sin(1.67*y))*.8)
    z-=near*.078
    if y>-4:z+=.019*fnoise(x*14,y*9)
    if abs(x)<1.3:
        for cx,cy,t in tracks:
            if abs(cy-y)>.24:continue
            xx=x-cx+(y-cy)*t;yy=y-cy
            d=min((xx/.065)**2+((yy-.044)/.106)**2,(xx/.051)**2+((yy+.094)/.052)**2)
            z+=-.081*exp(-d**2)+.025*exp(-((d-1.41)**2)*2)
    return z
for l,r,count in [(-52,-3,85),(-3,3,300),(3,52,85)]:
    ny=720 if count==300 else 170
    v=[(x,y,snowbase(x,y))for y in np.linspace(-14,.16,ny) for x in np.linspace(l,r,count)]
    add(v,strip(count,ny),'雪');flush('压陷的足迹' if l==-3 else '风吹积雪',True)
box((0,-2,-.129),(4.6,4.48,.135),'石板')
A=random.Random(935).uniform
for j in range(165):
    x,y=A(-1.44,1.41),A(-4,-.15)
    x+=.45*sin(y*1.14)+.41;h=snowbase(x,y)
    w=A(.02,.141)
    ball((x,y,h-.028),(w,A(.022,.089),A(.021,.052)),['夯雪','雪','霜','夯雪','青石'][j%5],8)
for x,y,t in tracks:
    if y>-.16:continue
    h=snowbase(x,y+.04)
    ball((x,y+.04,max(-.064,h+.006)),(.063,.092,.012),'夯雪',14)
    ball((x,y-.093,max(-.065,snowbase(x,y-.093)+.004)),(.047,.044,.011),'夯雪',14)
flush('雪泥 · 门前的压实雪与碎冰',True)
box((0,-32,-.09),(100,36,.25),'雪')
for i in range(60):
    y=.4*i+.2;h=(i+1)*.18
    box((0,y,h/2-.08),(8.4,.4,h+.16),'墙')
    widths=[-4.25,-2.53+u(-.44,.42),u(-1,.8),2.44+u(-.65,.6),4.25]
    for a,b in zip(widths,widths[1:]):
        box(((a+b)/2,y-.018,h-.062+u(-.009,.008)),(b-a-.009,.425,.122),'青石')
    for s in [-1,1]:box((s*4.65,y,h*.5),(1.18,.43,h+.12),'墙')
flush('六十级 • 青石踏步',False,.011)
Ps=random.Random(9958);H=Ps.uniform
for i in range(60):
    y=.4*i;h=(i+1)*.18;centre=.39+.44*sin(y*.61)
    for s in [-1,1]:
        width=H(1.45,3.66)
        if Ps.random()<.17:width=H(.33,1.22)
        rim=H(.025,.124);thick=H(.029,.098)
        v=[];nx=58
        for j in range(10):
            t=j/9
            for k in range(nx):
                r=k/(nx-1)
                xx=4.11-width*r
                yy=y+rim+(.449-rim)*t
                gn=fnoise(xx*1.45+5*s,yy*2.6+1.31*i)
                xx+=r**6*.42*gn
                yy+=max(0,.47-t)*(.071*gn+.021*sin(k*.45+i))
                zz=thick*(1-r**4)+.036*gn+.009*fnoise(xx*14,yy*11)-.026
                if j==0 or k==nx-1:zz=-.022
                v.append((s*xx,yy,h+zz))
        f=strip(nx,10)
        add(v,[q[::-1]for q in f] if s>0 else f,'雪')
for side in [-1,1]:
    for j in range(15):
        i=Ps.randrange(0,56);start=i*.4
        steps=Ps.choice([2,3,4]);w=H(.21,1.06);cx=side*H(2.64,3.49)
        ny=steps*14;nx=34;v=[]
        for k in range(ny):
            t=k/(ny-1);yy=start+steps*t*.4
            for l in range(nx):
                a=l/(nx-1)*2-1;x=cx+w*a+.144*sin(t*4+cx)
                z=.45*yy+.218+.049*fnoise(8*x,yy*4)-.24*a*a-.31*(2*t-1)**6
                v.append((x,yy,z))
        add(v,strip(nx,ny),'雪')
flush('融雪 · 迎风阶沿',True)
wet=random.Random(2347).uniform
for i in range(59):
    Y=.4*i+.2;h=(i+1)*.18
    for j in range(3):
        x=.4+.36*sin(Y*.51)+wet(-1.28,1.28)
        y=Y+wet(-.077,.06)
        a=wet(.128,.42);b=wet(.033,.081)
        v=[(x,y,h+.006)]
        for c,t in trig(22):
            fac=wet(.71,1.2)
            v.append((x+a*c*fac,y+b*t*fac,h+.004))
        add(v,[(0,k+1,(k+1)%22+1)for k in range(22)],'融水')
flush('踏步上的浅水洼')
for i in range(50):
    y=.4*i+.164;h=(i+1)*.18
    for j in range(6):
        x=wet(-2.76,2.68)+.41*sin(y*1.13)
        sy=y+wet(-.08,.08);r=wet(.031,.18)
        ball((x,sy,h+.002),(r,wet(.03,.134),wet(.01,.038)),'雪' if j%3 else '夯雪',8)
    for side in [-1,1]:
        if wet(0,1)>.57:continue
        x=side*wet(1.32,3.12)
        for k in range(10):
            ball((x+wet(-.33,.33),y+wet(-.1,.1),h+.024),(wet(.05,.275),wet(.048,.138),wet(.03,.131)),'雪',8)
flush('残雪和扫雪残堆',True)

for y0,y1 in [(24,26.5),(37.5,68)]:
    box((0,(y0+y1)/2,10.66),(36,y1-y0,.235),'石板')
    nx=142;ny=int((y1-y0)*7)
    v=[]
    for y in np.linspace(y0,y1,ny):
        for x in np.linspace(-16,16,nx):
            z=10.763+fnoise(x*.51,y*.91)*.092+min(.16,.004*x*x)
            v.append((x,y,z))
    add(v,strip(nx,ny),'雪')
flush('前庭残雪',True)
def rail(a,b,num,scl=1):
    a,b=V(a),V(b);delta=(b-a)/num;H=V((0,0,scl))
    for j in range(num+1):
        p=a+delta*j
        for z,w,h,m in [(0,.36,.25,'青石'),(.2,.226,.84,'青石'),(.925,.297,.083,'青石'),(1.016,.266,.058,'霜')]:
            box(p+H*(z+h*.5),(w*scl,w*scl,h*scl),m)
        lathe(p,[(1.06,.08),(1.1,.135),(1.17,.107),(1.3,.026),(1.32,.001)],'青石',10)
        ball(p+H*1.26,(.093,.095,.074),'霜',8)
        if j==num:break
        for z,w,h,m in [(.21,.19,.18,'青石'),(.83,.17,.125,'青石'),(.91,.183,.061,'霜')]:
            beam(p+H*z,p+delta+H*z,w*scl,h*scl,m)
        for q in [.19,.5,.81]:
            btm=p+delta*q+H*.28
            tube(btm,btm+H*.53,.061*scl,'青石',8)
            ball(btm+H*.25,(.088,.088,.115),'青石',8)
for s in [-1,1]:
    rail((s*3.79,0,.18),(s*3.79,24,10.98),15)
    rail((s*3.79,24,10.87),(s*22,24,10.87),11)
    rail((s*6,37.75,10.78),(s*6,58.6,10.78),12)
    rail((s*6,58.6,10.78),(s*6,68.2,15.72),6)
    rail((s*7,68,15.66),(s*13,68,15.66),4)
    flush('寻杖与望柱 • '+str(s),False,.009)
def toro(x,y,z,size,lit):
    s=size
    def profile(points,m):lathe((x,y,z),[(a*s,b*s)for a,b in points],m,8)
    profile([(0,.43),(.1,.43),(.16,.34),(.27,.29),(.3,.21),(.4,.175),(.99,.144),(1.02,.24),(1.16,.45),(1.24,.46),(1.28,.31)],'青石')
    profile([(1.28+.56*i/16,.245+.025*i/16)for i in range(17)],'灯笼' if lit else '窗影')
    for a in [1.318,1.75,1.796]:profile([(a,.275),(a+.023,.275)],'古铜')
    for c,t in trig(6):tube((x+.29*c*s,y+.29*t*s,z+s*1.26),(x+.29*c*s,y+.29*t*s,z+s*1.84),s*.044,'墨瓦',6)
    for r,m in [(0,'青石'),(.086,'雪')]:
        profile([(1.81+r,.34),(1.86+r,.61),(1.91+r,.62),(1.96+r,.39),(2.11+r,.16),(2.16+r,.129)],m)
    profile([(2.21,.1),(2.27,.15),(2.38,.076),(2.51,.001)],'青石')
    ball((x,y,z+s*2.39),(.09*s,.09*s,.081*s),'霜')
    if lit:light('灯龛',(x,y,z+1.52*s),73*s*s,(1,.381,.106),radius=.138*s)
for s in [-1,1]:
    for i in range(5):
        y=.3+i*5.6;toro(4.64*s,y,.45*y+.17,u(.95,1.16),i!=3 or s>0)
    for i in range(5):toro(s*5.3,40+4.35*i,10.8,u(.85,1.06),i!=1)
toro(-3.03,-5.91,.2,1.1,True)
flush('石灯笼 • 不同灯芯与积雪',False,.012)
say('terrain')
def lantern(x,y,z,h,lit,real=False):
    s=h/1.12; p=(x,y,z)
    lathe(p,[(a*s,b*s)for a,b in [(-1.07,.17),(-1.035,.25),(-.924,.31),(-.76,.345),(-.44,.345),(-.28,.3),(-.21,.224),(-.19,.16)]],'灯笼' if lit else '窗影',16)
    for th in [-.79,-.835,-.48,-.44]:
        lathe(p,[(th*s,.348*s),((th+.012)*s,.348*s)],'朱绸',16)
    for a,b in trig(10):
        path([(x+a*r*s,y+b*r*s,z+h*s)for h,r in [(-1.05,.236),(-.923,.314),(-.74,.35),(-.44,.35),(-.284,.31),(-.21,.23)]],.008*s,'檀木',4)
    for h in [-1.057,-.223]:
        tube((x,y,z+h*s-.035*s),(x,y,z+h*s+.037*s),.232*s,'古铜',12)
    tube((x,y,z-.24*s),(x,y,z+.06*s),.025*s,'炭',6)
    tube((x,y,z-1.07*s),(x,y,z-1.43*s),.026*s,'朱绸',6,.053*s)
    if lit and real:light('檐下纸灯',(x,y,z-.69*s),63*s*s,(1,.389,.126),radius=.21*s)
def roof(x,y,z,W,D,rise,hero):
    # Four ruled hip sections converge at the ridge. Eaves are swept on two axes.
    A=W/2;B=D/2;ridge=max(.17,A-.95*B)
    for side in [-1,1]:
        for end in [False,True]:
            def pos(t,v,dz=0):
                if end:xx=side*(ridge*(1-v)+v*A);yy=t*B*v
                else:xx=t*(ridge*(1-v)+A*v);yy=side*B*v
                flare=.34*rise*(abs(t)**4.8)*(v**3.5)
                return (x+xx,y+yy,z+rise*(abs(1-v)**1.87)+flare+dz)
            n=int((D if end else W)*3.6);k=12
            for dz,m in [(0,'墨瓦'),(.114,'雪')]:
                v=[]
                for j in range(k):
                    for i in range(n+1):
                        a=pos(2*i/n-1,j/(k-1),dz)
                        if dz:a=(*a[:2],a[2]+.069*fnoise(a[0]*.85,a[1]*.85,z))
                        v.append(a)
                f=strip(n+1,k)
                if (side==1)!=end:f=[q[::-1]for q in f]
                add(v,f,m)
            for i in range(n):
                ta=2*i/n-1;tb=2*(i+1)/n-1
                for dz,w,h,m in [(-.146,.225,.29,'梁'),(-.33,.17,.09,'青绿'),(.045,.14,.115,'墨瓦')]:
                    beam(pos(ta,1,dz),pos(tb,1,dz),w,h,m)
                if hero or i%2==0:
                    a=pos(ta,.985,-.081);b=pos(ta,1.025,-.095)
                    tube(a,b,.115,'墨瓦',9);tube(b,pos(ta,1.029,-.099),.064,'青绿',8)
                    pts=[pos(ta,j/8,.07)for j in range(1,9)]
                    path(pts,.061,'墨瓦',5)
                    beam(pos(ta,.5,-.185),pos(ta,1,-.214),.134,.12,'檀木')
                if hero and u(0,1)<.7:
                    tx,ty,tz=pos(ta,1.008,-.08)
                    tube((tx,ty,tz),(tx+.008,ty,tz-u(.065,.51)),u(.011,.042),'霜',6,.002)
            if not end:
                for i in [-1,1]:
                    p=[pos(i,j/14,.095) for j in range(15)]
                    a,b,c=p[-1];p.extend([(a+i*.33,b+side*.33,c+.28),(a+i*.55,b+side*.55,c+.81)])
                    path(p,.201,'墨瓦',10);path([(a,b,c+.175)for a,b,c in p],.082,'雪',7)
                    for j in range(4):
                        xx,yy,zz=pos(i,.93-j*.057,.318)
                        ball((xx,yy,zz),(.115,.109,.168),'墨瓦',8)
                        tube((xx,yy,zz+.064),(xx+i*.083,yy+side*.086,zz+.28),.089,'墨瓦',7,.034)
                    tube((a,b,c-.18),(a,b,c-.81),.018,'古铜')
                    lathe((a,b,c-.81),[(-.35,.16),(-.29,.16),(-.22,.11),(-.041,.087),(0,0)],'古铜',12)
                    tube((a,b,c-1.1),(a,b,c-1.39),.024,'古铜')
    tube((x-ridge-.35,y,z+rise+.1),(x+ridge+.35,y,z+rise+.1),.26,'墨瓦',12)
    tube((x-ridge-.35,y,z+rise+.32),(x+ridge+.35,y,z+rise+.32),.105,'霜',10)
    for i in [-1,1]:
        path([(x+i*(ridge+t),y,z+rise+h) for t,h in [(-.42,.18),(.08,.38),(.22,.67),(.18,1.03),(-.1,1.19)]],.14,'墨瓦',9)
    flush('筒瓦、翼角、走兽与覆雪')
def bracket(x,y,z,side,k):
    for i in range(4):
        zz=z-.915+i*.206;ww=(.53+i*.255)*k
        box((x,y+i*.178*side,zz),(ww,.29,.17),('青绿','梁')[i%2])
        for s in [-1,1]:
            box((x+s*ww*.38,y+i*.178*side,zz+.106),(.168,.36,.124),'朱漆' if i<2 else '青绿')
            box((x+s*ww*.38,y+i*.178*side,zz+.17),(.2,.395,.029),'鎏金')
        box((x,y+i*.09*side,zz+.082),(.205,.61+i*.416,.155),'青绿')
def hall(title,x,y,z,w,d,h,n,levels,gate=False):
    col(title)
    for lev in range(levels):
        hero=gate and lev==0
        if lev:
            w*=.855;d*=.9;h*=.89 if lev==1 else .97
        step=w/n; xs=[x-w/2+step*i for i in range(n+1)]
        top=z+h
        box((x,y,z-.053),(w+1.8,d+1.77,.192),'地板' if hero else '梁')
        box((x,y,top-.355),(w+.16,d+.15,.24),'梁')
        for s in [-1,1]:
            yy=y+s*(d*.5+.45)
            for i,xx in enumerate(xs):
                r=.293 if gate else .205
                tube((xx,yy,z+.19),(xx,yy,top-.58),r,'朱漆',20,r*.94)
                lathe((xx,yy,z),[(0,r*1.6),(.19,r*1.6),(.25,r*1.37),(.34,r*1.11),(.4,r*1.18)],'青石',16)
                for a in [.41,h-1.15,h-1.07]:
                    tube((xx,yy,z+a),(xx,yy,z+a+.045),r*1.035,'古铜',16)
                bracket(xx,yy,top,s,1.3 if gate else .9)
                if i==n:continue
                mid=xx+.5*step
                if step>3:bracket(mid,yy,top,s,.87)
                for off,th,dep,m in [(.79,.39,.31,'朱漆'),(1.04,.117,.352,'青绿'),(1.11,.041,.359,'鎏金'),(.23,.135,1.04,'青绿')]:
                    box((mid,yy,top-off),(step,dep,th),m)
                if hero and i==n//2:
                    for a in [-1,1]:lantern(mid+a*(step*.5-.6),yy+s*.53,top-1.09,1.32,True,True)
                    continue
                if i%2==lev%2 or hero:lantern(mid,yy+s*.51,top-1.03,u(.88,1.17),u(0,1)>.16,gate)
                panelY=y+s*(d*.5-.62)
                box((mid,panelY,z+.59),(step,.17,1.2),'檀木')
                box((mid,panelY,top-1.03),(step,.2,1.9),'梁')
                windowMat='窗纸' if u(0,1)>.27 else '窗影'
                for j in range(4):
                    xx2=xx+(j+.5)*step/4
                    box((xx2,panelY,z+h*.5-.35),(step/4-.038,.095,h-2.86),windowMat if u(0,1)>.12 else '窗影')
                    box((xx2-step/8,panelY,z+h*.5),(.102,.23,h),'檀木')
                for j in range(1,16):
                    box((xx+step*j/16,panelY+s*.07,z+h*.5-.35),(.033,.069,h-2.84),'檀木')
                for a in [1,1.15,1.38,(h-.7)/2,h-2.04,h-1.82,h-1.67]:
                    box((mid,panelY+s*.07,z+a),(step,.125,.067),'檀木')
                for a in [-1,1]:
                    xx2=mid+.25*step*a
                    for sign in [-1,1]:
                        beam((xx2-step*.09,panelY+s*.117,z+1.7),(xx2,panelY+s*.117,z+1.7+sign*.36),.041,.045,'檀木')
                        beam((xx2+step*.09,panelY+s*.117,z+1.7),(xx2,panelY+s*.117,z+1.7+sign*.36),.041,.045,'檀木')
            box((x+s*w*.5,y,z+h*.5),(.21,d-1.21,h),'朱漆')
            for q in range(1,5):
                tube((x+s*w/2,y+(q/5-.5)*d,z),(x+s*w/2,y+(q/5-.5)*d,top-.31),.206,'梁',12)
            if hero:
                box((s*step/2,y,z+.62),(.27,d-1.09,1.22),'梁')
                for yy in np.linspace(y-d/2+.69,y+d/2-.69,14):
                    box((s*step/2,yy,z+h*.47),(.26,.1,h*.92),'朱漆')
                for a in [1.23,1.94,3.22,4.54]:
                    box((s*step/2,y,z+a),(.28,d-1.03,.11),'梁')
                box((s*step/2,y,z+h*.55),(.11,d-1.24,h-.8),'窗影')
                for q in range(5):box((0,y+q*1.68-3.36,top-.61),(step,.36,.53),'青绿')
                # Thick, inward-open gate leaves with studded bronze straps.
                a=(s*step*.49,y-d*.5+.14,z);b=(s*(step*.49-(.89 if s<0 else .38)),a[1]+step*.46,z)
                for q in range(10):
                    v=V((0,0,.27+.41*q));beam(V(a)+v,V(b)+v,.22,.404,'朱漆')
                    for r in range(7):
                        p=V(a).lerp(V(b),.084+r*.138)+v
                        ball((p.x-s*.107,p.y,p.z),(.061,.068,.067),'古铜',8)
                for h2 in [.31,1.82,3.81]:beam(V(a)+V((0,0,h2)),V(b)+V((0,0,h2)),.27,.142,'古铜')
        flush('柱架 • 斗拱 • 花格窗 • '+str(lev+1),False,.012 if gate else 0)
        roof(x,y,top,w+(5 if gate else 3.83),d+4.33,(3.05 if gate else 2.34)*(.9**lev),gate)
        z=top+1.07
hall('04   山门   •   华栱与重檐',0,32,10.8,21,8,5.8,3,2,True)
hall('05   西侧藏经阁',-16.7,16.83,7.88,13.4,6.93,4.81,5,3)
hall('06   东侧钟楼',16.9,17.2,7.88,11.6,6.86,5.17,3,2)
hall('07   东庑',17.1,7.02,3.82,12,5.7,4.48,4,1)
hall('08   西庑',-17.4,7.66,3.82,13.6,5.99,4.6,4,1)
for s in [-1,1]:
    hall('09   经阁  '+str(s),s*19.2,62.2+s*2,12.25,13.6,8.76,4.69,5,2 if s==1 else 3)
    hall('10   戒台  '+str(s),s*18.95,80,12.25,9.5,7.43,4.1,3,4 if s==1 else 3)
    hall('11   廊亭  '+str(s),s*18.6,48.1+s*1.9,12.25,9,6.16,4.52,3,1)
say('carpentry')
col('12   莲座与背光   •   CMA 1973.85')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.import_scene.gltf(filepath=root+'/assets/1973.85.glb')
bpy.context.view_layer.update()
objs=[o for o in bpy.context.selected_objects if o.type=='MESH']
coords=[]
for o in objs:
    a=np.zeros(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a)
    arr=a.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation)
    coords.append(arr)
    say('scan',o.name,arr.min(0),arr.max(0))
allv=np.vstack(coords);minimum=allv.min(0);maximum=allv.max(0);scl=30.7/(maximum[2]-minimum[2])
for o,arr in zip(objs,coords):
    o.parent=None;o.matrix_world=Matrix.Identity(4)
    arr=(arr-[(minimum[0]+maximum[0])/2,(minimum[1]+maximum[1])/2,minimum[2]])*scl+[0,81,17.88]
    o.data.vertices.foreach_set('co',np.float32(arr.ravel()));o.data.update()
    o.data.materials.clear();o.data.materials.append(materials['鎏金'] if '.a' in o.name else materials['莲台铜'] if '.c' in o.name else materials['古铜'])
    if '.c' in o.name:
        mod=o.modifiers.new('厚重莲瓣','SOLIDIFY');mod.thickness=.139;mod.offset=.3;mod.use_even_offset=False
    for coll in list(o.users_collection):coll.objects.unlink(o)
    link(o)
    o['Credit']='Seated Buddha, 1973.85, The Cleveland Museum of Art, CC0. Re-scaled and resurfaced.'
for ob in list(bpy.context.selected_objects):
    if ob.type=='EMPTY':bpy.data.objects.remove(ob,do_unlink=True)
col('13   遗伞   •   bamboo, silk thread, mulberry paper')
O=V((-1.41,-6.83,.858));axis=V((-.47,-.76,.586)).normalized();U=axis.cross(V((0,0,1))).normalized();W=axis.cross(U)
def can(t,r,h=0):
    return O+axis*(h+.32*(1-r**1.56))+(U*cos(t)+W*sin(t))*(.871*r)
nr=40
for i in range(nr):
    t=tau*i/nr
    v=[]
    for j in range(13):
        r=.025+.975*j/12
        for k in range(6):
            a=t+tau/nr*k/5;v.append(tuple(can(a,r,-.013*r*sin(pi*k/5)+.003*sin(11*a)*r*r)))
    add(v,strip(6,13),'伞纸')
    path([can(t,j/12,.004) for j in range(13)],.006,'竹',5)
    tube(can(t,0,-.52),can(t,.69),.005,'竹',5)
    path([can(t+tau/nr*k/5,1) for k in range(6)],.008,'朱绸',5)
    ball(can(t,1),(.011,.011,.013),'竹',6)
tube(O-axis*.94,O+axis*.4,.023,'竹',16)
tube(O-axis*1.28,O-axis*.86,.036,'檀木',16)
tube(O+axis*.278,O+axis*.395,.053,'黄铜',18)
for j in range(7):tube(O+axis*(.29+.015*j),O+axis*(.297+.015*j),.056,'朱绸',16)
flush('四十骨 · 搁落的油纸伞',True)
col('14   供案   •   残烛、香灰与经卷')
for x in [.87,2.99]:
    for y in [34.77,35.41]:
        lathe((x,y,10.875),[(0,.113),(.071,.111),(.11,.078),(.18,.062),(.54,.077),(.609,.103),(.694,.106)],'檀木',16)
box((1.93,35.09,11.548),(2.25,.71,.135),'檀木')
for h,d,w,m in [(11.607,.85,.034,'古铜'),(11.651,.913,.076,'檀木'),(11.687,.88,.01,'梁')]:
    box((1.93,35.09,h),(2.44,d,w),m)
for y in [34.641,35.537]:tube((.71,y,11.66),(3.15,y,11.66),.006,'黄铜')
flush('榫卯供案',False,.008)
z0=11.694
cen=(1.61,35.045,z0)
lathe(cen,[(.036,0),(.038,.119),(.056,.161),(.09,.19),(.139,.212),(.181,.217),(.235,.197),(.257,.17),(.271,.173),(.279,.196),(.294,.195),(.299,.183),(.296,.163),(.269,.154),(.198,.179),(.119,.154),(.095,0)],'古铜',88)
for h,r,m in [(.276,.194,'黄铜'),(.291,.195,'黄铜'),(.207,.213,'黄铜'),(.105,.201,'古铜')]:
    lathe(cen,[(h+.003*cos(t),r+.003*sin(t))for t in np.linspace(0,tau,9)],m,80)
for i in range(3):
    t=i*tau/3-.96
    lathe((cen[0]+.128*cos(t),cen[1]+.128*sin(t),z0),[(0,.041),(.013,.046),(.045,.031),(.09,.057),(.12,.052)],'古铜',24)
for sign in [-1,1]:
    path([(cen[0]+sign*(.184+.115*sin(t)-.045*(t/pi)**3),cen[1],z0+.212-.068*cos(t)+.035*sin(t)) for t in np.linspace(0,pi,29)],.018,'古铜',12)
for i in range(54):
    t=tau*i/54
    ball((cen[0]+.218*cos(t),cen[1]+.218*sin(t),z0+.163+.006*sin(9*t)),(.008,.008,.012),'黄铜',8)
ball((cen[0],cen[1],z0+.23),(.171,.171,.056),'灰',46)
lathe(cen,[(.26,.154),(.29,.163),(.293,.176)],'烟垢',82)
for j in range(114):
    r=u(.02,.15);t=u(0,tau);p=V((cen[0]+r*cos(t),cen[1]+r*sin(t),z0+.23+.056*sqrt(1-(r/.171)**2)))
    a=u(.001,.006);ball(p,(a,a,a),pick(['炭','灰','灰']),6)
for i,h in enumerate([.582,.646,.535]):
    a=V(cen)+V((.041*(i-1),.009*i,.25));b=V(cen)+V((.069*(i-1),.019*i,h))
    tube(a,b,.0037,'檀木',10);ball(b+V((0,0,.003)),(.0036,.0035,.0041),'火苗',12)
    tube(b+V((0,0,.005)),b+V((.001,0,.011)),.00368,'灰',9,.00216)
    for q in range(7):
        ball(b+V((.003*cos(q*4),.003*sin(q*4),.001*q)),(.0014,.0012,.0017),'炭',6)
flush('鎏边铜炉 • 灰床与线香',True)
def candle(x,y,H,r,z=z0):
    p=(x,y,z)
    lathe(p,[(0,r*1.99),(.015,r*2),(.023,r*1.83),(.037,r),(.071,r*.64),(.092,r*.67),(.104,r*1.77),(.12,r*2.07),(.137,r*2.11),(.144,r*2.02),(.12,r*.94)],'古铜',32)
    E=random.Random(int((x+y)*4623));e=E.uniform
    phase=e(0,tau);hollow=e(.012,.028)
    layers=[(.11,1.05,0),(.124,1,0),(.132,1.001,0),(.133+H*.42,1,0),(.067+H,1,.16),(.092+H,1,.65),(.107+H,1,1),(.112+H,.978,1),(.114+H,.92,1),(.111+H,.815,.84),(.099+H,.75,.33),(.094+H,.64,0),(.092+H,.001,0)]
    v=[]
    for i,(h0,r0,weight) in enumerate(layers):
        for j,(c,t) in enumerate(trig(88)):
            ang=tau*j/88
            w=r*r0*(1+.017*sin(3*ang-phase)+.019*sin(5*ang+phase))
            delta=hollow*(.4*sin(ang+phase)+.25*cos(2*ang+phase*2)+.116*sin(4*ang-phase))-.012*max(0,-t)
            v.append((x+w*c,y+w*t,z+h0+weight*delta))
    add(v,strip(88,len(layers),True),'烛蜡')
    ball((x,y,z+.094+H),(r*.623,r*.623,.0021),'熔池',42)
    for j in range(14):
        t=u(0,tau);length=u(.012,H*.83);rr=u(.004,.012)
        px,py=x+r*cos(t),y+r*sin(t)
        coeff=e(.33,1)
        v=[]
        for k in range(19):
            g=k/18;ang=t+.093*sin(g*6+j)
            rad=rr*coeff*(.37+.89*g**4+.76*exp(-((g-.081)*12)**2))*(.16 if k==0 else 1)
            for ci,si in trig(9):
                v.append((x+.972*r*cos(ang)+rad*ci,y+.972*r*sin(ang)+rad*si,z+.093+H-length*(1-g)))
        add(v,strip(9,19,True),'积蜡')
    for j in range(11):
        a=e(0,tau);rad=e(1.06,1.69)*r;w=e(.009,.027)
        ball((x+cos(a)*rad,y+sin(a)*rad,z+.133),(w,w*.87,e(.003,.013)),'积蜡',14)
    h=z+.095+H
    tube((x,y,h-.002),(x+.003,y,h+.029),.0025,'炭',12,.0018)
    tilt=e(-.009,.009);height=e(.035,.059)
    flame=[(0,.0008),(.06,.0048),(.18,.0061),(.32,.0068),(.46,.0051),(.68,.0028),(.82,.0014),(1,.00018)]
    for j in range(len(flame)-1):
        add([(x+c*w+tilt*v**1.81+.002*sin(v*5+x),y+s*w+.0015,h+.0215+v*height)for v,w in flame[j:j+2]for c,s in trig(18)],strip(18,2,True),['焰根','火苗','火芯','火芯','焰尖','焰尖','火苗'][j])
    if z==z0:
        l=light('烛光',(x,y,h+.046),5.8,(1,.226,.045),.038)
        for f in range(1,724,4):
            l.data.energy=1.21+u(-.174,.19);l.data.keyframe_insert('energy',frame=f)
for x,y,h,r in [(1.084,35.08,.308,.049),(2.19,35.175,.372,.047),(2.375,35.12,.197,.045),(.91,35.29,.119,.039)]:
    candle(x,y,h,r)
for s in [-1,1]:
    for j in range(4):
        x=s*(2.73+.08*sin(j));y=30.15+j*.835
        tube((x,y,10.85),(x,y,11.72),.063,'古铜',12)
        candle(x,y,u(.14,.39),.054,11.72)
flush('蜡油挂壁 • 残烛长明',True)
for j in range(5):
    y=34.792+.002*j;x=2.25-.019*j;z=z0+.009+j*.014
    mm=pick(['棉纸','棉纸','青绿'])
    roll=.04*j-.07
    for q in range(5):
        box((x+.0012*cos(2*q+j),y+.0016*sin(q),z-.0056+.0028*q),(.42+.0028*cos(j+q),.201+.0042*sin(q),.0024),mm if q in [0,4] else '素纸',roll)
    if j==4:
        for r in range(3):
            v=[]
            for k in range(13):
                for i in range(27):
                    a=(i-13)*.016;b=(k-6)*.016
                    v.append((x+a*cos(roll)-b*sin(roll),y+a*sin(roll)+b*cos(roll),z+.007+.0018*r+(.013+.008*r)*(i/26)**6+.005*((k-7)/7)**4))
            add(v,strip(27,13),'素纸')

for j in range(3):
    p=V((2.54,35.02+j*.12,z0+.07));d=V((.42,u(-.06,.06),.002))
    tube(p,p+d,.062,'棉纸',34)
    for q in [0,.78,.88,1.]:
        tube(p+d*(q-.015),p+d*(q+.015),.065,'朱绸' if q in [.78,.88] else '竹',24)
bead=[];prev=None
for a in np.linspace(0,tau,1001):
    pos=V((1.49+.273*cos(a)+.027*sin(3*a),34.77+.073*sin(a)+.014*cos(4*a),z0+.013))
    if not prev or (prev-pos).length>.026:
        if len(bead)>5 and (bead[0]-pos).length<.022:break
        bead.append(pos);prev=pos
for j,p in enumerate(bead):
    ball(p,(.0124,.0125,.0126),'檀木' if j%13 else '黄铜',18)
path(bead+[bead[0]],.00255,'朱绸',7)
flush('串珠与绳结',True)
A=random.Random(981).uniform
for j in range(171):
    x=A(1.31,1.87);y=A(34.795,35.21);r=A(.0006,.004)
    ball((x,y,z0+.0016),(r,r*.79,r*.52),['灰','炭','灰'][j%3],6)
for j in range(12):
    a=A(0,6.3);b=A(.056,.118);r=A(.002,.014)
    ball((1.084+b*cos(a),35.08+b*sin(a),z0+.0015),(r,r*.9,r*.25),'积蜡',9)
for j in range(55):
    a,b=u(.84,2),u(34.682,34.83);r=u(.001,.006);ball((a,b,z0+.002),(r,r,.002),'灰',6)
flush('经卷、串珠与香尘',False,.001)
light('门内反光',(1.33,33.45,13.5),28,(1,.641,.427),2,(1.56,35,11.8),'AREA')
light('雪地回光',(2.45,36.61,13.6),117,(.61,.81,1),2.64,(1.61,35,12),'AREA')
say('altar')
col('15   炉烟与风雪   •   animated volume')
# Offset the density field inside three finite volumes, keeping the source fixed.
for j,(x,h) in enumerate([(1.541,.582),(1.61,.646),(1.679,.535)]):
    m='香篆 '+str(j)
    node,wire,vol=volume(m,1,(.76,.8,.86),.17)
    tc=node('ShaderNodeTexCoord',-1990,400);split=node('ShaderNodeSeparateXYZ',-1770,460);wire(tc.outputs['Generated'],split)
    X,Y,Z=split.outputs[:3]
    def calc(op,a,b=None,pt=[0]):
        pt[0]+=1
        n=node('ShaderNodeMath',-1480+(pt[0]//5)*208,919-(pt[0]%5)*218,operation=op)
        wire(a,n)
        if b is not None:wire(b,n,1)
        return n.outputs[0]
    timecode=node('ShaderNodeValue',-1790,821)
    for f in range(1,740,24):
        timecode.outputs[0].default_value=-(f-432)*.135
        timecode.outputs[0].keyframe_insert('default_value',frame=f)
    phase=calc('ADD',calc('MULTIPLY',Z,23+1.74*j),timecode.outputs[0])
    drift=calc('MULTIPLY',Z,-.25)
    bend=calc('MULTIPLY',calc('SINE',calc('ADD',phase,1.77*j)),calc('MULTIPLY',Z,.255))
    fold=calc('MULTIPLY',calc('SINE',calc('MULTIPLY',phase,1.99)),calc('MULTIPLY',Z,.094))
    dx=calc('SUBTRACT',calc('SUBTRACT',X,.5),calc('ADD',calc('ADD',drift,bend),fold))
    dy=calc('SUBTRACT',calc('SUBTRACT',Y,.5),calc('MULTIPLY',calc('COSINE',phase),calc('MULTIPLY',Z,.215)))
    dist=calc('SQRT',calc('ADD',calc('MULTIPLY',dx,dx),calc('MULTIPLY',dy,dy)))
    radius=calc('ADD',.0081,calc('MULTIPLY',Z,.107))
    fall=calc('MAXIMUM',0.,calc('SUBTRACT',1.,calc('DIVIDE',dist,radius)))
    age=calc('POWER',calc('SUBTRACT',1.,Z),3.3)
    wire(calc('MULTIPLY',calc('MULTIPLY',age,fall),26.5),vol,1)
    vol.location=(316,190);next(n for n in materials[m].node_tree.nodes if n.type=='OUTPUT_MATERIAL').location=(587,190)
    box((0,0,0),(.67,.56,.546),m);ob=flush(m);ob.display_type='WIRE';ob.location=(x,35.045+.019*j,z0+h+.281)
# Physical flurries: several depth layers, independent drift and fall speeds.
for j in range(7):
    count=4300
    for i in range(count):
        x=u(-20,20);y=u(-13,88);z=u(-1,57)
        if 24<y<39 and abs(x)<13:continue
        r=u(.004,.024)**1.09
        add([(x+r,y,z),(x-r,y,z),(x,y+r,z),(x,y-r,z),(x,y,z-r),(x,y,z+r)],[(0,2,5),(2,1,5),(1,3,5),(3,0,5),(2,0,4),(1,2,4),(3,1,4),(0,3,4)],'雪片')
    o=flush('斜雪 • gust '+str(j))
    fall=u(.53,1.04);drift=u(-.31,.11)
    for f in range(-12,740,12):
        t=f/FPS
        o.location=(drift*t+.263*sin(1.11*t+j),.092*t+.11*cos(1.38*t-j),-t*fall+.092*sin(t*.935+j))
        o.keyframe_insert('location',frame=f)
col('16   松石   •   individual trees')
def pine(x,y,z,H,high):
    lean=u(-.09,.09);depth=u(-.1,.1)
    def C(t):return V((x+lean*t*H,y+depth*t*H,z+H*t))
    tube(C(0),C(1),.026*H,'枝',10,.004*H)
    count=55 if high else 32
    for j in range(count):
        t=.155+.819*j/count;ang=2.4*j+u(-.38,.38)
        direction=V((cos(ang),sin(ang),0));side=V((-sin(ang),cos(ang),0))
        L=u(.19,.39)*H*(1.08-t)**.69
        a=C(t);b=a+direction*L+V((0,0,L*u(-.43,.05)))
        tube(a,b,.007*H,'枝',5,.006)
        for i in range(2 if high else 1):
            mid=a.lerp(b,.47+i*.35);f=1-.4*i
            for s in [-1,1]:
                p=mid+side*s*L*.138*f
                q=p+direction*L*.33*f+side*s*L*.13*f+V((0,0,.041*H))
                tube(p-direction*.27*L*f,q,.031*L*f,'枝',6,.006*L)
                tips=random.Random(int(1e6*(p.x+p.y+p.z)))
                for spr in range(7 if high else 3):
                    stem=p.lerp(q,tips.uniform(-.55,.95))
                    length=L*f*tips.uniform(.17,.35)
                    tip=stem+direction*length*.53+side*length*tips.uniform(-.85,.85)+V((0,0,-length*tips.uniform(.08,.71)))
                    tube(stem,tip,.065*L*f,'松',6,.006*L)
                    if high:
                        for h3 in range(5):
                            origin=stem.lerp(tip,tips.random())
                            needle=origin+V((tips.uniform(-.084,.084),tips.uniform(-.084,.084),tips.uniform(-.122,.023)))*L
                            tube(origin,needle,.013*L,'松',3,.0004,False)
                    if spr%3!=2:
                        crown=stem.lerp(tip,.35)+V((0,0,.036*L*f))
                        ball(crown,(length*.38,length*.29,length*.162),'雪',6)
                k=V((0,0,L*f*.082))
                
                if high:
                    for h2 in range(6):
                        st=p.lerp(q,u(-.31,1))
                        tube(st,st+V((u(-.08,.08)*L,u(-.09,.09)*L,-u(.04,.18)*L)),.009*L,'松',4,.001)
    flush('雪松 • %.1f m'%H,True)
for s in [-1,1]:
    for j in range(7):
        y=1.9+j*3.46+u(-1,1);pine(s*u(6.01,7.74),y,y*.44+.16,u(3.8,8.6),True)
    for j in range(18):
        y=u(39,68);pine(s*u(8.65,13.3),y,10.54,u(3.8,10.1),j<5)
    for j in range(16):
        y=u(17,92);pine(s*u(23,28),y,11,u(7,15),False)
twig=random.Random(1793);B=twig.uniform
def bough(a,vec,r,d):
    bend=V((B(-1,1),B(-1,1),B(-.87,.92))).normalized()*vec.length*B(.061,.219)
    end=a+vec;re=r*B(.48,.74) if d else .00088
    nodes=[];segments=10 if d>=3 else 6
    for i in range(segments+1):
        t=i/segments
        nodes.append(a+vec*t+bend*sin(pi*t)+V((0,0,.022*sin(t*tau)))*min(1,vec.length))
    for i,(p,q) in enumerate(zip(nodes,nodes[1:])):
        r1=r+(re-r)*i/segments;r2=r+(re-r)*(i+1)/segments
        tube(p,q,r1,'枝',8,r2)
        if d>=3 and (q-p).normalized().z<.66 and B(0,1)>.18:
            tube(p+V((0,0,.74*r1)),q+V((0,0,.82*r2)),r1*.52,'雪',6,r2*.48)
    if d<=1:
        if B(0,1)<.35:
            for j in range(twig.choice([1,1,2,3,5])):
                berry=end+V((B(-.039,.046),B(-.034,.036),-B(.019,.086)))
                tube(end,berry,.00132,'枝',5,.00074)
                w=B(.0064,.0166)
                ball(berry,(w,w*.97,w*B(.83,1.26)),twig.choice(['朱绸','朱漆','朱漆','烛蜡']),10)
                ball(berry-V((0,0,w)),(w*.27,w*.27,w*.19),'枝',6)
        if d==0:return
    if d>=2:ball(end,(re*1.23,re*1.18,re*1.15),'枝',8)
    for i in range(twig.choice([2,2,2,3]) if d>=2 else 2):
        origin=nodes[-1] if i==0 else nodes[twig.randint(segments//2,segments-1)]
        angle=V((B(-.77,.77),B(-.73,.76),B(-.4,.83)))
        q=(vec.normalized()*.86+angle).normalized()*vec.length*(B(.57,.84) if i==0 else B(.33,.73))
        bough(origin,q,re*(1 if i==0 else B(.53,.86)),d-1)
for x,y,z,h in [(-4.67,-4.79,.1,2.09),(4.2,-3,.05,1.82),(-5.62,9,4.15,2.5),(-6.99,46,10.74,2.56),(8.2,42,10.8,2.6)]:
    for j in range(5):bough(V((x,y,z)),V((B(-.77,.91),B(-.53,.49),B(.66,1)*h)),B(.054,.105),6)
    flush('寒枝 · 山果',True)
say('wind and trees')
col('17   山门匾额   •   inscription')
box((0,26.932,16.013),(3.54,.154,1.24),'青绿')
for s in [-1,1]:
    box((s*1.744,26.835,16.013),(.089,.079,1.27),'古铜')
    box((0,26.835,16.013+.586*s),(3.54,.077,.067),'古铜')
flush('匾额',False,.018)
font=bpy.data.fonts.load(os.path.expanduser('~/Library/Fonts/Cang Er Jin Kai 03W04.ttf'))
def glyph(txt,p,sz,th,m):
    dat=bpy.data.curves.new('金书','FONT');dat.font=font;dat.body=txt;dat.size=sz;dat.align_x='CENTER';dat.align_y='CENTER';dat.extrude=th;dat.bevel_depth=.004;dat.bevel_resolution=2
    o=link(bpy.data.objects.new('金书 • '+txt,dat));o.location=p;o.rotation_euler.x=pi/2;dat.materials.append(materials[m])
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
glyph('寺   雲   棲',(0,26.834,16.015),.84,.038,'鎏金')
bpy.data.fonts.remove(font)
col('18   冬光   •   practical bounce')
light('大殿反照',(-6,24,14.5),424,(1,.46,.205),6,(0,28,15),'AREA')
light('崖口反光',(18,73,43),11640,(1,.82,.49),8,(0,80,41),'AREA')
say('ready')
sc.render.engine='CYCLES'
sc.cycles.device='GPU'
sc.cycles.samples=16
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.077
sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.cycles.volume_bounces=1
sc.cycles.sample_clamp_indirect=3.7;sc.cycles.sample_clamp_direct=17;sc.cycles.blur_glossy=.67
sc.cycles.use_animated_seed=False
sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.48
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=18
sc.render.filepath='//frames/Pass_'
sc.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type='MATERIAL'
        area.spaces.active.clip_end=1600
for block in (bpy.data.images,bpy.data.materials,bpy.data.curves):
    for data in list(block):
        if data.users==0 and data.name not in ['Render Result','Viewer Node']:block.remove(data)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=root+'/Snowbound_R4.blend',compress=True)
say('SAVED',sc.statistics(bpy.context.view_layer))
