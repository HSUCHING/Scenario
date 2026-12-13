# 1. An octagonal ambulatory and a masonry reliquary replace the nearer copy of the wood tower.
R.seed(140616)
col('68  石塔 • 覆钵、相轮与绕行廊')
drop(obj('八角灯塔 · 9 层'))
ivory='贝灰 • 石灰岩'
fieldfinish(ivory,(.64,.603,.464),.76,.014,3.72,.031,(.289,.245,.191),(.435,.696))
x,y=64,166
P=V((x,y,0));H=V((0,0,1))
lathe(P,[(0,0),(0,7.02),(12,7.52),(13,7.89),(14.72,7.89),(14.89,7.299),(15.25,7.41),(16.2,7.52),(16.2,0)],stone,8)
lathe(P,[(16.,4.35),(23.1,4.19),(24.01,5.57),(24.61,5.94),(24.71,0)],ivory,16)
for i in range(8):
    a=i*pi/4;b=a+pi/4
    def polar(a,r,z):return V((x+r*cos(a),y+r*sin(a),z))
    A=polar(a,6.51,16.2);B=polar(b,6.51,16.2)
    balustrade(A,B,4,stone,1.44,old)
    for t in [0,1/3,2/3]:
        p=A.lerp(B,t)
        tube(p,p+6.64*H,.268,red,14,.219)
        lathe(p,[(.02,.48),(.23,.516),(.52,.392),(.71,.36)],stone,14)
        for j in range(3):
            d=(B-A).normalized()*(.45+.258*j);v=p+H*(5.09+.417*j)
            beam(v-d,v+d,.861+j*.52,.412,['青绿',elm,old][j])
    for j in range(4):
        beam(A+(5.82+j*.31)*H,B+(5.82+j*.31)*H,.52+j*.261,.325,[elm,'青绿',red,old][j])
    def hip(t,f):
        return polar(a,8.94-4.81*f,0).lerp(polar(b,8.94-4.81*f,0),t)+H*(22.49+2.43*f*f+1.02*(abs(2*t-1)**5)*(1-f)**2)
    add([hip(j/16,k/10) for k in range(11) for j in range(17)],strip(17,11),lapis)
    for k in range(16):
        cord([hip(k/16,t/9) for t in range(10)],.061 if k else .189,old if not k else '墨瓦')
    cord([hip(i/16,0)for i in range(17)],.162,old,10)
    bell(hip(0,0),1.51,old)
    for t in [.175,.5,.825]:
        p=A.lerp(B,t)+4.93*H
        tube(p,p-.51*H,.024,band)
        lathe(p,[(-1.4,.09),(-1.29,.336),(-.74,.332),(-.453,.162)],'灯笼',16)
flush('石塔 • 绕行廊与翼角')
lathe(P,[(24,5.215),(25.04,5.77),(25.35,6.13),(25.96,6.04),(26,5.59),(26.63,5.59),(27.1,5.17),(28.26,5.17),
 (28.53,4.917),(30.1,5.23),(31,5.78),(32.1,6.12),(33.6,6.289),(35.34,6.19),(36.77,5.707),(38.49,4.9),(39.27,4.04),
 (40.32,2.888),(40.89,2.41),(40.93,0)],ivory,96)
for z,r in [(25.53,6.12),(26.39,5.62),(27.84,5.19),(28.35,5.07),(40.53,2.719)]:
    ring((x,y,z),r,.108,old)
for i in range(16):
    a=i*pi/8
    cord([polar(a,r,z)for r,z in [(5.22,30.12),(5.81,31.1),(6.15,32.15),(6.29,33.62),(6.2,35.3),(5.70,36.81),(4.9,38.5),(4.01,39.29),(2.81,40.36)]],.041,bronze)
