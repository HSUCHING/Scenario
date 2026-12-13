# R6 | A masonry belfry, a bronze relief anchored into the cliff, wind at the threshold.
include(src/'route.py')
R.seed(224610)
col('44  两重石阙 • 减压拱、抱墩与须弥座')
# The ashlar courses bury the earlier red front pilasters. Leave the suspended bell clear.
slate='积水 • 青灰岩'
fieldfinish(slate,(.102,.119,.114),.68,.026,4.72,.048,(.042,.04,.033),(.437,.674))
rock=lambda:pick([slate,slate,stone,'玄石0','玄石1','玄石3'])
for sign in (-1,1):
    # Piers rise up the projecting shoulders of the land abutment. Stagger heads and beds.
    for j in range(31):
        z=3.2+1.252*j
        width=11.2-.095*j
        y=173.15+.078*j
        cut=u(.34,.74)
        for l,h in [(0,cut),(cut,1)]:
            box((sign*(15.57+(l+h-1)*width/2),(y+184)/2,z),
                (width*(h-l)-.026,184-y+u(-.076,.078),1.23),rock())
        if j in (11,13,21,29,30):box((15.57*sign,y+2.9,z+.536),(width+.66,6.71,.434),stone)
    for i in range(6):
        z=44.79+1.046*i
        for l,h in [(5.65,11.3+.25*(i%2)),(11.3+.25*(i%2),20.34)]:
            box((sign*(l+h)*.5,181.7,z),(h-l-.021,9.2+u(-.09,.1),1.029),rock())
    for x in (7.26,16.18):
        for i in range(5):
            box((sign*x,178,45+1.19*i),(2.95-.093*i,4.1,1.168),rock())
        for z,w,h,m in [(44.6,3.66,.76,stone),(45.23,3.21,.46,slate),(49.89,3.29,.32,verd),(50.35,3.71,.55,stone)]:
            box((sign*x,178.14,z),(w,5.11,h),m)
    for i in range(12):
        a=i*pi/24;b=(i+1)*pi/24
        # Pair radial fill blocks between the curved extrados and rectilinear masonry.
        edge=[(sign*(9.57*cos(t)),50.52+9.57*sin(t)) for t in (a,b)]
        outline=edge+[(xx,60.14) for xx,z in reversed(edge)]
        vv=[(x,y,z)for y in (177.53+u(-.06,.06),185.76) for x,z in outline]
        ff=[(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)]
        add(vv,ff if sign>0 else [a[::-1] for a in ff],rock())
    for j in range(8):
        for i in range(3):
            x=sign*(11.36+i*3.6)
            box((x,181.44,51.09+j*1.18),(3.58,8+u(-.09,.11),1.156),rock())
        for x in [10.3,19.3]:
            box((sign*x,177.61,51.09+j*1.18),(2.17,3.67+.14*j,1.159),rock())
    for i in range(6):
        box((sign*15.36,177.63,58.54+i*.41),(10.3+i*.29,3.66+.52*i,.4),[slate,stone,slate,verd,stone,stone][i])
