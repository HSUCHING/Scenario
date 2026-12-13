from pathlib import Path
src=Path('production/R3.py').read_text()
def edit(a,b):
    global src
    assert a in src,a
    src=src.replace(a,b)
def block(a,b,c):
    global src
    i=src.index(a);j=src.index(b,i);src=src[:i]+c+src[j:]
# Deep backdrop rebuilt using four separate photogrammetry meshes. They overlap and
# penetrate the closed mountain massif supporting their broken edges.
edit('for j in range(17):\n        y=-35+10*j+u(-4,4)','for j in range(17):\n        y=-35+10*j+u(-4,4)\n        if y>90:y+=26')
edit('s*u(16,48),u(102,135),-8','s*u(16,48),u(135,157),-8')
edit('crag(3,131,-9,28,17,61,46,53)','crag(3,142,-9,37,22,52,46,53)')
block('    if y>93 and abs(x)<59:','for s in (-1,1):\n    for j in range(17):','')
edit("col('03   雪径", """col('02B   山壁   •   photogrammetry')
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
col('03   雪径""")
# Replace striped clay-like caps by discrete patches, with a break at the nosing
# and an occasional deep accumulation that spans the risers.
block('for i in range(60):\n    y=.4*i+.17','flush(\'融雪 · 迎风阶沿\',True)',"""Ps=random.Random(9958);H=Ps.uniform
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
""")
edit("for i in range(50):\n    y=.4*i+.164","for i in range(50):\n    y=.4*i+.164")
# Curved tapered growth whorls, berry pedicels and old pruning scars.
block('def bough(a,vec,r,d):','for x,y,z,h in [(-4.3',"""twig=random.Random(1793);B=twig.uniform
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
""")
edit("(-4.3,-5,.1,2.21)","(-4.67,-4.79,.1,2.09)")
edit("for j in range(4):bough(V((x,y,z)),V((u(-.77,.77),u(-.4,.4),u(.6,1)*h)),.096,6)","for j in range(5):bough(V((x,y,z)),V((B(-.77,.91),B(-.53,.49),B(.66,1)*h)),B(.054,.105),6)")
edit("tube(b,b+V((0,0,.007)),.004,'火苗',9);tube(b+V((0,0,.006)),b+V((0,0,.019)),.0039,'灰',8)","""ball(b+V((0,0,.003)),(.0036,.0035,.0041),'火苗',12)
    tube(b+V((0,0,.005)),b+V((.001,0,.011)),.00368,'灰',9,.00216)
    for q in range(7):
        ball(b+V((.003*cos(q*4),.003*sin(q*4),.001*q)),(.0014,.0012,.0017),'炭',6)""")
block("node,wire,vol=volume('香烟'",'# Physical flurries',"""# Offset the density field inside three finite volumes, keeping the source fixed.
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
""")
Path('production/build.py').write_text(src)
