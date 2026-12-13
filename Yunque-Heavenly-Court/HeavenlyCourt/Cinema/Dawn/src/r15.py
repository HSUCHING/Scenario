# 1. Adapt the archived stair-walk cycle to the measured 29-riser flights.
R.seed(150123)
col('66  诵经 • 西栈行旅')
walk=(cin/'Ascent/src/pilgrim.py').read_text()
walk=walk[walk.index('def traveller('):walk.index('traveller(1,.68')]
walk=walk.replace('def traveller(', 'def across(').replace('.769+.016','.754+.016')
walk=walk.replace('.18*z','(5.61/29)*z').replace('.4*dy','(9.08/29)*dy')
walk=walk.replace('.215*sin','.243*sin').replace('(.076,.139,.047)','(.073,.126,.047)')
walk=walk.replace("('朝圣 • ' if level else '拾级 • ')","'栈客 • '").replace("'桐油伞 • '","'过栈伞 • '")
walk=walk.replace("return V((x,.2+.4*(step0+t-.48),.18*(step0+t+1)+.006))",
 """return V((startX+direction*9.08/29*(.5+step0+t-.48),x,baseZ+5.61/29*(step0+t+1)+.005))""")
walk=walk.replace("origin(t)+grips[(f+delay)%(2*period)]","origin(t)+turn@grips[(f+delay)%(2*period)]")
walk=walk.replace("keypose(person,f,origin(t))","keypose(person,f,origin(t),(0.,0.,yaw))")
walk=walk.replace("-.205+.049*sin(pi*(t-.24)),.134*sin(pi*t)","-.118+.041*sin(pi*(t-.24)),yaw+.134*sin(pi*t)")
walk=walk.replace("r=.832*t","r=.612*t")
exec(compile(walk,'western flights','exec'),globals())
for k,(direction,startX,baseZ,yy,delay,period) in enumerate([(-1,-10.13,29.69,23.18,1,17),(1,-19.22,35.3,25.81,12,19)]):
    yaw=-pi/2*direction;turn=Matrix.Rotation(yaw,3,'Z')
    across(k+1,yy,3+2*k,period,delay,'靛青棉' if not k else '蓑呢',
        '绛披风' if not k else '土布','油纸 • 桐油' if not k else '油纸 • 冬枣')
    o=obj('栈客 • '+str(k+1));o['栈段']=k+2

    o.data.shape_keys.name='拾级 • 西栈步态 '+str(k+1)
# 2. Replace sphere piles with a wind-combed cornice. Scatter embedded crystals on the court.
snow=obj('积雪 • 梯面');bm=bmesh.new();bm.from_mesh(snow.data);bm.verts.ensure_lookup_table()
# First 4 landings x 2 banks x 115 clumps x 40 vertices, generated in Pass R12.
bmesh.ops.delete(bm,geom=bm.verts[:4*2*115*40],context='VERTS');bm.to_mesh(snow.data);bm.free();snow.data.update()
col('67  消雪 • 冻壳与水渍')
for x,z in [(-20.41,24.08),(-8.94,29.69),(-20.41,35.3),(-8.94,40.91)]:
    for side in [-1,1]:
        pts=[]
        for j in range(31):
            v=j/30
            for i in range(149):
                dx=(i/148-.5)*3.595
                a=x+dx;b=24.56+side*(2.35+v*.648)
                wind=fnoise(a*.97,b*1.263,z*.73)
                h=.084+.149*wind+.039*fnoise(5*a,6*b,z)+.013*fnoise(a*18,b*19,z)+.046*sin(4.91*dx+.51*z)
                h*=max(0.,1-(v-.582)**2*3.73)
                if abs(dx)<.65:h-=.111*(1-(dx/.65)**2)
                pts.append((a,b,z-.208+max(-.041,h)))
        faces=strip(149,31)
        add(pts,faces if side>0 else [q[::-1]for q in faces],'薄雪 • 迎风')
o=flush('望板 • 风雪边带',True)
solid=o.modifiers.new('雪檐厚度','SOLIDIFY');solid.thickness=.092;solid.offset=-1
# More fragmented melt line. Soft, irregular crests bridge several tile troughs.
for o in group(67).objects:
    if not o.name.startswith('吹雪 •'):continue
    q=xyz(o)
    for j,(x,y,z) in enumerate(q):
        q[j,2]+=.027+.024*sin(.97*x+.72*y+z)+.025*fnoise(11*x,12*y,z)
    update(o,q)
o=obj('前庭残雪')
bm=bmesh.new();bm.from_mesh(o.data)
edges=[e for e in bm.edges if e.calc_length()<.4 and abs(e.verts[0].co.x)<10 and 37.4<e.verts[0].co.y<49.]
bmesh.ops.subdivide_edges(bm,edges=edges,cuts=4,use_grid_fill=True)
bm.to_mesh(o.data);bm.free();o.data.update();q=xyz(o)
for j,(x,y,z) in enumerate(q):
    if abs(x)>10 or not 37.4<y<49 or z<10.68:continue
    q[j,2]+=.034*fnoise(4.74*x,4.62*y,z)+.017*fnoise(13.2*x,13.1*y,z)
