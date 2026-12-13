# R4: replace the stepped false-front look with a vault, belfry and cut stone abutments.
col('39  山門 • 石拱、月台和護坡')
for o in list(group(37).objects):
    if o.name.startswith(('東承台','西承台','托肩')):drop(o)
# Physical openings through the projecting central portion of the 6 south galleries.
def notch(o,half,ymax):
    bm=bmesh.new();bm.from_mesh(o.data)
    for axis,k in [(1,ymax),(0,-half),(0,half)]:
        pos=V((0,0,0));pos[axis]=k
        n=V((0,0,0));n[axis]=1
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=.0001,plane_co=pos,plane_no=n)
    cut=[q for q in bm.faces if abs((p:=q.calc_center_median()).x)<half-.001 and p.y<ymax-.001]
    bmesh.ops.delete(bm,geom=cut,context='FACES')
    bm.to_mesh(o.data);bm.free();o.data.update()
for o in list(group(22).objects)+list(group(33).objects):
    if o.type!='MESH':continue
    if ('翼角' in o.name and len(o.data.vertices)>40000) or '退台' in o.name or '重 • 南' in o.name:
        notch(o,16.65,216.3)
for i,shade in enumerate([(.185,.149,.102),(.127,.123,.096),(.24,.208,.166),(.147,.136,.123)]):
    fieldfinish('玄石'+str(i),shade,.71,.015,3.5,.053,(.058,.063,.051),(.54,.67))
