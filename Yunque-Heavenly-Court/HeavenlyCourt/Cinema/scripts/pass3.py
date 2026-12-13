# R3 | masonry, copper, air, offering path, fourth camera.
R.seed(5314)
col('37  寶壇 • 束腰、石闕與斜栱')
age('雲母石',(.146,.155,.14),(.059,.07,.063),.68,.05,3.37,.053)
age('千年朱',(.19,.031,.016),(.059,.026,.014),.52,.15,1.93,.009)
stone='雲母石'
red='千年朱'
# Exchange the stacked decorated faces for recessed battered piers. Long
# posts, visible corbels and spanning beams replace the repeating badge.
for ob in list(group(35).objects):
    if '闕' in ob.name:drop(ob)
for side in (-1,1):
    cx=12.65*side
    for k in range(6):
        z=18.64+8.36*k
        f=233.68+1.4*k-[92,87,77,72,62,57][k]*.5-3.86
        w=11.82-.62*k
        l=230-f
        box((cx,230-l/2,z+4.15),(w,l,8.56),stone)
        for h,dz,off,m in [(0,.81,.72,'青石'),(.82,.37,.54,stone),(1.19,.18,.43,bronze),(6.51,.5,.56,'梁'),(7.1,.56,1.41,'青绿'),(7.67,.63,1.89,'梁'),(8.17,.36,2.19,stone)]:
            box((cx,f+l/2-off*.5,z+h),(w+1.2*off,l+off,dz),m)
        for sign in (-1,1):
            x=cx+sign*(w/2-.81)
            for j in range(8):
                box((x,f-.12,z+1.56+j*.647),(1.61,.63,.623),pick([stone,stone,'墙']))
            x=cx+sign*(w/2-2.36)
            lathe((x,f-.59,z+.57),[(0,.82),(.47,.82),(.74,.61),(.81,.58),(5.78,.49),(6.02,.72),(6.13,.72)],red,24)
            for h in [1.33,5.97]:ring((x,f-.59,z+h),.594,.069,bronze,24)
            for j in range(3):
                box((x,f-.59-j*.46,z+6.12+j*.47),(1.32+.66*j,.91,.41),['青绿','梁','朱漆'][j])
                box((x,f-.56-j*.34,z+6.34+j*.47),(.53,1.59+.59*j,.26),bronze)
            beam((x,f-.64,z+5.11),(x,f-2.55,z+7.45),.58,.57,'檀木')
        if k in (0,2,5):
            for j in range(5):
                box((cx+(j-2)*.47,f-.34,z+3.74),(.28,.53,4.65),bronze if j%2==0 else '深檐')
        else:
            box((cx,f-.31,z+3.76),(w-5.7,.67,4.21),'檀木')
            for j in range(8):
                box((cx+(j-3.5)*.27,f-.76,z+3.67),(.102,.19,3.85),'梁')
        if k in (0,2,4):
            cornice(cx,f+.08,z+8.16,w*.5+1.8,3.85,1.44,'孔雀釉',False,False,True)
            balustrade((cx-w*.51,f-1.89,z+9.26),(cx+w*.51,f-1.89,z+9.26),6,stone,1.08,bronze)
        flush('東承台' if side==1 else '西承台')
    # Buttress shoulder projects in front of the top roof. Its upper end
    # bears directly against both the stone ring and the through-beam.
    for offset in (-2.06,2.06):
        x=cx+offset
        beam((x,207.7,65.48),(x,212.21,72.41),2.82,2.46,stone)
        beam((x,210.45,68.74),(x,204.26,73.67),1.26,1.6,bronze)
        box((x,211.77,70.08),(3.24,8.37,3.64),stone)
    flush('托肩 • 石柱斜承')