for ri,ro,front,n in [(5.67,6.17,176.36,27),(6.19,8.53,175.69,23),(8.53,8.89,175.57,39),(8.9,9.6,176.01,35)]:
    for i in range(n):
        a=i*pi/n
        voussoir(a+.001,a+pi/n-.001,ri,ro,front+u(-.12,.12)-(.32 if i==n//2 else 0),
                 185.6,stone if ro==8.89 else (slate if ro==6.17 else rock()),50.52)
# Deep, battering ashlar drum. Recess a frieze between the lower ogee and flared upper lip.
for j,(z,w,y,h,m) in enumerate([
    (60.35,44,175.7,.86,slate),(61.03,44.91,175.16,.58,stone),
    (61.57,45.54,174.78,.59,slate),(62.17,46.64,174.29,.67,stone),
    (62.74,44.12,175.62,.54,old),(63.34,43.87,176.6,.86,stone),
    (64.03,43.36,177.28,.65,slate),(64.64,42.26,177.82,.64,stone),
    (66.76,41.03,178.34,3.7,None),(68.92,42.13,177.82,.68,slate),
    (69.76,43.94,177.05,1.1,stone),(70.72,45,176.45,.82,slate),
    (71.44,46.34,175.81,.72,stone),(72.12,47.63,175.22,.72,verd),
    (72.73,48.12,174.54,.54,stone),(73.32,49.71,174.03,.75,slate),
    (74.04,50.85,173.56,.81,stone),(74.77,52.18,173.11,.74,stone)]):
    y+=0 if z<62.6 else 3.6 if z<69.37 else 9.3
    nblocks=13+j%3
    for i in range(nblocks):
        box(((i-(nblocks-1)/2)*w/nblocks,(y+206)/2,z),
            (w/nblocks-.035,206-y+u(-.072,.081),h),m or rock())
# Set the upper courses behind the front edge so low sightlines still catch the petals.
flush('石拱 • 双肩与倒涩',False,.042)
for j in range(-6,7):
    x=j*3.11
    for dx in [-1.44,1.44]:
        lathe((x+dx,178.12,64.92),[(0,.34),(.24,.36),(.58,.216),(2.88,.181),(3.31,.33),(3.69,.36)],slate,12)
    if j%2==0:
        for r,dy in [(1.04,178.23),(.77,178.12)]:
            ring((x,dy,66.77),r,.13,verd if r<1 else stone,32,'y')
        for cc,ss in trig(8):
            tube((x,178.14,66.77),(x+.91*cc,178.14,66.77+.91*ss),.094,verd,8)
    else:
        for k in range(4):
            box((x,177.76,65.37+.91*k),(1.61+.28*k,1.26+.44*k,.866),rock())
frieze=flush('石鼓 • 转轮与束腰',False,.025)
frieze.location.y=3.6
for j in range(-7,8):
    x=3.04*j
    for k in range(4):
        box((x,175.77-.39*k,71.21+.547*k),(.64+.421*k,2.84,.53),[slate,stone,slate,stone][k])
    tube((x,175.31,73.31),(x,172.09,73.14),.276,verd,12,.388)
    ring((x,172.09,73.14),.371,.073,verd,16,'y')
    ball((x,172.02,73.14),(.285,.048,.285),dark,10)
balustrade((-25.17,173.92,75.16),(25.17,173.92,75.16),23,stone,1.83,verd)
# Inset plinth behind the parapet. The lotus must meet a block reaching into the core.
for j in range(5):
    box((0,200,75.49+j*.774),(48.78+1.69*j,39.3+.6*j,.774),[slate,stone,stone,bronze,stone][j])
flush('抱墩 • 滴水、石栏与承座',False,.043).location.y=9.3
# Mounting brackets, pins and calcareous runoff sunk into the contoured bronze relief.
col('45  苍龙 • 镶铸鳞、石榫与流痕')
moss='石青 • 积水绿'
fieldfinish(moss,(.044,.071,.049),.77,.026,1.2,.058,(.092,.13,.072),(.49,.7))
burnt='乌铜 • 残漆'
fieldfinish(burnt,(.042,.024,.013),.52,.69,1.8,.024,(.03,.078,.057),(.47,.66))
horn='老角 • 烟煤'
fieldfinish(horn,(.17,.081,.023),.584,.39,.51,.013,(.039,.032,.017),(.444,.69))
for o in group(31).objects:
    if o.name.startswith('眉弓'):
        assign(o,'煙熏金',horn)
        assign(o,'舊銅 • 翠銹','沉水青铜')
assign(obj('虬爪'),old,horn)
# Each plate pivots around a line at the embedded end. Break the uniform crest and
# expose alternating portions of the darker, already continuous skin underneath.
for o in group(31).objects:
    if not o.name.startswith('錯甲'):continue
    q=xyz(o);g=o.data
    lengths=np.empty(len(g.polygons),'i');g.polygons.foreach_get('loop_total',lengths)
    indices=np.empty(len(g.loops),'i');g.loops.foreach_get('vertex_index',indices)
    mid=np.empty(len(g.polygons),'i');g.polygons.foreach_get('material_index',mid)
    starts=np.r_[0,lengths.cumsum()];j=0
    for m in (burnt,moss,'沉水青铜'):g.materials.append(materials[m])
    while j+48<=len(lengths):
        iv=indices[starts[j]:starts[j+48]]
        if len(iv)!=192 or iv.max()-iv.min()!=62 or iv[:4].max()-iv.min()!=10:
            j+=1;continue
        p=q[iv.min():iv.min()+63].reshape(7,9,3)
        n=N.noise(V(p[3,4])*.319)
        lateral=p[3,8]-p[3,0];along=p[-1,4]-p[0,4]
        lift=p[3,4]-.5*(p[3,0]+p[3,8])
        wear=u(-.43,.38)+n
        t=np.linspace(0,1,7)[:,None,None]
        x=np.linspace(-1,1,9)[None,:,None]
        p+=t*((u(-.19,.16)-.12*wear+.145*x*x)*along+(u(-.146,.146)-.077*x)*lateral)
        p+=(.58*t+np.sin(pi*t)*.51)*(u(-.45,.29)-.53-.84*wear+.26*x)*lift
        if wear>.21:mid[j:j+48]=len(g.materials)-(2 if n>.44 else 3)
        if wear<-.22:mid[j:j+48]=len(g.materials)-1
        if u(0,1)<.12:mid[j+40:j+48]=len(g.materials)-3
        j+=48
    g.polygons.foreach_set('material_index',mid)
    update(o,q)
def face_x(y,z):return -43.14-.0025*(y-136)**2-.071*z
body=xyz(obj('連續龍軀')).reshape(-1,32,3)
axis=body.mean(axis=1)
for a in (31,88,149,188,224,266,303,354,391,427):
    X,y,z=axis[a];rx=face_x(y,z)
    r=np.linalg.norm(body[a,0]-axis[a])
    foot=V((rx,y,z))
    # Forged arm sweeps into the stone, slewing to the local bend of the body.
    for side in (-1,1):
        offset=V(axis[a+2]-axis[a-2]).normalized().cross(V((1,0,0))).normalized()
        anchor=foot+offset*float(side*(r+.93))
        anchor.x=face_x(anchor.y,anchor.z)
        for rad,depth,reach,metal in [(1.21,-.53,.38,slate),(.91,.34,.56,burnt),(.64,.51,.77,verd)]:
            tube(anchor+V((depth,0,0)),anchor+V((reach,0,0)),rad,metal,12,rad*.895)
        for c,sn in trig(6):
            ball(anchor+V((.538,.718*c,.718*sn)),(.103,.094,.096),bronze,8)
        tip=V(axis[a])+offset*float(side*r*.74)
        cord(curved([anchor+V((.6,0,0)),anchor+V((1.28,0,-.04)),tip-V((.35,0,.19)),tip]),.263,burnt,12)
        for k in range(R.randrange(6,11)):
            amount=u(1.57,6.81);Y=anchor.y+u(-.722,.74)
            line=[]
            for j in range(14):
                zz=anchor.z-j*amount/13;Y+=u(-.115,.114)
                line.append((face_x(Y,zz)+u(-.06,.099),Y,zz))
            cord(line,lambda t:.015+.134*(1-t)**1.58,pick([moss,slate,moss]),6)
flush('石眼 • 榫盘、铸销、托钩和铜绿积垢',True)
# Let the greens collect on wet rock, without etched polygon lines at architectural scale.
for m in ('岩彩 • 石灰底','老金箔 • 赤地','老金箔 • 漆地','老金箔 • 亮缘','赤金',stone):
    for node in materials[m].node_tree.nodes:
        if node.type=='MAP_RANGE' and node.location.y < -2000:node.inputs[3].default_value=.71
        if node.type=='BUMP' and node.location.y < -2000:node.inputs['Distance'].default_value=.013
# A wind that is visible even when the cranes have passed.
col('46  雨后 • 幡、铜鼎与散香')
maroon='经幡 • 赭石'
saffron='经幡 • 褪朱'
border='经幡 • 金线'
for m,albedo in [(maroon,(.272,.026,.009)),(saffron,(.518,.156,.026)),(border,(.591,.385,.142))]:
    mat(m,albedo,.791,.057 if m==border else 0,scale=.84,bump=.008,coord=(1.7,1.7,.18),weather=.91)
    principled(m).inputs['Sheen Weight'].default_value=.19
def streamer(x,y,z,width,length,phase,cloth):
    # Top corners are pegged, and each warp line retains its length as the folds travel down.
    p=V((x,y,z))
    beam(p+V((-.67*width,0,0)),p+V((.67*width,0,0)),.19,.208,'檀木')
    for sign in (-1,1):
        a=p+V((sign*width*.61,0,0))
        ball(a,(.22,.23,.241),verd,16)
        beam(a,a+V((0,6.7,.45)),.176,.2,bronze)
        cord([a,a+V((0,5.43,3.64))],.056,burnt,9)
        for k in range(3):
            tube(a+V((.054*k,0,.15)),a+V((.054*k,0,-.266)),.049,border)
    flush('悬幡 • 铜轸与支杆',False,.021)
    nu,nv=32,93
    thread=np.linspace(-.5,.5,nu+1)[None,:]
    frac=np.linspace(0,1,nv+1)[:,None]
    damage=np.array([u(0,.038)+(.038 if R.random()<.076 else 0) for _ in range(nu+1)])
    def folds(t):
        f=2*pi*t
        fx=.148+.153*np.sin(6.3*frac-f+phase)+.085*np.sin(12*frac+phase-2*f)
        fy=-.159-.145*np.sin(9.7*frac-f+phase+thread*.79)-.099*np.cos(15*frac-2*f+phase)
        span=length*(1-damage[None,:])/nv
        xx=np.broadcast_to(fx,fy.shape)*span
        yy=fy*span
        zz=-np.sqrt(span**2-xx**2-yy**2)
        steps=np.stack((xx,yy,zz),axis=2)
        v=np.concatenate([np.zeros((1,nu+1,3)),np.cumsum(steps[1:],axis=0)],axis=0)
        v[:,:,0]+=x+width*thread*(1-.051*frac)
        v[:,:,1]+=y+.11*np.sin(thread*22+phase+frac*3.5)*np.minimum(1,frac*15)
        v[:,:,2]+=z
        return v.astype('f').reshape(-1,3)
    faces=strip(nu+1,nv+1)
    ids=[]
    for j in range(nv):
        for i in range(nu):
            d=abs(i-15.5)
            mark=abs(d/10+abs(j-23)/7-1)<.125 or (j>29 and j<39 and d<1.5)
            ids.append(1 if i in [1,3,28,30] or j in (3,4,8,78,81,82) or mark else 0)
    o=mesh('风幡 • '+str(round(x)),folds(0).tolist(),faces,[cloth,border],ids,True)
    o.shape_key_add(name='垂缘')
    period=round(93+6*sin(phase))
    for k in range(10):
        block=o.shape_key_add(name='风相 '+str(k),from_mix=False)
        block.data.foreach_set('co',folds(k/10).ravel())
        for j in range(-1,1+int(720*10/period)+2):
            block.value=1 if j%10==k else 0
            block.keyframe_insert('value',frame=j*period/10)
    mod=o.modifiers.new('织边厚度','SOLIDIFY');mod.thickness=.013
    return o
for x,y,z,width,length,phase,m in [
    (-16.22,172.6,42.34,3.46,18.83,.32,maroon),(-19.19,172.3,42.34,1.41,13.53,.56,saffron),
    (13.86,172.6,42.34,2.88,15.31,1.13,maroon),(16.4,172.3,42.34,1.55,17.85,1.44,saffron),
    (19.67,173.76,60.87,2.26,12.79,1.71,maroon),(-19.67,173.76,60.87,2.26,11.83,.94,maroon)]:
    streamer(x,y,z,width,length,phase,m)
# Remove a cluster of complete lamp trees and trays, including their tiny practicals.
empty=[(-11.29,122.42,2.29),(9.27,119.8,1.94),(-6.48,114.9,1.78),(7.93,114.41,1.49),(5.64,127.26,1.1)]
def inside(p):return any((p.x-x)**2+(p.y-y)**2<r*r for x,y,r in empty)
o=obj('错落的灯阵')
bm=bmesh.new();bm.from_mesh(o.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if inside(v.co)],context='VERTS')
bm.to_mesh(o.data);o.data.update();bm.free()
for o in list(group(43).objects):
    if o.type=='LIGHT' and inside(o.location):drop(o)