ash=lambda:pick(['玄石0','玄石1','玄石2','玄石3',stone,stone])
verd='钟铜 • 雨痕'
fieldfinish(verd,(.125,.063,.024),.425,.79,2.8,.02,(.045,.139,.111),(.48,.627))
lapis='碧釉 • 深绿'
fieldfinish(lapis,(.027,.077,.064),.387,.18,1.4,.013,(.107,.127,.081),(.52,.68))
# Relieving arch of dressed wedge stones, a real 15 m throat reaching the inner vault.
def voussoir(a,b,ri,ro,y,y2,mat,cz=30):
    q=[(r*cos(t),yy,cz+r*sin(t))for yy in (y,y2)for r,t in ((ri,a),(ri,b),(ro,b),(ro,a))]
    add(q,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
for ri,ro,start,n in [(7.5,9.53,178.7,27),(9.54,10.2,178.32,33),(10.2,11.84,179.68,41)]:
    for i in range(n):
        a=i*pi/n
        voussoir(a+.00075,a+pi/n-.00075,ri,ro,start+u(-.11,.12)-(.42 if i==n//2 else 0),216.6,ash())
for x in (-1,1):
    # Spandrels fitted to the extrados.
    for i in range(22):
        a=i*pi/44;b=(i+1)*pi/44
        edge=[(x*11.83*cos(t),30+11.83*sin(t))for t in (a,b)]
        outline=edge+[(xx,42.38) for xx,z in reversed(edge)]
        q=[(xx,yy,zz)for yy in (180.45+u(-.04,.05),216.55)for xx,zz in outline]
        add(q,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],ash())
    for i in range(15):
        z=18+(i+.5)*.8
        box((x*9.7,197.75,z),(4.4,38.3,.784),ash())
    box((x*9.77,197.4,30),(4.86,39.68,.62),stone)
    box((x*10,197.15,19),(5.57,39.8,1.72),stone)
    for k in range(6):
        y=180.5+k*6.67
        lathe((x*7.61,y,19),[(0,.91),(.84,.9),(1.22,.62),(9.13,.52),(10,.84),(10.93,.86)],red,32)
        for j in range(21 if x==1 else 0):voussoir(j*pi/21,(j+1)*pi/21,6.98,7.54,y-.48,y+.48,bronze,29.77)
        if k in (0,2,4):
            lathe((x*6.6,y,26.1),[(-.77,.25),(-.61,.39),(.12,.53),(.66,.32),(.75,.25)],'灯纱',24)
            tube((x*6.6,y,26.8),(x*7.56,y,29.37),.056,bronze)
            light('拱券下的油灯',(x*6.51,y,25.14),175,(1,.27,.059),.53)
    for i in range(30):
        z=18+(i+.5)*.812
        w=10.9-i*.061
        yf=177.36+i*.119
        # Offset each masonry joint between lifts.
        cut=pick([.35,.44,.62,.72])
        for l,h in [(0,cut),(cut,1)]:
            box((x*(11.84+w*(l+h)*.5),(yf+217)*.5,z),(w*(h-l)-.025,217-yf+u(-.13,.12),.796),ash())
    for z,w,h,m in [(18.8,13,2.1,stone),(21.1,12.65,.78,'青石'),(29.91,11.64,.81,stone),(40.83,10.88,.48,bronze)]:
        box((x*16.93,196.6,z),(w,40.97-.14*(z-18),h),m)
    # Upper abutments: solid backward-stepping shoulders with radial brackets meeting the lotus.
    for j in range(27):
        z=42.45+j*1.063
        w=11.9-j*.093
        y=186.7+.57*j
        box((x*13.67,(y+222)*.5,z),(w,222-y,1.05),ash())
        for off in (-1,1):
            box((x*(13.67+off*(w*.5-.9)),y-.38,z),(1.96,1.32,1.03),stone)
    for k in range(4):
        box((x*13.67,210,70.57+1.46*k),(10.14+1.51*k,19+1.13*k,1.46),[stone,'青石',stone,bronze][k])
    # Giant voussoirs bear on buried podium even where the bridge is narrow.
    box((x*16,198,8.3),(13.9,42,19.85),stone)
    for j in range(4 if x==1 else 0):
        z=68.7+j*1.56
        box((0,209.4,z),(27.6+2*j,16.94+j,1.55),['青石',stone,bronze,stone][j])

for z,w,d,h,m in [(42.64,44,38,.76,stone),(43.35,45,39,.65,'青石'),(43.98,46,41,.72,stone)]:
    box((0,197.3,z),(w,d,h),m)
flush('整石 • 拱券、合龙石及四级挑台',False,.044)
# A long dark sightline with a screened door and bronze bosses at the rear.
for s in (-1,1):
    for i in range(9):
        x=s*(i+.5)*.83
        box((x,214.54,28.12),(.819,.39,18.84),red if i%4 else dark)
        for j in range(10):ball((x,214.29,20.31+1.49*j),(.132,.114,.132),gold,10)
    for z in (20,28,35):box((s*3.75,214.19,z),(7.51,.157,.34),bronze)
    ring((s*.93,214.03,23),.487,.102,gold,32,'y')
stairs((0,175.76,17.91),(0,182.25,19.19),12.64,11)
flush('洞门 • 铜钉与石阶')
col('40  凌云钟楼 • 重梁、螭钮与蒲牢')
# Carillon. Floor at 44.34. Twin crossbeams with a saddle spanning the head stock.
for side in (-1,1):
    for y in (185.13,193.86,201.21):
        for x in (6.78,11.86,16.82):
            lathe((x*side,y,44.1),[(0,1.09),(.65,1.1),(1.14,.83),(1.6,.75),(13.97,.595),(14.6,1.03)],red,32)
            for z in (46.13,56.73,57.96):
                ring((x*side,y,z),.724,.091,verd,24)
            for j in range(5):
                box((x*side,y-.36*j,58.42+j*.429),(1.14+j*.97,1.01,.31),[lapis,red,'梁',lapis,red][j])
                box((x*side,y-.37*j,58.63+j*.429),(.814,2.12+j*.86,.224),bronze)
            for a in (-1,1):
                beam((side*x,y,55.32),(side*x+2.4*a,y,58.47),.45,.44,'梁')
    for y in [188.57,191.49]:
        beam((side*6.62,y,54.86),(side*2.57,y,60.25),.79,.88,'梁')
    for z in (58.8,60.71):box((side*6.74,192,z),(1.39,22,1.38),'檀木')
    balustrade((side*1.1,177.64,44.31),(side*22,177.64,44.31),8,stone,1.5,gold)
for y in [185.13,188.57,191.49,193.86,201.21]:
    box((0,y,60.13),(39,1.76,1.47),'梁')
    box((0,y-.92,60.48),(39.31,.15,.186),gold)
box((0,189.98,59.49),(1.83,12.57,1.7),verd)
for x in (-.96,.96):tube((x,190,56.31),(x,190,60.47),.34,verd,20)
flush('钟楼 • 抬梁、牛腿与斗栱')
cornice(0,193.45,60.98,22.3,12.85,5.12,lapis,False,True,True)
cornice(0,185,43.95,24.7,9.98,2.18,'孔雀釉',False,False,True)
flush('钟楼 • 飞檐')
# Bell mouth: 8.8 m, a cast rim with six rising scallops and a hollow skirt.
prof=[(0,4.13),(.13,4.49),(.61,4.49),(.96,4.14),(1.71,3.93),(5.61,3.54),(7.6,3.32),(8.21,2.93),(8.54,2.21),(8.57,.14),(8.31,.14),(8.19,2.09),(7.69,2.87),(5.51,3.12),(1,3.75),(.14,3.91),(0,4.13)]
origin=V((0,190,47.15))
points=[origin+V((r*cx,r*cy,z+max(0,1-z/2.7)*.32*sin(6*i*tau/144))) for z,r in prof for i,(cx,cy) in enumerate(trig(144))]
add(points,strip(144,len(prof),True),verd)
for z,r in ((1.43,4.03),(1.74,3.93),(3.41,3.79),(6.51,3.48),(7.31,3.38),(7.69,3.29)):
    ring(origin+V((0,0,z)),r,.069,old,144)
for cx,cy in trig(16):
    tube(origin+V((cx*3.95,cy*3.95,1.68)),origin+V((cx*3.33,cy*3.33,7.61)),.067,old,10)
    for a in range(5):
        z=3.85+a*.51;r=3.71-.11*(z-3.85)
        ball(origin+V((cx*r,cy*r,z)),(.159,)*3,bronze,12)
ring((0,190,56.33),1.15,.4,verd,64,'y',14)
for side in (-1,1):
    ball((side*1.8,190,55.8),(.86,.72,.72),verd,18)
    for t in (-1,1):tube((side*1.6,190+t*.38,55.94),(side*2.68,190+t*.72,56.68),.26,old,12,.048)
ring((0,186.1,49.68),.68,.104,gold,36,'y',10)
flush('梵钟 • 六波口、枚钉和悬钮',True)
tube((-5.99,182.5,49.61),(2.89,182.5,49.61),.369,'檀木',24)
for x in [-5.61,2.56]:
    tube((x,182.5,49.61),(x,184.86,59.9),.094,bronze,12)
    tube((x,182.5,49.61),(x+.17,182.5,49.61),.41,verd,24)
flush('撞木 • 双索')
light('钟楼 • 侧窗',(5,186,55),3420,(1,.52,.24),4.1,(0,190,50),'AREA')
# Vary the light across bays; reduce the saturated blocks of identical paper.
for i,v in enumerate((.009,.041,.19,.46)):principled('紗'+str(i)).inputs['Emission Strength'].default_value=v
for o in group(33).objects:
    if o.type=='MESH' and '南' in o.name:
        if o.name[1] in '245':assign(o,'紗2','紗0');assign(o,'紗3','紗1')
        if o.name[1] in '36':assign(o,'灯纱','朱绸')
    if o.type=='LIGHT':o.data.energy*=.61
# Separate oxidation and gloss of the casting from the polished body of the statue.
fieldfinish('老金箔 • 赤地',(.391,.157,.052),.49,.81,5.2,.017,(.137,.067,.026),(.485,.66))
fieldfinish('老金箔 • 漆地',(.327,.169,.071),.58,.76,6.5,.024,(.059,.043,.023),(.51,.685))
fieldfinish('老金箔 • 亮缘',(.512,.253,.065),.41,.83,4.6,.018,(.123,.084,.042),(.48,.651))
for o in list(group(32).objects)+list(group(37).objects):
    if not o.name.startswith('翻瓣'):continue
    tier=int(o.name[-1])
    assign(o,'赤金','老金箔 • 赤地' if tier==4 else '老金箔 • 亮缘')
    assign(o,old,'老金箔 • 漆地')
    if tier<2:continue
    # Change the curl of whole connected leaves including all rib and seam geometry.
    q=xyz(o);d=q[:,:2]-[0,243];radius=np.linalg.norm(d,axis=1)
    a=np.arctan2(d[:,1],d[:,0])
    fac=np.clip((radius-33)/9,0,1)**2
    q[:,2]+=fac*(1.88*np.sin(5*a+1.3*tier)+.91*np.sin(11*a))
    q[:,:2]+=d*((fac*(1.31*np.cos(3*a+tier)+.44*np.cos(13*a)))/radius)[:,None]
    update(o,q)
setrough('赤金',.255,.43)
fieldfinish('沉水青铜',(.067,.058,.031),.56,.66,3.5,.03,(.033,.115,.101),(.42,.63))
for o in group(31).objects:
    if o.name.startswith(('錯甲','探爪')):
        assign(o,'煙熏金','沉水青铜')
    if o.name.startswith('錯甲'):
        q=xyz(o);f=o.data
        masks=np.empty(len(f.polygons),'i');f.polygons.foreach_get('loop_total',masks)
        starts=np.r_[0,masks.cumsum()]
        vi=np.empty(len(f.loops),'i');f.loops.foreach_get('vertex_index',vi)
        mids=np.empty(len(f.polygons),'i');f.polygons.foreach_get('material_index',mids)
        for m in ('沉水青铜',verd):f.materials.append(materials[m])
        k=0
        while k+48<=len(masks):
            j=vi[starts[k]:starts[k+48]]
            if len(j)==192 and j.max()-j.min()==62 and j[:4].max()-j.min()==10:
                pts=q[j.min():j.min()+63].reshape(7,9,3)
                center=pts[3,4]
                v=N.noise(V(center)*.235)
                if v+u(-.22,.22)>.067:mids[k:k+48]=len(f.materials)-(2 if v<.37 else 1)
                bias=u(-.112,.139)
                arch=pts[3,4]-(pts[3,0]+pts[3,8])*.5
                pts[1:]+=np.linspace(.05,1.,6)[:,None,None]*arch*u(-.6,.36)
                pts[2:]+=(pts[3,0]-pts[3,8])*np.linspace(.0,bias,5)[:,None,None]
                k+=48
            else:k+=1
        f.polygons.foreach_set('material_index',mids);update(o,q)
for o in group(26).objects:
    # Embed raised scrollwork into the actual curved stone backing.
    assign(o,'舊銅 • 翠銹','岩彩 • 石灰底')
    assign(o,'缂金',verd)
setrough(jade,.411,.71)
# Directional sunlight through clearer mountain air, softer face key.
fog.inputs['Density'].default_value=.00077
fog.inputs['Color'].default_value=(.47,.63,.8,1)
bg.inputs['Strength'].default_value=.568
sun.rotation_euler=V((-.84,.29,-.49)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=3.36;sun.data.angle=.049;sun.data.color=(1,.779,.529)
obj('法轮').data.energy=172000
o=obj('长明金身');o.location=(70,148,179);o.data.size=48;o.data.energy=156000
o.rotation_euler=(V((0,230,156))-o.location).to_track_quat('-Z','Y').to_euler()
obj('壁间光').data.energy=3570
for m in ('高空卷云','楼间流云'):
    t=materials[m].node_tree
    no=next(k for k in t.nodes if k.type=='TEX_NOISE')
    no.inputs['Detail'].default_value=5.7
    no.inputs['Scale'].default_value=.085 if m=='高空卷云' else .129
    clip=next(k for k in t.nodes if k.type=='MAP_RANGE' and k.inputs[1].default_value>.5)
    clip.inputs[1].default_value=.66
    clip.inputs[4].default_value=.112
for o in sc.objects:
    if o.display_type=='WIRE' and 124<o.location.z<193 and abs(o.location.x)<75:o.location.x*=1.43
sc.view_settings.exposure=.11
obj('04   苍龙照壁').data.lens=19.7
obj('04   苍龙照壁').data.shift_y=.043