# Wide double drum, including a cornice deep enough to meet the piers.
lathe(origin,[(68.88,0),(68.88,28.2),(69.17,30.4),(69.74,31.3),(70.16,31.3),(70.86,29.9),(71.4,30.5),(72.38,31.21),(73.11,31.23),(73.8,31.4),(74.81,31.7),(75.26,32.63),(75.86,33.06),(76.21,33.12),(77.67,31.9),(79.4,31.92),(81.03,32.9),(81.03,0)],stone,224)
for z,r in [(69.85,31.25),(71.09,30.46),(74.82,31.78),(76.05,33.13),(77.64,32.1),(79.37,32.53)]:
    ring((0,243,z),r,.176,bronze if z<75 else gold,224,segments=12)
for i,(x,y) in enumerate(trig(64)):
    angle=tau*i/64
    p=V((x*31.18,243+y*31.18,71.34))
    lathe(p,[(0,.5),(.37,.51),(.66,.38),(2.63,.39),(2.86,.61),(3.64,.74)],'青石',16)
    for j in range(3):
        box((x*(31.52+.36*j),243+y*(31.52+.36*j),74.42+j*.36),(1.56+.56*j,1.49,.31),bronze if j==1 else '梁',angle+pi/2)
    beam(p+V((.09*x,.09*y,1.51)),p+V((2.16*x,2.16*y,4.01)),.52,.51,bronze)
    if i%3==0:bell(V((33.13*x,243+33.13*y,75.88)),1.41,bronze)
for z,w,d,h,m in [(68.96,35,15.4,1.72,stone),(70.62,36.2,15.93,1.54,'青石'),(72.12,37.6,16.51,1.58,stone),(73.18,39.9,17.9,.73,bronze)]:
    box((0,216,z),(w,d,h),m)
flush('蓮下 • 連續束腰與承重梁')
# Recast the two outward rows with a higher, irregular recurved point.
# Avoid a continuous horizontal torus when seen at low elevation.
for ob in list(group(32).objects):
    if ob.name.startswith('翻瓣') and ob.name[-1] in '234':drop(ob)
for level,(count,r0,z0,H,D) in enumerate(((29,31.,79.04,6.83,8.42),(23,31.62,82.32,9.1,10.6),(19,32.3,86.98,8.43,9.44))):
    for j in range(count):
        ang=tau*(j+level*.32+u(-.034,.035))/count
        bend=u(-.35,.35);reach=D*u(.965,1.067);rise=H*u(.92,1.13)
        def lotus_pt(t,w,back=0):
            delta=w**2
            a=ang+pi/count*(w*(.82*(1-t)+.807*sin(t*pi)**.75+.027)+bend*t*t)
            r=r0+reach*(1-(1-t)**2.38+.09*t**7)-(1.96*delta+.37*abs(w))*sin(t*pi)
            r-=back*(.24+.79*sin(t*pi))
            z=z0+rise*(.33*t+.67*t**2)+(.68*delta+.31*w)*sin(t*pi)+.19*sin(w*4)*t*t
            return (r*cos(a),243+r*sin(a),z)
        n=25;k=30;nk=n*k
        pts=[lotus_pt(jj/(k-1),2*ii/(n-1)-1,b)for b in (0,1)for jj in range(k)for ii in range(n)]
        faces=strip(n,k)
        edge=list(range(n-1))+[n-1+i*n for i in range(k-1)]+list(range(nk-1,nk-n,-1))+[n*i for i in range(k-1,0,-1)]
        faces+=[tuple(i+nk for i in q[::-1])for q in faces]
        faces+=[(b,a,a+nk,b+nk)for a,b in zip(edge,edge[1:]+edge[:1])]
        add(pts,faces,lotus if level==0 else '赤金')
        for sign in (-1,1):
            cord([lotus_pt(i/29,sign) for i in range(30)],lambda t:.059+.081*sin(t*pi),gold,8)
        for w in (-.61,0,.61):
            cord([lotus_pt(i/29,w) for i in range(1,29)],lambda t:.031+.052*sin(t*pi),lotus if w else gold,8)
    flush('翻瓣 • '+str(level+2),True)