update(o,q)
bpy.context.view_layer.update()
ground=[BVHTree.FromObject(obj(k),bpy.context.evaluated_depsgraph_get())for k in ('前庭残雪','山体驳岸与莲台')]
snow=obj('前庭 • 檐滴');p=xyz(snow).reshape(-1,40,3)
for clump in p:
    x,y,z=clump[0]
    hits=[g.ray_cast((x,y,11.5),(0,0,-1),2)[0]for g in ground]
    clump[:,2]+=max(h.z for h in hits if h is not None)-.022-z
update(snow,p.reshape(-1,3))
# Expose scratches and bare timber around joints rather than uniform varnish.
for m in ['崖阴 • 赤木',elm]:
    n,w=shader(materials[m].node_tree);bs=principled(m)
    v=n('ShaderNodeVectorMath',-1288,-3813,operation='MULTIPLY')
    w(n('ShaderNodeNewGeometry',-1512,-3815).outputs['Position'],v)
    w((3.88,3.6,.343)if m!=elm else(.47,4.83,5.64),v,1)
    no=n('ShaderNodeTexNoise',-1012,-3856);w(v.outputs[0],no);w(2.19,no,'Scale');w(4.7,no,'Detail');w(.361,no,'Distortion')
    for j,(a,b)in enumerate([(.62,.12),(.028,.83)]):
        f=n('ShaderNodeMapRange',-721,-3856-j*321)
        for k,s in enumerate((no.outputs[0],.484,.622,a,b)):w(s,f,k)
        if j==0:w(f.outputs[0],bs,'Roughness')
        else:
            t=n('ShaderNodeMixRGB',-289,-4132);w(f.outputs[0],t)
            w(bs.inputs['Base Color'].links[0].from_socket,t,1)
            w((.177,.088,.041,1),t,2);w(t.outputs[0],bs,'Base Color')
# 3. Avoid clipping the bright core. Distinct drafts on the long and nearly spent candles.
fire=obj('烛焰 • 十二芯')
flamepower=np.array([.474,.292,.073,.206,.39,.27,.324,.45,.32,.47,.26,.44],'f')
fire.data.attributes['WickPower'].data.foreach_set('value',np.repeat(flamepower,504))
for k,block in enumerate(fire.data.shape_keys.key_blocks):
    q=np.empty((12,504,3),'f');block.data.foreach_get('co',q.ravel())
    for j,p in enumerate(q[:4]):
        z=p[:,2].min();t=(p[:,2]-z)/np.ptp(p[:,2])
        for h in np.unique(p[:,2]):
            row=p[:,2]==h
            c=p[row,:2].mean(0)
            p[row,:2]=c+(p[row,:2]-c)*[.748,1.024,.562,.824][j]
        p[:,0]+=t**1.44*([-.013,.005,.011,.003][j]+.004*sin(.81*k+j))
        p[:,2]=z+(p[:,2]-z)*[1.113,.811,.551,1.24][j]
    block.data.foreach_set('co',q.ravel())
for j,o in enumerate(sorted([o for o in group(14).objects if o.name.startswith('烛光')],key=lambda o:o.name)):
    for key in curve(o.data,'energy',0).keyframe_points:key.co[1]*=[.513,.636,.215,.582][j]
    o.data.shadow_soft_size=.046
for name in ('积蜡','烛蜡'):
    bs=principled(name);bs.inputs['Subsurface Weight'].default_value=.592
    bs.inputs['Subsurface Scale'].default_value=.027
    bs.inputs['Subsurface Radius'].default_value=(1.,.419,.201)
# 4. Flatten prominent cast scales towards their sides and cut fine guilloche grooves into the metal.
col('72  锤揲 • 羽纹与冷锈')
count=0
for ob in group(31).objects:
    if not ob.name.startswith('錯甲'):continue
    q=xyz(ob);g=ob.data
    lens=np.empty(len(g.polygons),'i');g.polygons.foreach_get('loop_total',lens)
    loops=np.empty(len(g.loops),'i');g.loops.foreach_get('vertex_index',loops)
    starts=np.r_[0,lens.cumsum()];j=0
    t=np.linspace(0,1,7)[:,None,None]
    while j+48<=len(lens):
        iv=loops[starts[j]:starts[j+48]]
        if len(iv)!=192 or iv.max()-iv.min()!=62 or iv[:4].max()-iv.min()!=10:
            j+=1;continue
        q0=q[iv.min():iv.min()+63].reshape(7,9,3);count+=1
        chord=q0[:,0:1]+np.linspace(0,1,9)[None,:,None]*(q0[:,-1:]-q0[:,0:1])
        q0[:]+=np.sin(pi*t*.94)*u(.311,.618)*(chord-q0)
        toward=q0[5,4]-q0[4,4]
        q0[-1,4]+=.476*toward
        q0[-1,3:6]+=.224*toward
        side=V(q0[3,-1]-q0[3,0]);normal=V(toward).cross(side).normalized()
        if q0[3,4,1]<155 and q0[3,4,2]<75 and u(0,1)<.71:
            for d in (-1,1):
                v=[V(q0[r,4+d*(1 if r<4 else 2)])+normal*.0038 for r in range(1,7)]
                cord(v,lambda t:.004+.009*sin(pi*t),pick([verd,burnt,'烟铜 • 石黑']),5)
        j+=48
    update(ob,q)
