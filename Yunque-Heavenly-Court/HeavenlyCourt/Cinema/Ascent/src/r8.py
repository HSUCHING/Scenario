# R8 | bring life to the mountain façade and protect clear air at the threshold.
R.seed(81324)
col('51  初霁 • 挑台、望柱与分水檐')
# 1. Match the cantilever to the shape of the slope. Continue two splayed supports through
# each landing, and restrain the ends with braces into the building behind.
for x,z0,dep in [(-8.94,10.72,18.97),(-20.41,10.72,13.36)]:
    for j in range(13):
        w=4.47-.104*j
        box((x,24.54,z0+.335+j*.67),(w,3.69-.067*j,.661),pick([slate,slate,stone,'玄石1']))
    for z,w,h in [(12.1,4.6,.36),(18.74,3.65,.64),(19.43,3.71,.73)]:
        box((x,24.54,z),(w,w*.83,h),stone)
    for stage in range(2):
        top=(29.69 if x>-12 else 24.08)+stage*11.22
        low=19.79 if not stage else top-11.22
        for d in [-1,1]:
            tx=x+1.16*d
            for side in [-1,1]:
                y=24.56+1.48*side
                tube((tx,y,low),(tx,y,top-.41),.376,wood,18,.319)
                lathe((tx,y,low),[(0,.635),(.27,.646),(.4,.49),(.69,.48),(.78,.36)],stone,16)
                for j in range(4):
                    box((tx,y,top-1.89+.4*j),(.896+j*.294,1.19+j*.32,.377),[wood,'梁','青绿',wood][j])
                beam((tx,y,top-3.49),(tx-.94*d,y,top-.94),.219,.355,'梁')
            for j in range(2 if top-low>9 else 1):
                a=low+j*(top-low)*.5+.52;b=low+(j+1)*(top-low)/(2 if top-low>9 else 1)-.97
                beam((tx,23.02,a),(tx,26.17,b),.265,.317,wood)
                beam((tx,26.11,a),(tx,23.1,b),.261,.276,'梁')
            beam((tx,26.1,top-.63),(tx,32.48,top-4.37),.39,.49,'梁')
        for s in (-1,1):
            beam((x-1.55,24.56+s*1.54,top-1.04),(x+1.55,24.56+s*1.54,top-1.04),.42,.504,'青绿')
        for j in range(4):
            box((x,24.56,top-1.07+.25*j),(3.37+j*.371,5.32+j*.251,.243),[red,wood,'梁','霜'][j])
flush('栈阁补强 • 斜撑、条石与抱头梁',False,.021)
# Track higher, looking over the west eaves and then up the gully.
setcam('02   入云栈',121,144,(2.04,-1.4,8.23),(-5.88,17.1,30.14),(-7.3,27.1,23.11),(-22.61,36.15,43.4))
obj('02   入云栈').data.lens=21.4
# 2. Redistribute small snow caps using their actual vertex islands.
def vertex_slots(o,names):
    g=o.data;v=np.empty(len(g.loops),'i');g.loops.foreach_get('vertex_index',v)
    idx=np.empty(len(g.polygons),'i');g.polygons.foreach_get('material_index',idx)
    counts=np.empty(len(g.polygons),'i');g.polygons.foreach_get('loop_total',counts)
    mask=np.repeat(np.isin(idx,[s for s,m in enumerate(g.materials) if m.name in names]),counts)
    return np.unique(v[mask])
rng=np.random.default_rng(785)
for o in group(16).objects:
    if not o.name.startswith('雪松'):continue
    ids=vertex_slots(o,['雪'])
    if not len(ids) or len(ids)%24:continue
    q=xyz(o);p=q[ids].reshape(-1,24,3);c=p.mean(axis=1,keepdims=True)
    plume=np.clip(.83+.34*np.sin(c[:,:,0]*3+c[:,:,2]*.76)+rng.uniform(-.52,.26,(len(p),1)),.093,1.32)
    p=c+(p-c)*np.stack((plume*1.33,plume*.99,plume*.84),axis=2)
    p[:,:,2]-=.019*(1-plume)
    q[ids]=p.reshape(-1,3);update(o,q)