# Rework materials at the scale they are filmed.
age('青銅 • 香積',(.164,.089,.031),(.032,.061,.043),.425,.82,.28,.006)
age('煙熏金',(.427,.205,.04),(.065,.048,.024),.43,.82,.36,.004)
age('岩彩 • 石灰底',(.214,.177,.117),(.059,.081,.067),.79,.038,9.47,.075)
age('螭紋青銅',(.045,.079,.071),(.129,.13,.089),.434,.74,.94,.026)
for ob in group(26).objects:
    for slot in ob.material_slots:
        if slot.name=='古壁':slot.material=materials['岩彩 • 石灰底']
        if slot.name in ('石绿','泥金'):slot.material=materials[bronze]
for ob in group(31).objects:
    for slot in ob.material_slots:
        if slot.name==gold:slot.material=materials['煙熏金']
        if slot.name==jade:slot.material=materials['螭紋青銅']
    if ob.name.startswith('錯甲'):
        # Each lamella has 7 transverse rows of 9 vertices. Vary the
        # exposure of the overlapping tip without pulling out the roots.
        g=ob.data
        lengths=np.empty(len(g.polygons),'i');g.polygons.foreach_get('loop_total',lengths)
        indices=np.empty(len(g.loops),'i');g.loops.foreach_get('vertex_index',indices)
        xyz=np.empty((len(g.vertices),3),'f');g.vertices.foreach_get('co',xyz.ravel())
        starts=np.r_[0,lengths.cumsum()]
        j=0
        while j+48<=len(lengths):
            if (lengths[j:j+48]==4).all():
                q=indices[starts[j]:starts[j]+192].reshape(48,4)
                root=q.min()
                if q.max()-root==62 and q[0].max()-root==10:
                    scale=xyz[root:root+63].reshape(7,9,3)
                    along=scale[6,4]-scale[0,4]
                    across=scale[3,0]-scale[3,8]
                    vec=u(-.116,.142)*along+u(-.068,.069)*across
                    scale[1:]+=np.linspace(.02,1.,6)[:,None,None]*vec
                    j+=48
                    continue
            j+=1
        g.vertices.foreach_set('co',xyz.ravel());g.update()
for ob in group(28).objects:
    if ob.type!='MESH':continue
    if '宝盖' not in ob.name:
        for slot in ob.material_slots:
            if slot.name in (lotus,bronze,'泥金'):slot.material=materials[pick(['青銅 • 香積','青銅 • 香積','煙熏金'])]
            if slot.name in (gold,'缂金'):slot.material=materials['煙熏金']
# Tame the large scan's blotches without flattening the occlusion in robe folds.
tr=materials['赤金'].node_tree
node,wire=shader(tr)
b=principled('赤金')
mix=node('ShaderNodeMixRGB',974,1036)
wire(.43,mix);wire(b.inputs['Base Color'].links[0].from_socket,mix,1)
wire((.498,.269,.081,1),mix,2)
wire(mix.outputs[0],b,'Base Color')
rough=b.inputs['Roughness'].links[0].from_node
wire(.195,rough,3);wire(.324,rough,4)
wire(.88,b,'Metallic')
for m in [jade,'螭紋青銅','青銅 • 香積','煙熏金',lotus]:
    n,w=shader(materials[m].node_tree)
    bs=principled(m)
    ao=n('ShaderNodeAmbientOcclusion',-330,1420);ao.samples=3;ao.only_local=True
    w(.24 if m in ('煙熏金','青銅 • 香積') else .87,ao,'Distance')
    dirt=n('ShaderNodeMixRGB',765,1355,blend_type='MULTIPLY')
    w(.76,dirt);w(bs.inputs['Base Color'].links[0].from_socket,dirt,1);w(ao.outputs['Color'],dirt,2)
    w(dirt.outputs[0],bs,'Base Color')
for m,power in [('灯纱',.92),('缂金',.017),('日轮',.55),('窗纸',.49),('紗3',.85)]:
    principled(m).inputs['Emission Strength'].default_value=power