flush('刀痕 • 双线錾刻',True)
assert count>1000
for m in ['烟铜 • 藏青','烟铜 • 沥绿','烟铜 • 旧银','烟铜 • 石黑',jade,bronze,old,'沉水青铜']:
    n,w=shader(materials[m].node_tree);bs=principled(m)
    g=n('ShaderNodeNewGeometry',-1657,-5514)
    tex=n('ShaderNodeTexNoise',-1241,-5289)
    w(g.outputs['Position'],tex);w(8.34,tex,'Scale');w(5.24,tex,'Detail');w(.646,tex,'Roughness')
    pit=n('ShaderNodeBump',236,-5358)
    w(tex.outputs[0],pit,'Height');w(.57,pit,'Strength');w(.0173,pit,'Distance')
    if bs.inputs['Normal'].is_linked:w(bs.inputs['Normal'].links[0].from_socket,pit,'Normal')
    w(pit.outputs[0],bs,'Normal')
    wear=n('ShaderNodeMapRange',-531,-5872)
    for k,s in enumerate((tex.outputs[0],.363,.625,.278,.685)):w(s,wear,k)
    w(wear.outputs[0],bs,'Roughness')
# 5. Open a view under the dragon and let people approach from a less formal side path.
for c in (group(29),group(47),group(34)):
    for o in c.objects:
        x,y,z=o.location
        if o.type=='MESH' and x<-9 and 105<y<182 and 12<z<53 and o.display_type=='WIRE':
            o.location.y+=17.8;o.location.z+=3.69;o.scale.z*=.61
o=obj('香案 • 错置油盏');q=xyz(o)
for x,y,a,dx,dy,scale in [(-6.29,118.18,-.291,-.91,-.72,.91),(4.85,116.4,.472,.051,1.523,1.17),
                           (6.23,124.12,-.61,.543,.5,.944),(-4.74,133.2,.51,-.86,-1.642,1.09)]:
    p=np.array([x,y,17.945])
    pivot=np.array([dx,dy,.0])+p
    rot=np.array(Matrix.Rotation(a,3,'Z'))
    ix=np.linalg.norm(q[:,:2]-p[:2],axis=1)<2.411
    q[ix]=pivot+((q[ix]-p)*scale)@rot.T
    for lamp in group(43).objects:
        if lamp.name.startswith('晚课油盏') and np.linalg.norm(np.array(lamp.location[:2])-p[:2])<.12:
            lamp.location=V(pivot+((np.array(lamp.location)-p)*scale)@rot.T)
            lamp.data.energy*=u(.433,1.562)
update(o,q)
col('73  暮课 • 洗拭与待收的贡物')
# A basket of oranges by a used towel and a cluster of three hand-thrown oil vessels.
for x,y,r,h in [(3.67,116.15,.54,.44),(-4.74,119.32,.42,.335),(4.35,116.46,.28,.32)]:
    z=height_at(x,y)-.002;v=V((x,y,z))
    lathe(v,[(0,0),(0,r*.78),(h,r),(h,r-.038),(.08,r*.764),(.08,0)],'竹',32)
    for j in range(11):ring(v+H*(h*(j+.46)/11),r*(.79+.21*j/10),.018,'土布' if j%2 else elm,32)
    for c,s in trig(24):tube(v+V((r*c*.782,r*s*.782,0)),v+V((r*c,r*s,h)),.012,elm,5)
    for j in range(32):
        a=u(0,tau);t=r*sqrt(u(0,.69))
        ball(v+V((t*cos(a),t*sin(a),h-.036+u(-.051,.051)+.152*(1-t/r))),(.079,.074,.067),pick([red,red,old,'朱漆']),12)
    cord([v+V((r*cos(a),.038,h+r*sin(a)*.73))for a in np.linspace(0,pi,27)],.026,'竹',9)
for x,y in [(3.22,117.32),(3.19,117.87),(2.96,117.61)]:
    p=(x,y,height_at(x,y)-.006)
    k=u(.77,1.26)
    lathe(p,[(k*h,k*r)for h,r in [(0,0),(0,.104),(.078,.121),(.22,.15),(.31,.118),(.347,.059),(.394,.051),(.411,.065),(.42,.049),(.375,.037)]],pick([celadon,slate,bronze]),24)
flush('供物 • 果筐与陶瓶',True)
# Shorten the shutter for the fast crane silhouettes without removing motion blur.
sc.render.motion_blur_shutter=.217