mat('冷灰 • 香灰',(.229,.208,.157),.94,scale=.21,bump=.012,weather=.8)
def censer(x,y,k):
    p=V((x,y,17.95))
    for c,s in trig(3):
        q=p+V((.78*c,.78*s,0))*k
        lathe(q,[(z*k,r*k)for z,r in [(0,.173),(.09,.224),(.28,.137),(.54,.101),(.72,.226),(.96,.274)]],burnt,14)
        ball(q+V((0,0,.82*k)),(.245*k,.276*k,.239*k),verd,16)
    lathe(p,[(z*k,r*k)for z,r in [(.52,0),(.55,.59),(.69,.84),(.99,1.14),(1.33,1.19),(1.48,1.06),
        (1.566,1.06),(1.58,1.21),(1.72,1.2),(1.739,1.013),(1.61,.954),(1.33,.92),(1.29,0)]],verd,72)
    for z,r,w in [(.8,.962,.078),(1.28,1.176,.056),(1.41,1.131,.038),(1.68,1.196,.041)]:
        ring(p+V((0,0,z*k)),r*k,w*k,burnt,64)
    for c,s in trig(21):
        ball(p+V((c*1.17,s*1.17,1.11))*k,(.072*k,)*3,bronze,10)
    for sign in (-1,1):
        cord(curved([p+V((sign*xx,0,h))*k for xx,h in [(1.04,1.16),(1.51,1.53),(1.54,2.21),(1.24,2.16),(1.07,1.64)]]),.095*k,verd,12)
    ball(p+V((0,0,1.499*k)),(1.*k,1.*k,.12*k),'冷灰 • 香灰',36)
    for j in range(265):
        a=u(0,tau);r=u(.05,.918)
        q=p+V((cos(a)*r,sin(a)*r,1.535))*k
        h=.166+u(.0,1.02)**2
        e=q+V((u(-.14,.14),u(-.185,.185),h))*k
        tube(q,e,.009*k,pick(['檀木','炭',red]),6)
        tube(e,e+V((0,0,.037*k)),.009*k,'灰',6)
    flush('香鼎 • 三足、夔耳与香脚',True)
    for j in range(472):
        a=u(0,tau);r=u(1.14,2.8)
        q=p+V((r*cos(a)*k,r*sin(a)*k,.002))
        ball(q,(u(.01,.124),u(.011,.052),u(.003,.014)),pick(['冷灰 • 香灰','炭','灰']),6)
        if j%16==1:tube(q,q+V((u(-.28,.27),u(-.22,.17),.007)),.009,red,5)
    flush('落灰 • 残签')