for o in group(3).objects:
    if not o.name.startswith('寻杖'):continue
    ids=vertex_slots(o,['霜']);q=xyz(o)
    for band in np.split(ids,np.where(np.diff(ids)!=1)[0]+1):
        if len(band)<35:continue
        b=band[-40:];p=q[b].copy();c=p.mean(0)
        p=c+(p-c)*[u(.66,1.42),u(.62,1.52),u(.22,1.14)]
        p[:,2]+=u(-.045,.008);q[b]=p
    update(o,q)
# Eave snow sits on fitted tiles. Build the lip from actual outer perimeter segments,
# without distributing identical spheres over the slope.
for c in sc.collection.children:
    if c.name[:2] not in ('04','05','06','07','08','19','20'):continue
    for o in c.objects:
        if not o.name.startswith(('筒瓦','翼角与檐铃')):continue
        ids=vertex_slots(o,['雪']);q=xyz(o)
        if len(ids)<22:continue
        p=q[ids];cx,cy=p[:,:2].mean(0)
        dist=np.linalg.norm(p[:,:2]-[cx,cy],axis=1)
        lo=p.min(0);hi=p.max(0)
        for dim in (0,1):
            for direction in (-1,1):
                outside=(lo if direction==-1 else hi)[dim]
                edge=p[np.abs(p[:,dim]-outside)<.26]
                if len(edge)<8:continue
                other=1-dim
                lo1=edge[:,other].min();hi1=edge[:,other].max()
                if hi1-lo1<3:continue
                samples=np.linspace(lo1,hi1,int((hi1-lo1)*4.3))
                track=[]
                for k,a in enumerate(samples):
                    closest=edge[np.argmin(np.abs(edge[:,other]-a))]
                    anchor=V(closest);anchor[dim]=outside;anchor[other]=a
                    anchor.z+=.051
                    track.append(anchor)
                for i,p0 in enumerate(track[1:-1],1):
                    p0.z=.3*track[i-1].z+.4*p0.z+.3*track[i+1].z
                ribbon=[]
                for i,p0 in enumerate(track):
                    h=.158+.067*sin(i*.64)+.052*sin(i*.37)+u(-.026,.034)
                    for inward,dz in [(-.016,-.087),(-.108,-.032),(-.087,h*.68),(.059,h),(.266,h*.74),(.48,.024),(.496,-.091),(.086,-.112)]:
                        p1=p0.copy();p1[dim]-=inward*direction;p1.z+=dz
                        ribbon.append(p1)
                    if u(0,1)<.168:
                        a=p0.copy();a[dim]+=.052*direction
                        tube(a,a+V((u(-.026,.026),0,-u(.147,.841))),u(.021,.065),'霜',7,.003)
                ff=strip(8,len(track),True)
                # Cross-section normal must point away from the snow.
                if (dim==0)==(direction<0):ff=[q0[::-1] for q0 in ff]
                add(ribbon,ff,'雪边')
flush('屋面 • 沿瓦当滚落的厚雪和冰凌',True)
# Tread runoff, crushed snow and damp scuffs, at the sum of the current risers.
mat('雪泥 • 湿砂',(.052,.039,.026),.338,scale=.073,bump=.003,weather=.86)
for i in range(43):
    y=.4*i+.2
    for lane in (.68,-1.01):
        x=lane+.108*(-1)**i+u(-.04,.04)
        h=(i+1)*.18+.006
        for j in range(9):
            ball((x+u(-.078,.078),y+u(-.13,.12),h+u(0,.006)),(u(.018,.071),u(.028,.065),.005),pick(['雪泥 • 湿砂','融水','夯雪']),8)
        for j in range(24):
            off=pick([-1,1])
            ball((x+off*u(.08,.25),y+u(-.176,.178),h),(u(.009,.067),u(.006,.062),u(.003,.013)),pick(['雪','雪泥 • 湿砂','夯雪','融水']),7)
