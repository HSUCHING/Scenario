# The scan stays a real sculpture. Only the lotus pedestal is compressed to
# sit on a broad pavilion plinth. Geometry of the figure itself is uniform.
col('24  云顶 · 金身、莲花宝座')
for o in list(sc.objects):
    if not o.name.startswith('1973.85.'):continue
    size=(5.6,5.6,5.6);base=94.18;ref=29.305;m='赤金'
    if '.c' in o.name:size=(5.56,5.56,2.24);base=68.7;ref=17.88;m='莲华'
    if '.b' in o.name:m='泥金'
    o.scale=size;o.location=(0,243-81*size[1],base-ref*size[2])
    o.data.materials[0]=materials[m]
    o['Scale note']='The seated figure uses uniform scale. The lotus base is proportioned for an architectural podium.'
    o.users_collection[0].objects.unlink(o);link(o)
    o.name={'1973.85.a':'云上坐佛 · CMA 1973.85.a','1973.85.b':'镂花背光 · CMA 1973.85.b','1973.85.c':'鎏金莲座 · CMA 1973.85.c'}[o.name]
    log('figure',o.name,tuple(o.dimensions))
lathe((0,243,68.78),[(-6.34,0),(-6.34,37.9),(-4.74,43.12),(-4.04,44.03),(-.71,48.4),(-.27,48.8),(0,49.03),(0,0)],'莲华',96)
for h,r in [(65.21,44.39),(66.17,46.09),(68.83,48.91)]:
    ring((0,243,h),r,.273,'缂金',128)
# Additional convex petals curve out and turn back in. Each carries a raised median vein.
for level in range(2):
    n=38-level*9
    for j in range(n):
        ang=tau*(j+.38*level)/n
        base=66.7+level*4.55;H=u(7.3,8.54)+level*1.96
        def petal(a,t):
            angle=ang+a*pi/n*(.98+.22*sin(t*pi))*(1-.86*t**6)
            rad=43.81+.55*level+4.56*sin(t*2.11)+1.17*(1-a*a)+.63*t**4
            return (rad*cos(angle),243+rad*sin(angle),base+H*t-.97*(a*a)*sin(pi*t))
        pts=[petal((i-6)/6,jj/11)for jj in range(12) for i in range(13)]
        add(pts,strip(13,12),'莲华' if level==0 else '泥金')
        cord([petal(0,i/11)for i in range(12)],.093,'缂金',6)
        for s in [-1,1]:cord([petal(s,jj/11)for jj in range(12)],.165,'泥金')
petals=flush('莲台 • 交错卷瓣与花脉',True)
# A nimbus of inlaid copper wheels, openwork ruyi and individually tapered needles.
col('25  日轮 · 金刚芒与宝珠')
center=V((0,277,191))
def wheel(ang,r,d=0):
    return center+V((r*cos(ang),-.375*r*sin(ang)-d,.927*r*sin(ang)))
for r,t,m in [(24,.5,'莲华'),(26,.23,'日轮'),(28.6,.92,'泥金'),(30.5,.68,'缂金'),(33.82,.166,'日轮'),(42.6,.465,'泥金'),(44,.21,'日轮'),(47.3,.65,'泥金'),(48.2,.182,'缂金')]:
    cord([wheel(tau*i/241,r)for i in range(242)],t,m,8)
for i in range(72):
    a=tau*i/72
    for sign in [-1,1]:
        p=[wheel(a+sign*tau/72*(.47*sin(t*pi)),30.6+t*12.,.87*sin(t*pi)) for t in np.linspace(0,1,11)]
        cord(p,.187,'缂金')
    tube(wheel(a,29),wheel(a,36.7),.174,'泥金',7,.056)
    ball(wheel(a,36.7,.5),(.387,.46,.433),'珠光',8)
    ball(wheel(a,45.3,.26),(.63,.56,.63),'日轮' if i%3==0 else '泥金',10)
    for j in range(5):
        theta=a+tau/360*j
        reach=u(57.,74.) if j else u(78.5,84.)
        tube(wheel(theta,46.8),wheel(theta,reach,u(-5,6)),.228 if j==0 else u(.047,.142),'日轮' if j%2==0 else '缂金',6,.016)
    if i%2==0:ball(wheel(a,78),(.369,.4,.37),'珠光',8)
flush('云冠 • 360 道放射金芒与七十二瓣镂空光背',True)
for s in [-1,1]:
    cord(curved([(s*14,277,68),(s*17,277,94),(s*12,280,134),(s*11,280,161)]),1.29,'莲华',10)
    for j in range(9):ring((s*(16-j*.45),277,81+j*7),1.78,.25,'泥金',20)
flush('背光架与抱箍')
light('长明金身 · 斜射天光',(116,212,209),202000,(1,.764,.446),38,(0,224,132),'AREA')
light('上院 · 云海反照',(-32,159,77),29500,(1,.71,.52),58,(0,211,74),'AREA')
light('法轮 · 天际轮廓',(-43,287,174),177000,(1,.76,.49),40,(0,244,148),'AREA')
# Recess dirt on the gilding. Only close neighbouring surfaces contribute.
for matname in ['赤金','莲华']:
    tr=materials[matname].node_tree;node,wire=shader(tr);bs=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED')
    base=bs.inputs['Base Color'].links[0].from_socket
    ao=node('ShaderNodeAmbientOcclusion',-545,925);ao.samples=3;ao.only_local=True
    wire(5.95,ao,'Distance')
    val=node('ShaderNodeValToRGB',-285,825)
    ramp(val,[(0,(.091,.087,.086)),(.68,(.423,.377,.354)),(1,(.912,.861,.799))])
    wire(ao.outputs['AO'],val)
    shade=node('ShaderNodeMixRGB',142,828,blend_type='MULTIPLY');wire(.93,shade);wire(base,shade,1);wire(val.outputs[0],shade,2);wire(shade.outputs[0],bs,'Base Color')
log('nimbus')