censer(-10.84,122.23,1.56)
censer(7.79,115.29,1.2)
# Coherent damp trails, exposed aggregate and lighter scuffed grooves on the approach.
for m in ('水磨青磚','石板'):
    n,w=shader(materials[m].node_tree);b=principled(m)
    pos=n('ShaderNodeNewGeometry',-1436,2300).outputs['Position']
    v=n('ShaderNodeVectorMath',-1141,2300,operation='MULTIPLY');w(pos,v);w((1.9,.43,1),v,1)
    tex=n('ShaderNodeTexNoise',-902,2300);w(v.outputs[0],tex);w(.65,tex,'Scale');w(6.3,tex,'Detail')
    f=n('ShaderNodeMapRange',-648,2300)
    for i,val in enumerate((tex.outputs[0],.44,.594,.0,.71)):w(val,f,i)
    a=n('ShaderNodeMixRGB',-328,2250);w(f.outputs[0],a);w(b.inputs['Base Color'].links[0].from_socket,a,1)
    w((.141,.107,.082,1),a,2);w(a.outputs[0],b,'Base Color')
    rg=b.inputs['Roughness'].links[0].from_node;rg.inputs[3].default_value=.169;rg.inputs[4].default_value=.719
# Diffuse sky at height, low stratocumulus along the ridge and shallow banks slipping over the bridge.
col('47  松涛 • 山口云与伏地岚')
for o in group(29).objects:
    if o.location.z in (64,85):
        o.location.y+=95;o.location.x+=37;o.location.z+=14
    if o.location.z==27:o.location.y+=51
    if o.location.z in (117,119):o.scale.z*=1.34