flush('雪泥 • 两道行迹与融水',True)
# 3. Move dark panels into lit bays, plus recessed timber and bamboo sun blinds.
for c in sc.collection.children:
    if c.name[:2] not in ('04','05','06','07','19','20'):continue
    for o in c.objects:
        if o.type!='MESH':continue
        g=o.data
        ids=[j for j,m in enumerate(g.materials) if m.name.startswith(('雪纸','窗影','窗纸'))]
        if not ids:continue
        slots=[materials['雪纸 • '+str(i)] for i in range(3)]+[materials['窗纸']]
        count=len(g.materials)
        for m in slots:g.materials.append(m)
        for face in g.polygons:
            if face.material_index in ids:
                x,y,z=face.center
                r=sin(1.99*math.floor(x/2.8)+.53*math.floor(y/2.3)+.93*math.floor(z/4.87))
                face.material_index=count+(0 if r<-.21 else 1 if r<.4 else 2 if r<.82 else 3)
for x,y,z,w,h in [(-6.22,26.4,22.26,2.34,2.09),(2.91,26.4,22.26,2.74,1.15),(-3.57,26.58,27.46,2.76,1.81),(5.8,26.52,27.46,2.64,.94),(-2.1,27.03,32.87,2.96,2.31),(2.55,27.03,32.87,2.7,1.52)]:
    for j in range(round(h/.083)):
        beam((x-w/2,y,z-.083*j),(x+w/2,y,z-.083*j+.031),.045,.056,pick(['竹','檀木','梁']))
    for off in [-.4,0,.4]:tube((x+off*w,y-.04,z),(x+off*w,y-.04,z-h),.021,'檀木',6)
    tube((x-w*.52,y,z-h),(x+w*.52,y,z-h),.079,'竹',12)
flush('楼上 • 半卷竹帘与绳')
# 4. Surface weathering and restraint of the projecting relief. A stratified mineral wash
# under the dragon, and finer leaf on the figure exposed to rain from the west.
col('53  石胎 • 伏龙龛')
def wash(m,clouds,streaks,width,amount):
    b=principled(m)
    n,w=shader(materials[m].node_tree)
    geo=n('ShaderNodeNewGeometry',-1354,-3170)
    v=n('ShaderNodeVectorMath',-1093,-2930,operation='MULTIPLY')
    w(geo.outputs['Position'],v);w((1,1,.32),v,1)
    no=n('ShaderNodeTexNoise',-841,-3000)
    w(v.outputs[0],no);w(width,no,'Scale');w(7.,no,'Detail');w(.632,no,'Roughness');w(.69,no,'Distortion')
    a=n('ShaderNodeMapRange',-411,-3100)
    for j,x in enumerate((no.outputs[0],.423,.623,.04,amount)):w(x,a,j)
    mix=n('ShaderNodeMixRGB',-180,-3140)
    w(a.outputs[0],mix);w(b.inputs['Base Color'].links[0].from_socket,mix,1)
    color=n('ShaderNodeValToRGB',-533,-3609)
    ramp(color,[(.318,clouds),(.655,streaks)])
    w(no.outputs[0],color);w(color.outputs[0],mix,2);w(mix.outputs[0],b,'Base Color')
    f=n('ShaderNodeMapRange',380,-3410)
    for i,h in enumerate((no.outputs[0],.377,.592,.22 if m=='赤金' else .286,.71)):w(h,f,i)
    w(f.outputs[0],b,'Roughness')
