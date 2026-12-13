R.seed(121214)
# 1. Broken windward crust on the tiles and compressed tracks near the rail.
o=obj('雪被 • 风剥瓦槽');g=o.data
bm=bmesh.new();bm.from_mesh(g)
edges=[e for e in bm.edges if e.calc_length()>.19 and -13<e.verts[0].co.x<14 and e.verts[0].co.y<35]
bmesh.ops.subdivide_edges(bm,edges=edges,cuts=2,use_grid_fill=True)
bm.to_mesh(g);bm.free();g.update()
q=xyz(o)
for i,(x,y,z) in enumerate(q):
    if x<-15 or x>14 or y>36:continue
    r=fnoise(x*.756,y*1.63,z*.5)
    h=.076*r+.054*fnoise(x*3,y*2.9,z*.81)+.029*sin(1.71*x+8.3*y)
    q[i,2]+=.027+min(.116,max(-.103,h))
update(o,q)
o.modifiers[0].thickness=.198
# Old snow lip of each landing was the top course of the apron.
o=obj('栈阁补强');q=xyz(o);g=o.data
sel=g.materials.find('霜')
edge=np.unique([v for f in g.polygons if f.material_index==sel for v in f.vertices])
if len(edge):
    pm=duplicate('青石','平台 • 滴水石')
    g.materials[sel]=materials[pm]
    grain(pm,'granite_wall',(.48,.51,.639),.54)
col('65  行旅 • 扫雪窄道与廊灯')
for x,z in [(-20.41,24.08),(-8.94,29.69),(-20.41,35.3),(-8.94,40.91)]:
    for side in (-1,1):
        center=24.56+side*2.84
        for j in range(115):
            dx=u(-1.789,1.789)
            if abs(dx+.035)<.37 and side<0 and u(0,1)<.9:continue
            h=max(.015,.082+.076*sin(3.7*dx+.145*z)+u(-.044,.052))
            ball((x+dx,center+u(-.259,.199),z-.218),(.073+u(.03,.245),u(.121,.403),h+.029),'薄雪 • 迎风',8)
for k in range(3):
    d=1 if k%2==0 else -1
    y=23.23 if k<2 else 25.74
    x=-19.22 if d==1 else -10.13
    for j in range(29):
        z=24.08+5.61*(k+(j+1)/29)
        tx=x+d*9.08*((j+.5)/29)
        # Boot contact, a swept path and a windrow on the outside stringer.
        ty=y-.17+.112*(-1)**j+u(-.048,.048)
        ball((tx,ty,z+.005),(.133,.063,.007),'雪泥 • 湿砂',12)
        for l in range(8):
            ball((tx+u(-.146,.146),ty+pick([-1,1])*u(.082,.232),z+.001),
                 (u(.023,.067),u(.026,.069),u(.007,.018)),pick(['夯雪','融水']),7)
        if j%7<=4:
            ball((tx,y+.712,z+.017),(.184,.192,u(.037,.125)),'薄雪 • 迎风',9)
flush('积雪 • 梯面鞋印与月台残雪',True)
# 2. Two extinguished lamps, three different paper shades. Warm reflected pools on rail.
o=obj('外栈');q=xyz(o);g=o.data
mat('旧纱 • 枣红',(.153,.024,.008),.87,scale=.12,bump=.002)
mat('旧纱 • 余烬',(.286,.064,.011),.693,scale=.163,bump=.002,glow=.39)
gl=g.materials.find('灯笼')
g.materials.append(materials['旧纱 • 枣红']);g.materials.append(materials['旧纱 • 余烬'])
co=np.unique([i for f in g.polygons if f.material_index==gl for i in f.vertices]).reshape(9,90)
for i,idx in enumerate(co):
    point=V(q[idx].mean(0))
    b=min(lanterns,key=lambda l:(l.location-point).length)
    if i in (2,6,0,4):
        for f in g.polygons:
            if f.material_index==gl and idx[0]<=f.vertices[0]<=idx[-1]:
                f.material_index=len(g.materials)-(2 if i in (2,6) else 1)
        b.data.energy=0 if i in (2,6) else 4.6
    else:
        b.data.energy=[9,21,7,63,17,33,5,10,48][i]
        light('梯颊暖光',point+V((.025,.27,-.334)),[9,58,7,87,17,69,5,39,75][i],(1,.289,.052),.159)