def cloud(p,size,m,az,tilt):
    box((0,0,0),size,m)
    o=flush('浮岚 • '+str(p[2]));o.location=p
    o.rotation_euler=(0,tilt,az);o.display_type='WIRE'
for p,size,az,tilt in [
    ((-17,154,22),(56,29,9.1),.26,.18),((4,165,19.71),(48,28,5.72),-.19,-.03),
    ((29,161,24.2),(57,31,12),-.28,-.21),((-37,141,38),(21,45,8.6),.14,.35),
    ((-30,144,28),(38,24,9.9),.67,.32),((38,196,39),(71,26,13),-.13,-.14)]:
    cloud(p,size,'楼间流云',az,tilt)
for p,size,az,tilt in [
    ((-115,277,99),(164,85,65),.12,.27),((86,339,205),(189,91,69),0,-.06),
    ((212,310,159),(192,115,112),-.34,.26),((161,212,78),(98,107,58),-.42,-.11),
    ((-132,332,240),(173,128,123),.26,-.46),((-36,366,288),(199,88,58),.25,-.35)]:
    cloud(p,size,'高空卷云',az,tilt)
for m in ('楼间流云','高空卷云'):
    tr=materials[m].node_tree
    clip=next(k for k in tr.nodes if k.type=='MAP_RANGE' and k.inputs[1].default_value>.5)
    clip.inputs[1].default_value=.633 if m=='楼间流云' else .649
    clip.inputs[4].default_value=.139 if m=='楼间流云' else .096
    no=next(k for k in tr.nodes if k.type=='TEX_NOISE')
    no.inputs['Scale'].default_value=.218 if m=='楼间流云' else .061
    no.inputs['Distortion'].default_value=.416