wash('岩彩 • 石灰底',(.23,.158,.081),(.015,.081,.068),.198,.985)
wash(jade,(.141,.086,.043),(.044,.159,.105),.78,.58)
wash('赤金',(.527,.234,.056),(.186,.089,.036),.59,.436)
for m in ['老金箔 • 赤地','老金箔 • 漆地','老金箔 • 亮缘']:wash(m,(.671,.414,.137),(.12,.064,.041),.45,.658)
sp=xyz(obj('連續龍軀')).reshape(-1,32,3)
for j in (88,152,226,265,351,394,422):
    root=V(sp[j].mean(0));y,z=root.y,root.z;rad=(V(sp[j,0])-root).length
    x=-43.14-.0025*(y-136.)**2-.071*z
    for k in range(4):
        box((x+.23+.44*k,y,z-rad-1.64+.51*k),(1.32+k*.96,2.88+.45*k,.49),[slate,stone,slate,verd][k])
    tip=root+V((.21,0,-rad+.23))
    for side in (-1,1):
        beam((x-.17,y+side*1.16,z-rad-4.14),tip+V((0,.81*side,0)),.553,.645,burnt)
    tube((x-.43,y,z-rad-3.64),(x+.58,y,z-rad-3.64),.795,verd,10,.671)
flush('嵌龙龛 • 抱石座与斜铁',False,.042)
# Air should pass between structures instead of glazing over their feet.
for c in (group(29),group(47)):
    for o in c.objects:
        x,y,z=o.location
        if 100<y<215 and z<42:
            o.location.x+=14 if x>0 else -14
            o.scale.z*=.73
        if y>222 and x>68 and z>65:o.location.y+=49
# Avoid one shared gliding phase. Stagger only local feather deformation, keeping
# original object transforms and camera-cut visibility intact.
flock=next(c for c in sc.collection.children if c.name.startswith('过云'))
for i,o in enumerate(flock.objects):
    shift=[17,-21,7,-31,26,-22,37,-19,29,-35,16,-9][i]
    k=o.data.shape_keys
    for layer in k.animation_data.action.layers:
        for st in layer.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    if not fc.data_path.startswith('key_blocks['):continue
                    start,end=fc.range()
                    for key in fc.keyframe_points:
                        t=(key.co.x-start)/(end-start)
                        v=shift*sin(pi*t)**2
                        key.co.x+=v;key.handle_left.x+=v;key.handle_right.x+=v
                    fc.update()
# 5. Three animated incense columns. Distinct curl, drift and widening with altitude.
for j in range(3):
    tr=materials['香篆 '+str(j)].node_tree
    for q in tr.nodes:
        if q.type=='MATH' and q.operation=='MULTIPLY':
            for s in list(q.inputs)[:2]:
                if s.is_linked:continue
                v=s.default_value
                if abs(v-.255)<.001:s.default_value=(.142,.17,.103)[j]
                if 22<v<26:s.default_value=(13.41,17.87,21.51)[j]
                if abs(v-26.5)<.005:s.default_value=(32.,24.,35.)[j]
                if abs(v-.094)<.001:s.default_value=(.046,.033,.054)[j]
                if abs(v+.25)<.001:s.default_value=(-.174,-.261,-.106)[j]
        if q.type=='VALUE':
            for f in range(1,740,24):
                q.outputs[0].default_value=-(f-315)*[.083,.116,.101][j]+1.32*j
                q.outputs[0].keyframe_insert('default_value',frame=f)
col('52  一炷香 • 纸灰与香末')
for i in range(530):
    x,y=u(1.074,2.096),u(34.707,35.311)
    if math.hypot(x-1.61,y-35.045)<.17:continue
    ball((x,y,11.692),(u(.001,.008),u(.001,.005),u(.001,.004)),pick(['烟垢','灰','灰','炭']),7)
for j in range(19):
    x,y=u(1.349,1.882),u(34.733,34.892)
    tube((x,y,11.694),(x+u(-.032,.053),y+u(-.038,.039),11.696),u(.0016,.003),'烟垢',6)
flush('香末 • 散灰与已落的香脚')