obj('02   入云栈').data.shift_y=.026
# 3. A stitched volume with thin individually curled leaves instead of solid page blocks.
paper='冷金笺';cover='靛青 • 经衣';ink='松烟墨';silk='丝线 • 装订'
for name,c0 in [(paper,(.496,.393,.246)),(cover,(.009,.028,.046)),(ink,(.014,.01,.006)),(silk,(.51,.382,.188))]:
    mat(name,c0,.83,scale=.027,bump=.00014,weather=.42)
o=obj('串珠与绳结')
bm=bmesh.new();bm.from_mesh(o.data)
# The original collation is 25 thick boxes plus three open sheets. Preserve the rolls and mala.
bm.verts.ensure_lookup_table()
n0=25*8+27*13*3
assert all(1.8<p.co.x<2.56 and p.co.y<34.98 for p in list(bm.verts)[:n0])
bmesh.ops.delete(bm,geom=list(bm.verts)[:n0],context='VERTS');bm.to_mesh(o.data);bm.free()
col('60  照经 • 连史纸、穿线与木版墨印')
def sheet(a,b,j):
    roll=.041+.0016*j
    X=2.187+a*cos(roll)-b*sin(roll)
    Y=34.786+a*sin(roll)+b*cos(roll)
    rise=(a+.206)/.412;side=(b+.1)/.2
    f=.00061*j+.0031*sin(4.1*rise)*sin(.74+side*1.7)*smooth(j/24)
    curl=.009*smooth((j-61)/15)+.014*smooth((j-72)/6)
    f+=rise**5*(.0012+.0067*j/78+curl*(1.1-.68*side))
    f+=.0016*sin(14*rise+3*side+j*.083)*(j/78)+.0013*side**7
    return V((X,Y,11.695+f))
for j in range(79):
    width=.204+u(-.0032,.0028)
    depth=.098+u(-.0014,.0017)
    pages=[sheet((i/15-1)*width,(h/6-1)*depth,j)for h in range(13)for i in range(31)]
    add(pages,strip(31,13),cover if j in (0,1,38,39,73)else pick([paper,'素纸',paper,paper]))
    if j in (0,38,73):
        line=pages[:31]+[pages[h*31+30] for h in range(1,13)]
        cord(line,.00074,cover,6)
    if j%4==2:
        cord(pages[:31],.0003,'棉纸',5)
book=flush('经叶 • 七十九页',True)
book.modifiers.new('纸厚','SOLIDIFY').thickness=.00024
for h in [-.077,-.038,0,.038,.077]:
    a=sheet(-.174,h,78)+V((0,0,.001))
    b=sheet(-.208,h,78)+V((0,0,.001))
    c=sheet(-.208,h,0);d=sheet(-.174,h,0)
    cord([a,b,c,d,a],.00136,silk,9)
    ball(a,(.00211,.00202,.00146),silk,9)
    if h<.07:cord([a,sheet(-.174,h+.038,78)+V((0,0,.001))],.00091,silk,8)
for x0 in np.linspace(-.159,.181,18):
    cord([sheet(x0,t,78)+V((0,0,.00041)) for t in np.linspace(-.08,.08,13)],.00031,ink,5)
for y0 in (-.08,.08):
    cord([sheet(t,y0,78)+V((0,0,.0004))for t in np.linspace(-.159,.181,44)],.00041,ink,5)