# A broader light source and the same diffuse sky averaging across the complex.
obj('钟楼 • 侧窗').data.energy=255
obj('钟楼 • 侧窗').data.size=6.51
obj('法轮').data.energy=29100
obj('长明金身').data.energy=28600
obj('长明金身').data.size=76
obj('壁间光').data.energy=2460
obj('上院 · 云海反照').data.energy=11090
bg.inputs['Strength'].default_value=.697
fog.inputs['Density'].default_value=.00131
fog.inputs['Color'].default_value=(.512,.714,.794,1)
sun.data.angle=.083;sun.data.energy=2.31
sun.rotation_euler=V((-.868,.165,-.616)).to_track_quat('-Z','Y').to_euler()
sun.data.color=(1,.757,.477)
setrough('赤金',.364,.534);setrough(verd,.393,.687)
for m,power in [('灯纱',.364),('窗纸',.229),('窗影',.17),('紗2',.095),('紗3',.213)]:
    principled(m).inputs['Emission Strength'].default_value=power
# Retain the panoramic environment in all ray types. Roll off the saturated blue in the sky.
world=sc.world.node_tree
n,w=shader(world)
sky=bg.inputs['Color'].links[0].from_socket
desat=n('ShaderNodeHueSaturation',151,1002)
w(sky,desat,'Color');w(.647,desat,'Saturation');w(.94,desat,'Value')
w(desat.outputs[0],bg,'Color')
sc.view_settings.exposure=.166
obj('04   苍龙照壁').data.dof.aperture_fstop=8.0
