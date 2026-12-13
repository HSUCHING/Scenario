# R5. Lintel and exposed stone drum instead of a timber roof under the lotus.
R.seed(57664)
# Use the corrected parallel-transport sweeps introduced in the R2 archive.
repair=(cin/'scripts'/'pass2.py').read_text()
exec(repair[repair.index('def repair_sweeps'):repair.index('fixed={}')],globals())
exec(repair[repair.index('def cord('):repair.index('# Patina follows')],globals())
drop(obj('钟楼 • 飞檐'))
drop(obj('钟楼 • 抬梁'))
col('41  移檐 • 叠涩、石额与承盘')
# The 2 short side roofs stop at a stone shoulder. The centre is a continuous corbel table.
for side in (-1,1):
    cornice(28*side,195,43.8,9.46,7.56,2.69,lapis,False,True,True)
    for j in range(5):
        x=side*(20.51+3.65*j)
        tube((x,189,35.2),(x,189,43.98),.38,red,20,.32)
        beam((x,189,41.95),(x,187.57,43.84),.28,.34,'梁')
    box((side*27.92,189,43.61),(18.7,1.33,.68),red)
flush('分檐与边廊')
for side in (-1,1):
    for i in range(15):
        w=12.07+.16*i
        z=44.43+i*1.02
        y=182.05+.218*i
        cut=u(.36,.61)
        for a,b in [(0,cut),(cut,1)]:
            box((side*(6.7+w*(a+b)/2),(y+205)/2,z),((b-a)*w-.02,205-y+u(-.08,.08),.998),ash())
        for x in (7.45,17.65+i*.095):
            box((side*x,y-1.22,z),(1.82,3.34,1.),pick([stone,stone,'玄石1']))
    for x in (8.81,16.12):
        pos=V((side*x,181.94,44.3))
        lathe(pos,[(0,1.01),(.53,.96),(.91,.73),(12.1,.583),(12.61,.78),(13.3,.93)],red,24)
        for z in (.61,1.15,12.18,12.53):ring(pos+V((0,0,z)),.742,.113,verd,32)
        for j in range(4):
            box(pos+V((0,-.21*j,12.99+.51*j)),(1.36+j*.76,1.34+j*.38,.462),[lapis,red,lapis,'梁'][j])
    # A secondary corbel runs behind the red columns.
    beam((side*8.34,188,53.27),(side*3.55,188,59.25),1.47,2.22,stone)
    tube((side*1.33,190,56.9),(side*1.33,190,60.03),.35,verd,20)
    for j in range(5):
        x=side*(7.1-j*.46)
        box((x,195,55.74+j*.753),(2.41,18.4,.74),['青石',stone,stone,'玄石1',stone][j])
    for j in range(3):
        lathe((side*(8.7+j*3.47),184,42.61),[(0,1.72),(.6,1.76),(1.6,1.42),(2.01,1.12)],stone)
for z,w,y,h,m in [(59.24,41,181.12,1.18,'青石'),(60.11,43,180.46,.68,stone),(60.8,43.4,180.05,.54,verd),(61.48,44.9,179.57,.86,'玄石1')]:
    box((0,(y+217)*.5,z),(w,217-y,h),m)
# Offset courses so the setback is legible in a low view.
for j in range(10):
    w=43.07+.97*j;y=184.53+j*1.94
    for i in range(10):
        x=(i-4.5)*w*.1
        box((x,(y+224)*.5,62.41+j*1.21),(w*.1-.025,224-y+u(-.132,.082),1.197),ash())
    if j%3==0:box((0,(y+221)/2,63.07+j*1.21),(w+.99,222-y,.355),stone)
for j in range(5):
    box((0,216.74,74.12+.855*j),(53+j,28+.86*j,.836),[stone,bronze,'青石',stone,old][j])