lathe(P,[(40.6,2.33),(41.36,3.47),(42.388,3.14),(42.7,3.8),(43,3.8),(43.4,2.54),(58.19,.486),(58.34,0)],old,32)
for j in range(13):
    z=43.4+1.084*j;r=3.73-.185*j
    lathe((x,y,z),[(0,.75),(0,r),(.186,r+.086),(.36,r-.43),(.48,.36)],gold,48)
    ring((x,y,z),r,.072,verd)
lathe(P,[(56.96,.791),(57.04,3.7),(57.42,3.74),(57.53,3.49),(58.26,1.44),(58.73,.164)],old,64)
for a,b in trig(8):
    cord(curved([(x+r*a,y+r*b,z)for r,z in [(3.4,57.18),(4.17,51.37),(5.78,45.03),(8.94,23.48)]]),.063,bronze)
spire(x,y,58.23,1.96)
flush('石塔 • 覆钵与十三相轮',True)
# Open or close whole galleries by storey, and extend two cantilevered viewing floors.
o=obj('八角灯塔 · 13 层');q=xyz(o);g=o.data
zz=[22]
for j in range(13):zz.append(zz[-1]+6.85*(1-.245*j/13))
x,y,z=q.T;rr=np.hypot(x-80,y-224)
tier=np.clip(np.searchsorted(zz,z)-1,0,12)
k=np.clip((rr/(9.65*(1-.42*tier/13))-1.04)/.31,0,1)
u0=np.array([1.01,.916,.963,1.199,.848,.913,.916,.902,1.17,.867,.891,.884,1.131])[tier]
x[:]=80+(x-80)*(1+(u0-1)*k)
y[:]=224+(y-224)*(1+(u0-1)*k)
update(o,q)
ids=[g.materials.find(v)for v in ('窗纸','窗影','灯纱')]
for face in g.polygons:
    if face.material_index not in ids:continue
    x,y,z=face.center;t=int(np.clip(np.searchsorted(zz,z)-1,0,12))
    sector=math.floor(atan2(y-224,x-80)*8/pi)
    if t in (3,4,7,9,10) or sin(.773*sector+1.94*t)<-.451:
        face.material_index=g.materials.find('青金' if t%2 else '深檐')
    elif t in (2,8,11):face.material_index=ids[2 if sector%3==0 else 0]
# 2. A very different right-hand offering vessel, with a continuous dark stone foot.
col('69  焚香 • 绞丝盖、矮座与火膛')
drop(bpy.data.objects['香鼎 • 三足、夔耳与香脚.001'])
x,y=7.79,115.29;P=V((x,y,17.935))
celadon='松石釉 • 炉身'
fieldfinish(celadon,(.054,.22,.172),.316,.438,.331,.004,(.063,.073,.053),(.376,.588))
lathe(P,[(0,0),(0,1.28),(.101,1.31),(.168,1.217),(.231,1.14),(.29,1.126),(.323,.829),(.453,.802),(.616,.728),(.692,.863),(.76,.992),(.81,0)],slate,8)
flush('沉香 • 八棱石趺',False,.018)
lathe(P,[(.72,0),(.762,.873),(.855,.95),(.958,.973),(1.047,1.14),(1.18,1.252),(1.38,1.359),(1.588,1.38),
 (1.697,1.311),(1.724,1.337),(1.803,1.421),(1.91,1.383),(1.93,1.294),(1.835,1.216),(1.15,.714),(1.079,0)],celadon,72)
for z,r,t in [(.81,.951,.047),(.965,.988,.068),(1.698,1.323,.031),(1.835,1.383,.065),(1.928,1.301,.021)]:
    ring(P+H*z,r,t,old,72)
for i in range(23):
    a=i*tau/23
    def bud(t,d):
        r=.984+.386*sin(t*pi*.52)+.053*(1-d*d)*sin(pi*t)
        b=a+.127*d*(sin(pi*t)**.68)
        return P+V((r*cos(b),r*sin(b),.946+t*.729))
    add([bud(j/14,i/5-1) for j in range(15) for i in range(11)],strip(11,15),verd if i%5 else bronze)
    for d in (-1,1):cord([bud(j/14,d)for j in range(15)],.013,old,5)
    cord([bud(j/14,0)for j in range(15)],.009,old,5)