flush('书脊 • 针孔、丝线和界栏',True)
# Typeset a public-domain sutra excerpt as real mesh ink on the curved paper, no texture plane.
font=bpy.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc')
text0='般若波羅蜜多心經  觀自在菩薩行深般若波羅蜜多時照見五蘊皆空度一切苦厄舍利子色不異空空不異色色即是空空即是色受想行識亦復如是舍利子是諸法空相不生不滅不垢不淨不增不減是故空中無色無受想行識無眼耳鼻舌身意無色聲香味觸法無眼界乃至無意識界無無明亦無無明盡乃至無老死亦無老死盡無苦集滅道無智亦無得以無所得故'
curve0=bpy.data.curves.new('临时排字','FONT');curve0.body=text0;curve0.font=font;curve0.resolution_u=1
type0=link(bpy.data.objects.new('临时字模',curve0))
bpy.context.view_layer.update()
inked=bpy.data.meshes.new_from_object(type0.evaluated_get(bpy.context.evaluated_depsgraph_get()))
v=[]
for a,b,c in [p.co for p in inked.vertices]:
    i=math.floor(a)
    t=.171-.02*(i//10)+(a-i-.5)*.0149
    y0=.068-.0152*(i%10)+.0149*b
    v.append(sheet(t,y0,78)+V((0,0,.00052)))
add(v,[tuple(f.vertices)for f in inked.polygons],ink)
flush('刻印 • 般若波羅蜜多心經')
drop(type0);bpy.data.curves.remove(curve0);bpy.data.fonts.remove(font);bpy.data.meshes.remove(inked)
# Non-uniform flame shapes with independent phases, preserving wick attachment.
fire=obj('烛焰 • 十二芯')
flocks={}
for it,pnt in enumerate(xyz(fire)):
    nearest=next((k for k in flocks if np.linalg.norm(pnt[:2]-k)<.041),None)
    if nearest is None:nearest=tuple(pnt[:2]);flocks[nearest]=[]
    flocks[nearest].append(it)
assert len(flocks)==12
for ii,block in enumerate(fire.data.shape_keys.key_blocks):
    q=np.empty((len(block.data),3),'f')
    block.data.foreach_get('co',q.ravel())
    for j,ids in enumerate(flocks.values()):
        p=q[ids];t=(p[:,2]-p[:,2].min())/np.ptp(p[:,2])
        p[:,0]+=t**1.67*(.015*sin(2.782*j)+.006*sin(1.71*j+ii*tau/7))
        p[:,2]+=t*(.014*cos(4.52*j)+.006*sin(4.182*j+ii*tau/14))
        q[ids]=p
    block.data.foreach_set('co',q.ravel())
# 4. Detect real scale islands. Split roots, hammer-polished tips and dull mineral accretions.
patinas=['烟铜 • 藏青','烟铜 • 沥绿','烟铜 • 旧银','烟铜 • 石黑']
for k,(color,r,mt,oxide)in enumerate([
 ((.093,.078,.048),.372,.821,(.014,.039,.033)),
 ((.028,.139,.125),.716,.396,(.039,.111,.089)),
 ((.278,.202,.123),.355,.894,(.103,.082,.051)),
 ((.024,.033,.026),.673,.63,(.037,.018,.008))]):
    fieldfinish(patinas[k],color,r,mt,.21,.005,oxide,(.416,.578))
scale_count=0
for o in group(31).objects:
    if not o.name.startswith('錯甲'):continue
    q=xyz(o);g=o.data;offset=len(g.materials)
    for k in patinas:g.materials.append(materials[k])
    lens=np.empty(len(g.polygons),'i');g.polygons.foreach_get('loop_total',lens)
    indices=np.empty(len(g.loops),'i');g.loops.foreach_get('vertex_index',indices)
    mid=np.empty(len(g.polygons),'i');g.polygons.foreach_get('material_index',mid)
    starts=np.r_[0,lens.cumsum()];j=0
    while j+48<=len(lens):
        iv=indices[starts[j]:starts[j+48]]
        if len(iv)!=192 or iv.max()-iv.min()!=62 or iv[:4].max()-iv.min()!=10:
            j+=1;continue
        patch=q[iv.min():iv.min()+63].reshape(7,9,3)
        x,y,z=patch[3,4]
        t=fnoise(x*.251,y*.341,z*.262)+u(-.357,.357)
        tone=1 if t>.245 else 3 if t<-.29 else 0
        if u(0,1)<.73:mid[j:j+48]=offset+tone
        mid[j:j+8]=offset+3
        if u(0,1)<.47:mid[j+41:j+47]=offset+pick([2,0,0,1])
        # Small asymmetrical losses to the free edge, with embedded root intact.
        if u(0,1)<.21:
            first=R.randrange(1,7)
            patch[-1,first:first+2]=.29*patch[-1,first:first+2]+.71*patch[-2,first:first+2]
        j+=48;scale_count+=1
    g.polygons.foreach_set('material_index',mid)
    update(o,q)
assert scale_count>1000,scale_count
print('SCALES',scale_count,flush=True)
# 5. Follow the actual plaster surface with chipped mineral inlays and raised cloud relief.
col('62  云气 • 石壁凿痕、嵌彩与卷云')
plaster='岩彩 • 石灰底'
grain(plaster,'granite_wall',(.134,.142,.142),.735)
mat('白垩 • 脱彩',(.256,.198,.117),.845,scale=1.57,bump=.037,weather=.938)
mat('石青 • 残绘',(.021,.071,.063),.757,scale=2.1,bump=.063,weather=.734)
mat('石缝 • 积炭',(.038,.022,.011),.791,scale=.81,bump=.029,weather=.76)
o=obj('石青卷壁');g=o.data
p=xyz(o);idx=(82+1)*(96+1)
assert len(p)>2*idx
# Use the front shell alone. Keep geometry projected onto the wall even behind the raised dragon.
walltree=BVHTree.FromPolygons(p[idx:2*idx].tolist(),strip(83,97))
def surf(y,z,off=0.):
    v=walltree.ray_cast((-12,y,z),(-1,0,0),79)[0]
    if v is None:return V((-43.14-.0025*(y-136)**2-.071*z+off,y,z))
    v.x+=off;return v
for i in range(53):
    y=u(104,166);z=u(29,99);d=u(-.54,.54)
    path0=[]
    for j in range(R.randint(9,38)):
        path0.append(surf(y,z,-.024))
        y+=u(-.43,.43)+d;z-=u(.12,.72)
        if y<102 or y>168 or z<13:break
    if len(path0)>3:cord(path0,lambda t:.022+.079*(1-t)**1.19,'石缝 • 积炭',5)
for i,(yy,zz,sz) in enumerate([(136,76,1.6),(154,71,.72),(150,57,1.),(129,52,.74),(151,38,.96),(131,28,1.12),(114,72,.81),(159,87,.93)]):
    for j,(dy,dz,rad,orient) in enumerate([(0,0,5.74,1),(-5,-1,3.77,1),(4,1.8,3.11,-1),(1.4,-3,2.6,1)]):
        for k in range(3):
            pts=[]
            for t in np.linspace(0,1,61):
                theta=orient*(2.36*pi*t+.338*j)
                a=(rad*(.193+.87*t)+.58*k)*sz
                y=yy+sz*dy+a*cos(theta)+.34*sin(18*t)
                z=zz+sz*dz+.593*a*sin(theta)+.15*sin(11*t)
                pts.append(surf(y,z,.036))
            cord(pts,lambda t:(.096+.158*t)*sz,['石青 • 残绘','白垩 • 脱彩',old][k],8)
    # Chisel breaks in the mineral ground near the scroll edges.
    for j in range(32):
        y=yy+u(-8.6,8.6);z=zz+u(-6,6)
        r=u(.08,.57)
        center=surf(y,z,.028)
        v=[center]+[surf(y+r*u(.53,1.24)*c,z+r*u(.23,.77)*s,.016)for c,s in trig(9)]
        add(v,[(0,k+1,(k+1)%9+1)for k in range(9)],pick(['白垩 • 脱彩','石青 • 残绘']))
flush('照壁 • 随形云纹与剥落的岩彩',True)
# Preserve the environment in all ray types. Raise indirect light in the porch and
# recover a little of the cool environment colour in the upper court.
desat=next(n for n in sc.world.node_tree.nodes if n.type=='HUE_SAT')
for f,v in [(1,.647),(360.3,.647),(360.7,1.14),(721,1.14)]:
    desat.inputs['Saturation'].default_value=v
    desat.inputs['Saturation'].keyframe_insert('default_value',frame=f)
light('铜墙映照',(-14,120,62),8870,(1,.816,.579),23,(-37,141,54),'AREA')
light('广场天光',(12,103,36),4670,(.611,.742,1.),25,(14,128,21),'AREA')
