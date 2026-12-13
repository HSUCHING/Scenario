# Fix inherited swept tubes in place. Adjacent cross sections in the historic
# cord() reverse both basis vectors. Detect this by the paired cap topology
# and the sign of the dot product, *before* touching any vertex.
def repair_sweeps(o):
    g=o.data
    ln=np.empty(len(g.polygons),'i')
    g.polygons.foreach_get('loop_total',ln)
    idx=np.empty(len(g.loops),'i')
    g.loops.foreach_get('vertex_index',idx)
    xyz=np.empty((len(g.vertices),3),'f')
    g.vertices.foreach_get('co',xyz.ravel())
    offset=np.r_[0,ln.cumsum()]
    found=0
    for j in np.flatnonzero((ln[:-1]>=5)&(ln[:-1]==ln[1:])):
        n=ln[j];first=idx[offset[j+1]-1];end=idx[offset[j+2]-1]+1
        if end-first<3*n or (end-first)%n or idx[offset[j]]!=first+n-1 or idx[offset[j+1]]!=end-n:continue
        if j<end-first-n or not (ln[j-(end-first-n):j]==4).all():continue
        a=xyz[first:end].reshape(-1,n,3)
        v=a[:,0,:]-a.mean(axis=1)
        if ((v[1:]*v[:-1]).sum(axis=1)<0).mean()<.75:continue
        odd=a[1::2]
        odd[:]=2*odd.mean(axis=1,keepdims=True)-odd
        found+=1
    if found:
        g.vertices.foreach_set('co',xyz.ravel());g.update()
    return found
fixed={}
for c in sc.collection.children:
    if not c.name[:2].isdigit() or int(c.name[:2])<19:continue
    fixed[c.name[:2]]=fixed.get(c.name[:2],0)+sum(repair_sweeps(o)for o in c.objects if o.type=='MESH')
print('REPAIRED SWEEPS',fixed)
def cord(points,r,m,n=8):
    points=list(map(V,points));v=[];axis=V((1,0,0))
    for j,p in enumerate(points):
        tang=(points[min(len(points)-1,j+1)]-points[max(0,j-1)]).normalized()
        if abs(axis.dot(tang))>.999:axis=V((0,0,1))if abs(tang.z)<.9 else V((0,1,0))
        axis=(axis-tang*axis.dot(tang)).normalized()
        b=tang.cross(axis)
        rad=r(j/(len(points)-1))if callable(r)else r
        v.extend([tuple(p+rad*(axis*c+b*s))for c,s in trig(n)])
    add(v,strip(n,len(points),True)+[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))],m)
# Patina follows water flow instead of painting entire scales alternating colours.
for ob in group(31).objects:
    if '錯甲' in ob.name:
        for slot in ob.material_slots:
            if slot.name==bronze: slot.material=materials[jade]
    if ob.name=='含珠':
        ob.scale=(.73,)*3
        ob.location=hp(16.91,0,-.91)*.27+V((0,.2,2.21))