# A three-dimensional cornice under the bell, set lower than its lip.
for z,w,y,h,m in [(42.04,47,177.14,.57,stone),(42.56,49,176.56,.47,lapis),(43.01,49.7,175.69,.38,'梁'),(43.36,50.26,174.96,.39,old)]:
    box((0,(y+194)*.5,z),(w,194-y,h),m)
for i in range(-8,9):
    for j in range(3):
        box((i*2.81,177.76-.64*j,41.31+.43*j),(.66+j*.63,2.58,.35),[stone,verd,stone][j])
for j in range(2):
    box((0,188+3.5*j,59),(18,1.68,1.38),'檀木')
balustrade((-6.78,177.55,44.24),(6.78,177.55,44.24),7,stone,1.36,verd)
flush('石心上承 • 外露十级基坛、双肩与悬钟间',False,.057)
# Drain slots / corroded spouts and stained vertical returns on the cut stone.
for side in (-1,1):
    for i in range(7):
        x=side*(3.53+i*2.86)
        z=61.63
        tube((x,181.18,z),(x,178.85,z-.13),.24,verd,14,.351)
        ring((x,178.84,z-.13),.327,.057,old,24,'y')
        ball((x,178.84,z-.13),(.24,.04,.24),dark,12)
    for x in [11.65,15.77,20.57]:
        for i in range(3):
            tube((side*x,177.3,39.52+i*.44),(side*x,175.54-i*.32,39.35+i*.44),.23,verd,12)
flush('石槽 • 吐水与镶边')
# New anatomically tapered dragon forelegs. Recover centre of each buried limb from R3.
claws=obj('探爪')
verts=xyz(claws)
roots=[V(verts[i:i+16].mean(axis=0)) for i in (0,len(verts)//2)]
drop(claws)
col('42  守岳 • 筋腱、肘甲与鼻翼')
def flesh(points,profile,m,n=24):
    a=curved(points,9)
    points=[];axis=V((1,0,0))
    for j,p in enumerate(a):
        t=j/(len(a)-1)
        tangent=(a[min(len(a)-1,j+1)]-a[max(j-1,0)]).normalized()
        axis=(axis-tangent*axis.dot(tangent)).normalized()
        b=tangent.cross(axis)
        r=np.interp(t,*zip(*profile))
        for k,(c,s) in enumerate(trig(n)):
            rib=.052*cos(5*tau*k/n+3*t)+.022*sin(9*tau*k/n+7*t)
            points.append(p+float(r)*(axis*(c*(1+rib))+b*(s*(.842+rib))))
    add(points,strip(n,len(a),True)+[tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))],m)
    return a
for i,p in enumerate(roots):
    elbow=p+V((3.13,3.98,.64))
    wrist=p+V((4.02,3.27,-3.73))
    hand=p+V((4.95,5.31,-5.79))
    a=flesh([p,p+V((2.4,2.2,.65)),elbow,p+V((3.47,3.16,-1.73)),wrist,hand],
        [(0,1.36),(.22,1.78),(.39,1.53),(.61,1.15),(.79,.608),(.91,.69),(1,.85)],jade)
    for j in range(8,33,3):
        point=a[j]
        e=(a[j+1]-a[j-1]).normalized()
        ax=e.cross(V((0,1,0))).normalized()
        ort=e.cross(ax)
        rad=np.interp(j/45,[.15,.22,.39,.61,.79],[1.36,1.78,1.53,1.15,.608])
        cord([point+float(rad)*(c*ax*.99+s*ort*.92)+e*(.09*c)for c,s in trig(24)+[(1,0)]],.087,verd,9)
    for q in (-1,0,1):
        cord(curved([elbow+V((1,-.63*q,.76)),elbow+V((1.34,-.78*q,-.76)),wrist+V((.66,-.34*q,.01)),hand+V((.53,.22*q,0))]),.124,'沉水青铜',10)
    for j in (-1,0,1,2):
        mid=hand+V((.81,1.27*j-.45,-.95 if j!=2 else -.41))
        a=hand+V((.98,1.69*j-.91,-2.01 if j!=2 else -.95))
        flesh([hand,mid,a],[(0,.518),(.33,.394),(.52,.46),(.74,.32),(1,.304)],pick([jade,verd]),14)
        ball(mid,(.386,.419,.451),verd,16)
        tip=a+V((-1.02,.46*j,-1.46))
        flesh([a,a+V((.27,.33*j,-.54)),a+V((-.24,.39*j,-1.17)),tip],
              [(0,.34),(.22,.32),(.47,.205),(.83,.092),(1,.005)],old,14)
    for j in range(4):
        q=elbow+V((.44,1.23,-j*.42))
        flesh([q,q+V((0,1.04,.27)),q+V((.17,2.05,.64))],[(0,.29),(.41,.22),(1,.01)],verd,10)