for sign in (-1,1):
    cord(curved([P+V((sign*w,0,z))for w,z in [(1.22,1.37),(1.633,1.523),(1.929,1.867),(1.67,1.726),(1.31,1.799)]]),lambda t:.09+.052*sin(pi*t)**2,old,14)
    ring(P+V((sign*1.728,0,1.306)),.321,.047,verd,44,'y')
lathe(P,[(1.74,0),(1.74,1.16),(1.942,1.195),(1.973,0)],'炭',40)
# Perforated cast cover assembled from spiral ribs. The gaps open onto charcoal.
for i in range(22):
    a=i*tau/22
    for s in (-1,1):
        v=[]
        for j in range(21):
            t=j/20;r=1.302-.996*t
            v.append(P+V((cos(a+s*.406*t)*r,sin(a+s*.406*t)*r,1.962+.628*sin(t*pi*.5))))
        cord(v,lambda t:.052-.023*t,old if s==1 else verd,9)
    if i%3:ball(P+V((.91*cos(a),.91*sin(a),1.974)),(.107,.084,.051),'焰尖_庭')
for z,r in [(1.97,1.31),(2.366,.848),(2.599,.348)]:
    ring(P+V((0,0,z)),r,.047,old)
lathe(P,[(2.564,.31),(2.621,.394),(2.682,.279),(2.716,.104),(2.839,.119),(2.931,.186),(3.01,.141),(3.26,.012)],old,32)
flush('沉香 • 透雕绞丝盖与垂环',True)
light('炉膛 • 炭红',(7.79,115.29,20.068),31,(1.,.156,.021),.221)
# 3. Rain-washed traffic lanes, irregular polish and muddy sole transfers at contact height.
col('70  湿石 • 中道磨耗、泥印与香灰')
for m in ('水磨青磚','石板'):
    n,w=shader(materials[m].node_tree);bs=principled(m)
    def arithmetic(op,a,b,x,y):
        v=n('ShaderNodeMath',x,y,operation=op);w(a,v);return w(b,v,1)
    p=n('ShaderNodeNewGeometry',-1951,-4333).outputs['Position']
    x=w(p,n('ShaderNodeSeparateXYZ',-1681,-4187))
    v=n('ShaderNodeVectorMath',-1664,-4532,operation='MULTIPLY')
    w(p,v);w((.98,.39,1.),v,1)
    no=n('ShaderNodeTexNoise',-1397,-4522);w(v.outputs[0],no);w(1.93,no,'Scale');w(5.99,no,'Detail')
    dr=arithmetic('SUBTRACT',no.outputs[0],.5,-1063,-4458)
    dev=arithmetic('MULTIPLY',dr,3.63,-845,-4458)
    radius=arithmetic('ABSOLUTE',arithmetic('ADD',x,dev,-635,-4351),0,-416,-4351)
    bandmask=n('ShaderNodeMapRange',-186,-4372)
    for i,k in enumerate((radius,.531,2.807,1,0)):w(k,bandmask,i)
    amount=arithmetic('MULTIPLY',bandmask.outputs[0],no.outputs[0],86,-4419)
    shade=n('ShaderNodeMixRGB',397,-4275);w(amount,shade)
    w(bs.inputs['Base Color'].links[0].from_socket,shade,1)
    w((.044,.034,.023,1),shade,2);w(shade.outputs[0],bs,'Base Color')
    shine=n('ShaderNodeMixRGB',387,-4603)
    w(bandmask.outputs[0],shine);w(bs.inputs['Roughness'].links[0].from_socket,shine,1)
    grit=n('ShaderNodeMapRange',12,-4767)
    for i,k in enumerate((no.outputs[0],.376,.583,.103,.362)):w(k,grit,i)
    w(grit.outputs[0],shine,2);w(shine.outputs[0],bs,'Roughness')