principled('瞳金').inputs['Emission Strength'].default_value=.033
principled('瞳金').inputs['Base Color'].default_value=(.32,.139,.035,1)
polish.render_levels=1
polish.quality=1
polish.use_limit_surface=False
sc.cycles.volume_biased=True
sc.cycles.use_volume_guiding=False
# Gold panels in world metres, shallow cast seams, vertical streaks and a
# narrow band of burnishing on exposed edges.
def cast(m,shine,span):
    n,w=shader(materials[m].node_tree);b=principled(m)
    pos=n('ShaderNodeNewGeometry',-1380,-1500).outputs['Position']
    size=n('ShaderNodeVectorMath',-1170,-1320,operation='MULTIPLY')
    w(pos,size);w((1.12,.87,.69),size,1)
    plate=n('ShaderNodeTexVoronoi',-892,-1304,feature='DISTANCE_TO_EDGE')
    w(size.outputs[0],plate);w(1/span,plate,'Scale');w(.158,plate,'Randomness')
    seam=n('ShaderNodeMapRange',-541,-1240);w(plate.outputs['Distance'],seam)
    w(.001,seam,1);w(.009,seam,2);w(.35,seam,3);w(1.,seam,4)
    mix=n('ShaderNodeMixRGB',238,-1160,blend_type='MULTIPLY')
    w(.68,mix);w(b.inputs['Base Color'].links[0].from_socket,mix,1);w(seam.outputs[0],mix,2)
    w(mix.outputs[0],b,'Base Color')
    bump=n('ShaderNodeBump',575,-1110);w(.32,bump,'Strength');w(.022,bump,'Distance')
    w(seam.outputs[0],bump,'Height');w(b.inputs['Normal'].links[0].from_socket,bump,'Normal')
    w(bump.outputs[0],b,'Normal')
    uv=n('ShaderNodeVectorMath',-1150,-1840,operation='MULTIPLY')
    w(pos,uv);w((.79,.7,.143),uv,1)
    rain=n('ShaderNodeTexNoise',-810,-1810);w(uv.outputs[0],rain);w(.96,rain,'Scale')
    w(4.,rain,'Detail')
    dull=n('ShaderNodeMapRange',-460,-1820)
    w(rain.outputs[0],dull);w(.27,dull,1);w(.75,dull,2)
    w(shine,dull,3);w(shine+.221,dull,4);w(dull.outputs[0],b,'Roughness')
    w(.928,b,'Metallic')
cast('赤金',.149,8.73);cast(lotus,.219,4.3);cast('莲华',.21,5.9)
# Tapered masonry cores become visible between the flanking timber galleries.
col('35  雙闕 • 石肋與朝聖階')
R.seed(351221)
for s in (-1,1):
    X=s*12.65
    for l in range(6):
        y=233.68+l*1.4-[92.,87.,77.,72.,62.,57.][l]*.5
        front=y-4.16
        z=18.73+l*8.36
        w=12.34-l*.847
        back=229.
        box((X,(front+back)/2,z+4.13),(w,back-front,8.66),'墙')
        for h,t,sz,m in [(.32,1.76,.75,'青石'),(1.09,1.26,.71,'玉陛'),(1.48,.71,.24,bronze),(6.14,.51,.26,bronze),(6.41,.74,.27,'青石'),(7.16,1.62,1.21,'青石'),(7.94,2,.43,'玉陛')]:
            box((X,(front+back)/2-t*.38,z+h),(w+t,back-front+t*.76,sz),m)
        for j in range(6):
            for k in (-1,1):
                box((X+k*(w/2-1.18),front-.14,z+1.89+j*.75),(2.19,.84,.733),pick(['青石','青石','墙']))
        for k in (-1,1):
            x=X+k*(w/2-2.49)
            lathe((x,front-.34,z+1.55),[(0,.476),(.47,.51),(.64,.34),(4.16,.39),(4.45,.51),(4.82,.59)],bronze,16)
            beam((x,front-.27,z+5.6),(x,front-1.46,z+7),.4,.43,'梁')
        blockw=w-5.48
        box((X,front-.16,z+3.8),(blockw,.51,4.47),'青金')
        for h0 in (1.93,5.68):
            box((X,front-.48,z+h0),(blockw,.1,.139),gold)
        for k in (-1,1):box((X+k*(blockw/2-.12),front-.48,z+3.8),(.097,.16,3.72),gold)
        ring((X,front-.49,z+3.82),1.04,.096,gold,32,'y')
        for ca,sa in trig(8):
            beam((X+.18*ca,front-.55,z+3.82+.18*sa),(X+1.36*ca,front-.55,z+3.82+1.36*sa),.075,.082,gold)
        for k in range(7):
            x=X+(k/6-.5)*w
            box((x,front-.76,z+6.94),(.49,1.42,.69),'梁')
        if l==5:
            beam((X,front,68),(X,221.8,70.18),w,2.3,'青石')
            box((X,219,69.84),(w+2,11.,1.43),'青石')
        flush(('東' if s==1 else '西')+'闕 • '+str(l+1))
    stairs((s*12.65,177.4,16.76),(s*12.65,184.21,19.39),9.7,15)
    flush('祈福階')