flush('虬爪 • 双臂及八趾',True)
# New orbital folds and lid casting partly occlude the circular iris.
F=V((.86,.17,-.484)).normalized();L=V((0,0,1)).cross(F).normalized();U=F.cross(L)
head=V((-34.7,148,49.1))
for side in [-1,1]:
    def hp(x,y,z):return head+F*x+L*(side*y)+U*z
    for i in range(3):
        curve=curved([hp(4.08,3.42,1.08+i*.161),hp(3.12,4.14,1.16+i*.202),hp(2.39,4.23,1.45+i*.23),hp(1.46,3.89,1.62+i*.3),hp(-.57,3.63,1.87+i*.31)],8)
        cord(curve,lambda t:.039+(.161-i*.028)*sin(pi*t),[verd,jade,'沉水青铜'][i],12)
    for i in range(3):
        curve=curved([hp(4.15,3.04,.48),hp(3.31,3.87,.38-i*.13),hp(2.46,4.06,.51-i*.19),hp(.35,4.12,.76-i*.34)])
        cord(curve,lambda t:.027+.093*sin(pi*t),verd if i else jade,10)
    for j in range(6):
        cord(curved([hp(7.73+.13*j,1.96,1.77),hp(8.53+.12*j,2.39,1.52),hp(8.98+.184*j,2.52,1.23)]),.082,verd,10)
flush('眼褶与鼻翼 • 侧铸',True)
# Change the gilded skin. Copper shows through where casting pieces abut;
# a separate directional wash runs down the leaf instead of a uniform stain.
def seams(name,scale,strength):
    n,w=shader(materials[name].node_tree)
    b=principled(name)
    pos=n('ShaderNodeNewGeometry',-1020,-2020).outputs['Position']
    rain=n('ShaderNodeVectorMath',-747,-1860,operation='MULTIPLY')
    w(pos,rain);w((1.6,1.6,.17),rain,1)
    streak=n('ShaderNodeTexNoise',-505,-1860);w(rain.outputs[0],streak);w(.37,streak,'Scale');w(5.,streak,'Detail')
    dist=n('ShaderNodeTexVoronoi',-588,-2440,feature='DISTANCE_TO_EDGE')
    w(pos,dist);w(scale,dist,'Scale');w(.233,dist,'Randomness')
    fac=n('ShaderNodeMapRange',-165,-2059)
    for i,v in enumerate([dist.outputs['Distance'],.003,.016,.21,1.]):w(v,fac,i)
    m=n('ShaderNodeMixRGB',312,-1848,blend_type='MULTIPLY')
    w(strength,m);w(b.inputs['Base Color'].links[0].from_socket,m,1);w(fac.outputs[0],m,2)
    m2=n('ShaderNodeMixRGB',585,-1666,blend_type='MULTIPLY')
    w(.6,m2);w(m.outputs[0],m2,1);w(streak.outputs[0],m2,2);w(m2.outputs[0],b,'Base Color')
    bump=n('ShaderNodeBump',373,-2209);w(.48,bump,'Strength');w(.041,bump,'Distance');w(fac.outputs[0],bump,'Height')
    w(b.inputs['Normal'].links[0].from_socket,bump,'Normal');w(bump.outputs[0],b,'Normal')