# Against the valley the sun catches the rims of the clouds, while the
# foreground is crossed by the mural shadow. Warm bounce lights stay local.
sun.rotation_euler=V((-.79,-.51,-.58)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=3.58;sun.data.angle=.074;sun.data.color=(1,.714,.421)
fog.inputs['Density'].default_value=.00146
fog.inputs['Color'].default_value=(.446,.689,.82,1)
sky.inputs[2].default_value=(.155,.692,.89,1)
bg.inputs['Strength'].default_value=.74
for o in sc.objects:
    if o.name.startswith('长明金身'):
        o.data.energy=79700;o.data.size=33
    if o.name.startswith('上院 · 云海'):o.data.energy=14900
    if o.name.startswith('法轮'):o.data.energy=255000
    if o.name.startswith('壁间光'):
        o.data.energy=7840;o.data.color=(1,.75,.51)
    if o.display_type=='WIRE' and 72<o.location.z<104 and abs(o.location.x)<55:
        o.location.x*=1.46
    if o.name.startswith('04   苍龙照壁'):
        o.data.shift_y=.064
        o.data.lens=18.5
for xx,yy,zz,sz,turn in [
    (-46,166,38,(64,41,68),.44),(49,172,26,(73,63,22),-.21),
    (-35,152,22,(57,34,15),-.17),(23,175,19,(46,41,11),.15),
    (98,251,100,(141,86,59),.32),(-124,265,145,(178,89,125),-.48),
    (68,314,207,(142,87,72),-.32),(-19,302,242,(170,99,62),.27)]:
    vapour((xx,yy,zz),sz,(.09,turn,.48),'高空卷云' if zz>28 else '楼间流云')
sc.view_settings.exposure=.38
# Three adults in quiet poses. No reused film texture or protagonist likeness.
col('38  朝山 • 禮佛者與跪墊')
for m,base_color in [('赭衲',(.284,.062,.013)),('紺青',(.021,.031,.042)),('緋衣',(.18,.016,.012)),('土布',(.23,.154,.066))]:
    mat(m,base_color,.83,scale=.28,bump=.0016,weather=.37)
    principled(m).inputs['Sheen Weight'].default_value=.19
mat('膚',(.278,.132,.066),.52,scale=.12,bump=.0004)
principled('膚').inputs['Subsurface Weight'].default_value=.084
principled('膚').inputs['Subsurface Scale'].default_value=.014
def pilgrim(x,y,k,yaw,kneel,cloth,vest,idx):
    p=V((x,y,17.948))
    rot=Matrix.Rotation(yaw,3,'Z')
    def local(a,b,c):return p+rot@V((a,b,c))*k
    h=.583 if kneel else 1.026
    bow=.228 if kneel else .08
    def drape(rows,m,freq=14,phase=0,constrain=1.):
        pts=[]
        def circle(z,rx,ry,advance,a):
            amp=.045+.034*max(0,(h-z)/h)
            fold=amp*(sin(a*freq+z*1.2+phase)+.55*sin(a*9-2.4*z)+.28*sin(a*25-z))
            return local(rx*(1+fold)*cos(a),advance+ry*(1+fold)*sin(a),z+.009*sin(a*5+phase)*constrain)
        for z,rx,ry,f in rows:
            pts.extend(circle(z,rx,ry,f,tau*i/96)for i in range(96))
        add(pts,strip(96,len(rows),True)+[tuple(reversed(range(96))),tuple(range(len(pts)-96,len(pts)))],m)
        cord(pts[:96]+[pts[0]],.0075,vest,6)
    if kneel:
        for z,dx,dy,m in [(.025,1.04,.89,'檀木'),(.057,1.,.85,'赭衲'),(.078,.953,.824,'土布')]:
            box(local(0,0,z),(dx*k,dy*k,.041*k),m,yaw)
        low=[(.097,.347,.412,.03),(.136,.373,.416,.03),(.211,.351,.389,.046),(.285,.301,.332,.039),(.352,.277,.283,0),(.42,.244,.22,0)]
    else:
        for s in (-1,1):
            ball(local(.122*s,.012*s,.046),(.069*k,.135*k,.047*k),dark,20)
            ball(local(.122*s,.022*s,.118),(.058*k,.082*k,.079*k),'土布',18)
        low=[(.094,.286,.216,0),(.135,.278,.215,0),(.29,.242,.2,.009),(.51,.219,.186,0),(.71,.226,.181,0),(.9,.209,.164,0)]
    top=[(h-.086,.19,.164,.003),(h,.167,.149,.018),(h+.169,.189,.147,bow*.52),(h+.293,.235,.138,bow*.69),(h+.363,.211,.119,bow*.77),(h+.412,.128,.096,bow*.88),(h+.441,.067,.069,bow)]
    drape(low+top,cloth,13+idx,x)
    drape([(h-.051,.2,.167,.021),(h-.026,.199,.17,.021),(h+.027,.194,.162,.018),(h+.053,.18,.157,.022)],dark,6,idx)
    drape([(h+.011,.213,.174,.018),(h+.11,.216,.17,bow*.34),(h+.253,.252,.168,bow*.62),(h+.331,.261,.158,bow*.71),(h+.363,.231,.141,bow*.82),(h+.414,.149,.115,bow*.91),(h+.43,.09,.089,bow)],vest,11,x)
    tube(local(0,bow*.89,h+.355),local(0,bow+.037,h+.536),.065*k,'膚',24)
    # Skull, jaw, ears and a narrow nape over an actual standing/kneeling body.
    offset=bow+.046
    lathe(local(0,offset,h+.547),[(k*z,k*a)for z,a in [(-.111,.042),(-.091,.07),(-.041,.087),(.027,.099),(.067,.089),(.094,.068),(.111,.045),(.118,.016),(.119,0)]],'膚',36,1,1.13)
    ball(local(0,offset+.081,h+.53),(.024*k,.048*k,.031*k),'膚',14)
    for s in (-1,1):
        ball(local(s*.092,offset-.008,h+.534),(.019*k,.023*k,.036*k),'膚',16)
        start=local(s*.187,bow*.64,h+.29)
        elbow=local(s*.254,bow+.075,h-.013)
        wrist=local(s*.054,bow+.297,h+.182)
        cord(curved([start,local(s*.229,bow*.73,h+.179),elbow,local(s*.169,bow+.174,h+.062),wrist],8),lambda t:k*(.12+.017*sin(18*t)-.051*t**4),cloth,24)
        ball(wrist,(.048*k,.048*k,.066*k),'膚',16)
        cord([wrist,local(s*.024,bow+.326,h+.243),local(.014*s,bow+.321,h+.314)],lambda t:k*(.035-.019*t*t),'膚',14)
    for i in range(28):
        t=i/27
        ball(local(.31*(t-.5),bow*.72-.161-.032*sin(t*pi),h+.374-.146*sin(pi*t)),(.011*k,)*3,bronze,10)
    cord(curved([local(.13,bow-.124,h+.4),local(.04,bow*.62-.184,h+.259),local(-.15,-.117,h+.072)]),.013*k,'土布',8)
    ob=flush('禮佛 • '+str(idx),True)
    ob['pose']='kneeling' if kneel else 'standing'
    ob['note']='Independent static adult scale reference. No rig.'
pilgrim(-1.45,116.64,1.06,-.045,False,'紺青','緋衣',1)
pilgrim(2.37,122.96,1.,.13,True,'土布','赭衲',2)
pilgrim(-2.27,133.2,.99,-.162,False,'紺青','土布',3)
# Short granite posts and an asymmetric line of spent incense beside the mats.
for x,y in [(-3.74,118.64),(3.45,124.71),(-3.35,139.1)]:
    lathe((x,y,17.94),[(0,.28),(.111,.31),(.164,.279),(.21,.14),(.639,.131),(.71,.213),(.75,.32),(.79,.327),(.79,0)],stone,24)
    lathe((x,y,18.73),[(0,.14),(.09,.224),(.169,.211),(.189,.244),(.189,.176),(.085,.16),(.077,0)],bronze,28)
    ball((x,y,18.839),(.167,.17,.031),'香灰' if '香灰'in materials else '青石',24)
    for i in range(23):
        u1,v1=u(-.093,.093),u(-.093,.093)
        tube((x+u1,y+v1,18.832),(x+u1*1.26,y+v1*1.21,18.896+u(.01,.34)),.0042,'檀木',6)
flush('廊前 • 殘香',True)