# Wet stone, oil residue and hand-carried objects at the edge of the route.
col('36  宿願 • 行跡與供養')
age('水磨青磚',(.066,.093,.106),(.151,.144,.131),.42,.056,2.42,.034)
age('香油漬',(.029,.019,.012),(.074,.049,.025),.29,.16,.44,.004)
for o in group(21).objects:
    if o.name.startswith('融冰'):
        for slot in o.material_slots:
            if slot.name=='薄冰':slot.material=materials['水磨青磚']
for s in (-1,1):
    for i in range(9):
        x=s*u(4.7,6.85);y=u(109,146)
        for j in range(12):
            ball((x+u(-.31,.31),y+u(-.26,.26),17.942),(u(.045,.219),u(.04,.17),u(.003,.008)),'香油漬',10)
    for y in (113.6,121.4,134.7,143.8):
        if R.random()<.37:continue
        x=s*u(3.39,4.12)
        a=u(-.17,.17)
        for j in range(3):
            box((x,y,17.969+j*.048),(1.386-j*.066,.859-j*.053,.053),['檀木','朱绸','梁'][j],a)
        for j in range(3):
            x1=x+u(-.37,.37);y1=y+u(-.26,.26)
            lathe((x1,y1,18.1),[(0,.094),(.046,.11),(.132,.186),(.159,.186),(.166,.144),(.125,.13),(.105,0)],bronze,24)
            if j%2:
                for k in range(4):ball((x1+u(-.084,.084),y1+u(-.07,.07),18.29),(.062,.061,.054),'朱漆',14)
        for j in range(3):
            tube((x-.27,y+.13+j*.026,18.103),(x+.29,y+.13+j*.026,18.103),.012,'檀木',8)
    flush('供席與殘油 '+str(s))
# A lamp behind a shutter each has its own heat and illumination level.
for c in [group(28),group(33)]:
    for o in c.objects:
        if o.type=='LIGHT':o.data.energy*=u(.6,2.21)
        if o.type!='MESH':continue
        if o.name in ('灯阵 -1 · 3','灯阵 1 · 5'):
            o.location.x=-.66 if '-1' in o.name else .52
        if '灯阵' in o.name or '外阵' in o.name:
            for slot in o.material_slots:
                if slot.name in ['火芯','焰尖','火苗','珠光'] and R.random()<.26:slot.material=materials['焰根']
# Separate the mountain air from broken local vapour, recover cold skylight.
fog.inputs['Density'].default_value=.00124
fog.inputs['Color'].default_value=(.38,.58,.84,1)
for name in ['楼间流云','高空卷云']:
    for n in materials[name].node_tree.nodes:
        if n.type=='MAP_RANGE' and n.inputs[1].default_value>.55:n.inputs[1].default_value=.711
        if n.type=='TEX_NOISE':
            n.inputs['Detail'].default_value=4.6
            n.inputs['Roughness'].default_value=.695
            n.inputs['Scale'].default_value=.123 if name=='高空卷云' else .171
for o in group(34).objects:
    if o.display_type=='WIRE' and o.location.z>145:o.location.x*=1.28
tr=sc.world.node_tree
node,wire=shader(tr)
sky=node('ShaderNodeMixRGB',-86,1360,blend_type='MULTIPLY')
wire(.82,sky);wire(color,sky,1);wire((.141,.634,1.29,1),sky,2)
wire(sky.outputs[0],bg,'Color');wire(.87,bg,'Strength')
sun.rotation_euler=V((-.97,.091,-.68)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=2.62;sun.data.color=(1,.809,.616);sun.data.angle=.045
for ob in sc.objects:
    if ob.name.startswith('长明金身'):ob.data.energy=137000
    if ob.name.startswith('法轮'):ob.data.energy=335000
    if ob.name.startswith('上院 · 云海'):ob.data.energy=23700
sc.view_settings.exposure=.28