for m in ['老金箔 • 赤地','老金箔 • 漆地','老金箔 • 亮缘']:seams(m,.166,.77)
seams('赤金',.129,.48);setrough('赤金',.307,.495)
for m in ('玄石0','玄石1','玄石2','玄石3',stone):seams(m,.056,.41)
seams('岩彩 • 石灰底',.084,.95)
# Replace uniform wire scrolls with the curved, mineral-stained masonry underneath.
wall=obj('石青卷壁')
bm=bmesh.new();bm.from_mesh(wall.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=bm.verts[-53*23*5:],context='VERTS')
bm.to_mesh(wall.data);bm.free();wall.data.update()
# Processional court. Fewer tall metal trees; low trays and used stone lanterns.
col('43  晚课 • 油灯、香席与磬')
for o in list(group(28).objects):
    if o.type=='LIGHT' or '宝盖' not in o.name:drop(o)
for name,f in [('火芯',2.47),('火苗',1.37),('焰根',.34),('焰尖',1.93),('珠光',2.71)]:
    materials[name+'_庭']=materials[name].copy();materials[name+'_庭'].name=name+'_庭'
    p=principled(name+'_庭')
    p.inputs['Emission Strength'].default_value=f
    if name=='焰根':p.inputs['Emission Color'].default_value=(.77,.154,.028,1)
    if name in ('珠光','火芯'):p.inputs['Emission Color'].default_value=(1,.34,.089,1)
    for o in group(28).objects:
        if o.type=='MESH':assign(o,name,name+'_庭')
candle=(lib/'candles.py').read_text()
defs=candle[candle.index('def flame('):candle.index('for s in [-1,1]:')]
for name in ('火芯','火苗','焰根','焰尖','珠光'):
    defs=defs.replace("'"+name+"'","'"+name+"_庭'")
defs=defs.replace("'泥金'","'青銅 • 香積'").replace("'缂金'","'钟铜 • 雨痕'").replace('E.random()<.18','E.random()<.36')
exec(defs,globals())
for x,y,k,n in [(-22.88,115.42,1.47,5),(-11.29,122.42,1.72,8),(9.27,119.8,1.52,6),
                (-6.73,130.1,.92,5),(7.81,133.9,.87,3),(-16.81,135,1.22,7),
                (13.16,149.1,.95,7),(9.45,144.1,.88,5),(-9.74,151.09,.86,4)]:
    tree((x,y,17.951),k,n,True)
for x,y,k in [(-18.84,117.9,1.57),(-6.48,114.9,1.28),(7.93,114.41,1.02),(5.64,127.26,.79),
                (-11.74,138.16,1.17),(-7.53,144.5,1.08),(14.3,128.44,1.53),(5.92,148.9,.86)]:
    basin((x,y,17.95),k,pick([7,12,18]))
    light('供灯的反光',(x,y,18.1+1.27*k),u(21,41),(1,.32,.071),.37*k)
flush('错落的灯阵 • 长明灯与残灯',True)
for o in group(39).objects:
    if o.type=='LIGHT':
        o.data.energy*=u(.09,.43);o.data.shadow_soft_size=1.24
for x,y,k in [(-16.4,119.41,1.21),(-5.49,121.04,.98),(6.4,136.43,1.1),(-7.4,155.1,1.05),(7.8,155.3,1.13)]:
    p=V((x,y,17.94))
    lathe(p,[(z*k,r*k) for z,r in [(0,.75),(.19,.71),(.29,.68),(.31,.53),(.56,.46),(.72,.31),(1.62,.242),(1.77,.326),(1.91,.72),(2.09,.71)]],stone,8)
    for a,b in trig(6):
        tube(p+k*V((a*.53,b*.53,2.07)),p+k*V((a*.53,b*.53,2.94)),.075*k,stone,8)
    lathe(p,[(z*k,r*k) for z,r in [(2.88,0),(2.88,.79),(2.94,.88),(3.27,.32),(3.31,.17),(3.48,.17),(3.54,.03)]],stone,6)
    flame(p+k*V((0,0,2.091)),k*1.29)
    light('灯龛 • 残烛',p+k*V((0,0,2.57)),u(18,44)*k,(1,.326,.047),k*.176)