mat('靴痕 • 沾泥',(.059,.034,.016),.78,scale=.06,bump=.0012,weather=.92)
mat('靴痕 • 化水',(.049,.062,.068),.128,scale=.073,bump=.00072,weather=.616)
floor=BVHTree.FromObject(obj('融冰镜地'),bpy.context.evaluated_depsgraph_get())
def height_at(x,y):
    loc=floor.ray_cast((x,y,18.2),(0,0,-1),.41)[0]
    return loc.z if loc is not None else 17.936
for px,py,dir0,nstep in [(-1.09,102,1,47),(.409,113,-1,21),(.779,114,1,38),(1.297,126,1,42),(-2.54,103,1,21),(-.442,106,1,21)]:
    for j in range(nstep):
        py+=dir0*u(.41,.67);side=(-1)**j
        if u(0,1)<.198:continue
        a=side*u(.014,.224)+pi*(dir0<0);x=px+.109*side+.18*sin(j*.41)
        wet=pick(['靴痕 • 沾泥','靴痕 • 化水','靴痕 • 化水'])
        for yoff,length in [(-.081,.051),(.056,.084)]:
            if u(0,1)<.112:continue
            def tread(dx,dy):
                xx=x+dx*cos(a)-dy*sin(a);yy=py+dx*sin(a)+dy*cos(a)
                return (xx,yy,height_at(xx,yy)+.0009)
            pts=[tread(0,yoff)]+[tread(.051*c*u(.77,1.13),yoff+length*s*u(.91,1.1))for c,s in trig(16)]
            add(pts,[(0,k+1,1+(k+1)%16)for k in range(16)],wet)
            for k in range(5):
                p=tread(u(-.093,.093),yoff+u(-.121,.121))
                ball(p,(u(.002,.011),u(.003,.024),.0016),wet,6)
for k in range(780):
    y=u(101,145);x=pick([-1,1])*(2.6+.5*sin(.621*y)+u(-1.11,.772))
    p=(x,y,height_at(x,y)+.003)
    ball(p,(u(.002,.029),u(.005,.079),u(.002,.008)),pick(['冷灰 • 香灰','炭','靴痕 • 沾泥',red]),6)
flush('行脚 • 泥沙与深浅鞋印')
# 4. Drop the upper cloud shadow behind the dome. Break the continuous halo with anisotropic haze.
col('71  向明 • 佛顶侧光与远山水汽')
sc.frame_set(621)
sun.data.energy=4.21
for f in (360.7,722):sun.data.keyframe_insert('energy',frame=f)
obj('长明金身').data.energy=93300
obj('法轮').data.energy=96200
light('晨曦 • 斜过金顶',(68,233,233),163200,(1.,.659,.334),31,(0,245,164),'AREA')
light('石窗 • 龙须轮廓',(-17,153.8,57),4920,(.82,.91,1.),6.51,(-30,145,43),'AREA')
for name,p,s,az,tilt,dist in [
 ('楼间流云',(53,195,53),(69,22,17),.19,-.25,9),
 ('楼间流云',(32,164,31),(55,18,12),-.2,.13,12),
 ('高空卷云',(-76,295,159),(182,82,58),-.34,.43,21),
 ('高空卷云',(111,324,178),(183,92,96),-.39,-.31,31),
 ('高空卷云',(22,276,146),(87,47,31),.17,-.32,19)]:
    box((0,0,0),s,name)
    o=flush('过隙 • 明暗云带');o.display_type='WIRE';o.rotation_euler=(0,tilt,az)
    for f in (359,721):
        o.location=V(p)+V((dist,-.15*dist,1.14))*((f-540)/362)
        o.keyframe_insert('location',frame=f)