flush('石雕灯笼 • 六面')
for x,y,k in [(-13.07,114,.91),(-6.29,118.18,.75),(4.85,116.4,.93),(6.23,124.12,1),(-4.74,133.2,.77)]:
    a=u(-.26,.22);p=V((x,y,17.945))
    def local(q):return p+Matrix.Rotation(a,3,'Z')@V(q)*k
    for dx in (-1,1):
        for dy in (-1,1):
            box(local((1.18*dx,.422*dy,.397)),(.134*k,.127*k,.8*k),'檀木',a)
            box(local((0,.422*dy,.63)),(2.48*k,.083*k,.173*k),red,a)
    box(local((0,0,.81)),(2.96*k,1.14*k,.136*k),'梁',a)
    for j in range(R.randrange(6,15)):
        q=local((u(-1.18,1.21),u(-.45,.42),.88))
        flame(q,u(.55,1.11)*k)
        for i in range(4):
            ball(q+V((u(-.12,.12),u(-.12,.12),.003)),(u(.023,.095),.046,.004),'香油漬',9)
    for j in range(74):
        q=local((u(-1.54,1.58),u(-1,.99),.004))
        ball(q,(u(.019,.13),u(.021,.08),u(.004,.009)),pick(['灰','香油漬','香油漬','炭']),7)
    light('晚课油盏',local((0,0,1.26)),18*k,(1,.264,.066),.41*k)
flush('香案 • 错置油盏与滴蜡')
# Patchy wetting follows a separate low frequency field and the paving texture.
for m in ['水磨青磚','石板']:
    n,w=shader(materials[m].node_tree)
    p=principled(m)
    pos=n('ShaderNodeNewGeometry',-900,1750)
    no=n('ShaderNodeTexNoise',-590,1710)
    w(pos.outputs['Position'],no);w(.554,no,'Scale');w(6.,no,'Detail')
    rgh=n('ShaderNodeMapRange',-160,1620)
    for i,v in enumerate((no.outputs[0],.421,.52,.088,.529)):w(v,rgh,i)
    w(rgh.outputs[0],p,'Roughness')
# Independent wing beats, including different glide phases.
for i,bird in enumerate(env["flock"].objects):
    keys=bird.data.shape_keys
    act=keys.animation_data.action
    for layer in act.layers:
        for strip0 in layer.strips:
            for bag in strip0.channelbags:
                delta=(i%4-1)*8+(3 if i%2==0 else -5)
                for fc in bag.fcurves:
                    if fc.data_path.startswith('hide_'):continue
                    start,end=fc.range()
                    for f in fc.keyframe_points:
                        # Retime only the middle of the take. Preserve entry and cut frames.
                        t=min(1,(f.co.x-start)/35,(end-f.co.x)/35)
                        shift=delta*t*t*(3-2*t)
                        f.co.x+=shift;f.handle_left.x+=shift;f.handle_right.x+=shift
                    fc.update()
# Thin warm haze behind the foreground and a cooler upper sky.
fog.inputs['Density'].default_value=.00109
bg.inputs['Strength'].default_value=.737
sun.data.energy=2.76
sun.data.angle=.067
obj('04   苍龙照壁').data.lens=18.2
obj('04   苍龙照壁').data.shift_y=.067
obj('04   苍龙照壁').data.dof.aperture_fstop=7.1
obj('05   须弥金身').data.shift_y=-.008
obj('壁间光').data.energy=12680
sc.view_settings.exposure=.23
