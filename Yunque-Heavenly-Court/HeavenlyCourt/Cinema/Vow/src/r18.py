# A soft hairline above and behind the ear, stray filaments, and a narrow fur facing.
R.seed(18443)
for rig,body,w,label in cast:
    C=group(74 if w else 75)
    h=1.684 if w else 1.821
    v=xyz(body);bv=BVHTree.FromPolygons(v,bfaces)
    for side in (-1,1):
        for j in range(155):
            t=j/154;path0=[]
            for k in range(21):
                s=k/20
                a=side*(.227+1.25*t)*(1-.513*s)
                theta=(2.348-.69*t+.076*sin(4*t)+u(-.003,.003))*(1-.879*s)
                d=V((sin(theta)*sin(a),sin(theta)*cos(a),cos(theta)))
                cen=V((0,-.044,h-.112))
                loc=bv.ray_cast(cen+.256*d,-d,.23)[0]
                if loc is not None:path0.append(loc+d*(.0034+.013*sin(s*pi)+.003*sin(j*.5+s*5)))
            if len(path0)>3:cord(path0,lambda s:.00128*(.23+sin(s*pi)**.56),pick(['鬓丝0','鬓丝0','鬓丝1']),5)
        for j in range(122):
            a=tau*j/122
            path0=[]
            for k in range(19):
                t=k/18;phi=(t-.5)*pi+.187*side
                radius=.066+.003*sin(6*a+2*t)+u(-.0004,.0005)
                path0.append(V((.004,.027,h+(.028 if w else .009)))+
                    V((radius*cos(phi)*sin(a-.637*t),radius*cos(phi)*cos(a-.637*t),(.071 if w else .06)*sin(phi))))
            cord(path0,.00052,pick(['鬓丝0','鬓丝1','鬓丝1','鬓丝2']),4)
        for j in range(26):
            t=u(-.009,.009)
            path0=[V((xx*side,yy+t,h-dz))for xx,yy,dz in [(.039,.045,.043),(.061,.045,.11),(.059+t,.024,.18),(.06+t,.018,.218),(.042+t,.023,.25+u(-.03,.025))]]
            cord(curved(path0,5),lambda s:.0011*(1-s*.923),pick(['鬓丝1','鬓丝0']),4)
    parent(flush(label+' · 碎发和髻丝',True),rig,'head')
    # The cloak is fastened with a woven band and a copper knot below the nape.
    ratio=h/1.684
    def patch(a,t):
        c,s=cos(a),sin(a)
        x=(.144+.151*t**.68+.021*sin(a*5)*t)*s*(1 if w else 1.176)
        y=(.13+.112*t**.67)*c-.009+.007*sin(a*19+t*6)
        z=1.436-.103*t-.043*t*t*abs(s)-.064*t*max(0,c)**5+.009*cos(a*5+t)
        return V((x,y*ratio,z*ratio))
    add([patch((i-44)*.047,j/18)for j in range(19)for i in range(89)],strip(89,19),'孔蓝织锦' if w else '枣罗')
    for t in (.023,.069,.771,.94,1):
        cord([patch((i-44)*.047,t)for i in range(89)],.0021 if t!=1 else .005,'绣金' if t!=1 else '乌纱')
    for a in np.linspace(-1.892,1.892,29):
        cord([patch(a+.042*sin(t),.46+.262*cos(t))for t in np.linspace(0,tau,19)],.00152,'绣金',4)
    ball(patch(0,.46),(.027,.014,.022),'绣金',18)
    ball(patch(0,.46)+V((0,.009,.003)),(.019,.009,.016),'点翠',18)
    parent(flush(label+' · 云纹领缘和背扣',True),rig,'spine01')
# R18. Correct the measured boot gaps, last light, irregular prints and chipped brackets.
for rig,body,w,label in cast:
    for key in curve(rig,'location',2).keyframe_points:
        x=key.co.x
        key.co.y+=(-.0079 if w else -.0114)if x<120.5 else 0 if x<360.5 else (.0015 if w else -.0048) if x<528.5 else (.0046 if w else .0004)
    curve(rig,'location',2).update()
for num,delta in [(4,(1.47,1.86,0)),(3,(-.355,1.483,0)),(5,(.746,1.431,0))]:
    obj('听钟 • %02d'%num).location+=V(delta)
sc.frame_set(56)
col('79  拾阶 • 溶雪与踏痕')
stair=BVHTree.FromObject(obj('六十级'),bpy.context.evaluated_depsgraph_get())
mat('雪泥 • 融化',(.099,.088,.074),.244,scale=.028,bump=.001,weather=.77)
mat('雪泥 • 半冻',(.203,.229,.243),.438,scale=.039,bump=.001,weather=.83)
for j in range(46):
    y=.2+.4*j
    for path in (-1,1):
        x=.81*path+.154*(-1)**j+.39*sin(.327*j+2*path)+u(-.152,.136)
        if u(0,1)<.229:continue
        alpha=.26*path+u(-.13,.26)
        for k in [0,1]:
            yy=y+(.056 if k else -.073)
            def point(dx,dy,offset=.001):
                xx=x+dx*cos(alpha)-dy*sin(alpha)
                b=yy+dx*sin(alpha)+dy*cos(alpha)
                ground0=stair.ray_cast(V((xx,b,13)),(0,0,-1),16)[0]
                return ground0+V((0,0,offset))
            pts=[point(0,0)]+[point(.058*cx*u(.74,1.17),(.084 if k else .046)*sy*u(.91,1.11))for cx,sy in trig(19)]
            add(pts,[(0,b+1,1+(b+1)%19)for b in range(19)],pick(['雪泥 • 半冻','雪泥 • 融化','靴痕 • 化水']))
            for b in range(5):
                p=point(u(-.097,.098),u(-.078,.076))
                ball(p,(u(.008,.026),u(.014,.047),u(.001,.006)),pick(['冰屑 • 灰蓝','雪泥 • 半冻']),7)
        for b in range(13):
            p=point(path*u(.16,1.02),u(-.158,.094))
            ball(p,(u(.008,.051),u(.017,.067),u(.002,.019)),pick(['雪泥 • 半冻','冰屑 • 灰蓝','冰屑 • 灰蓝']),7)
flush('压雪 • 断续泥浆和脚印',True)
col('80  凝云 • 悬挑托座与铜饰')
def back_at(y,z):return -43.14-.0025*(y-136)**2-.071*z
# From a wide mortised masonry seat to two corbelled elbows at the root of the cantilever.
head=obj('螭吻 • 頜骨')
q=xyz(head)
support=BVHTree.FromObject(head,bpy.context.evaluated_depsgraph_get())
for yy in (146.81,148.63):
    xy=-35.94
    p=support.ray_cast((xy,yy,32.),(0,0,1),23.)[0]
    if p is None:
        here=q[(abs(q[:,0]-xy)<.69)&(abs(q[:,1]-yy)<.77)]
        p=V(here[here[:,2].argmin()])
    top=p.z+.88
    for k in range(8):
        z=top-(7-k)*.84
        end=p.x-8.721*(1-k/7)**1.18
        base0=back_at(yy,z)
        beam((base0-.96,yy,z-.42),(end,yy,z-.42),1.924,.865,slate if k<6 else burnt)
        if k in (0,4,6,7):
            beam((base0-.51,yy,z-.105),(end+.17,yy,z-.105),2.129,.28,verd)
        if k>0:
            tube((end,yy,z-.43),(end+.086,yy,z-.43),.183,burnt,16)
            ball((end+.118,yy,z-.43),(.092,.112,.112),thread,12)
    start=V((back_at(yy,top-7)-.716,yy,top-7.36))
    cord(curved([start,start+V((3.3,0,.53)),p+V((-2.42,0,-1.64)),p]),lambda a:.637+.143*cos(tau*a),burnt,16)
    for s in [-1,1]:
        side=V((0,s*.635,0))
        cord(curved([start+side,start+side+V((3.3,0,.53)),p+side+V((-2.42,0,-1.64)),p+side]),.082,verd,7)
flush('通榫 • 托颈叠涩石梁与铜抱箍',False,.042)
# Warm shadow under the lifted head and cool spill on the load-bearing stone.
light('檐反 • 石梁',(-29,136,33),4270,(.783,.859,1.),8,(-42,148,41),'AREA')
# Less regular edge shine, fine tearing at the banner hems, soot by the lanterns.
for ob in group(31).objects:
    if ob.type!='MESH' or ob.data.shape_keys or not ob.name.startswith(('錯甲','吻鬚','角','眉','髯','須','须','鬚','刺')):continue
    v=xyz(ob)
    v[:,0]+=.029*np.sin(v[:,1]*4.15+v[:,2]*2.86)*np.sin(v[:,2]*3.47)
    v[:,2]+=.022*np.cos(v[:,1]*6.8-v[:,0]*3.42)
    update(ob,v)
for flag in [o for o in sc.objects if o.name.startswith('风幡 •')]:
    v=xyz(flag)
    amount=np.clip((v[:,2].max()-v[:,2])/np.ptp(v[:,2]),0,1)
    x=v[:,0]
    change=np.zeros_like(v)
    change[:,1]=amount**1.91*(.317*np.sin(2.14*x+amount*6.5)+.125*np.sin(5.7*x+amount*2))
    change[:,2]=amount**6*(.197*np.sin(6.41*x)+.438*np.cos(3.158*x)+.08*np.sin(75*x))
    if flag.data.shape_keys:
        for key in flag.data.shape_keys.key_blocks:
            a=np.empty_like(v);key.data.foreach_get('co',a.ravel());key.data.foreach_set('co',(a+change).ravel())
    update(flag,v+change)
floor=BVHTree.FromObject(obj('融冰镜地'),bpy.context.evaluated_depsgraph_get())
for x,y in [(-19,114),(-17.3,113),(-4.03,110.),(4.347,113.11),(-1.54,108.149),(.47,109.173)]:
    for i in range(162):
        a=x+u(-1.28,1.28);b=y+u(-2.,2.)
        p=floor.ray_cast((a,b,18.21),(0,0,-1),.43)[0]
        if p is None:continue
        p.z+=.002
        if i%9:
            ball(p,(u(.007,.054),u(.009,.078),u(.002,.014)),pick(['冷灰 • 香灰','炭','靴痕 • 沾泥','雪泥 • 融化']),7)
        else:
            d=u(0,tau);tube(p,p+V((.179*cos(d),.179*sin(d),.0)),.0052,pick(['炭','竹']),6)
flush('香尽 • 水磨石上的灰根和断签',True)
light('长阶 • 迎雪轮廓',(2.3,-1.85,4.67),187,(1,.596,.287),2.5,(-.37,-5,1.48),'AREA')
light('香前 • 纸灯高光',(-.38,34.91,12.917),18,(1,.725,.496),.78,(1.258,35.946,12.423),'AREA')
light('引路 • 云隙',(-3.79,109.125,23.89),669,(1,.623,.286),3.89,(.05,105.629,19.653),'AREA')
obj('长明金身').data.energy=81700
obj('法轮').data.energy=79200
for name,p,s,az in [('楼间流云',(-34,171,33),(46,26,11),.17),('高空卷云',(36,297,168),(193,75,42),.238),
                    ('楼间流云',(48,164,41),(66,21,13),-.216)]:
    box((0,0,0),s,name)
    o=flush('幕间 • 过殿云影');o.display_type='WIRE';o.rotation_euler=(0,az,.21)
    for f in (359,721):
        o.location=V(p)+V((13.62,-2.71,1.09))*((f-540)/362)
        o.keyframe_insert('location',frame=f)
# Begin on the snowy path at shoulder height, raising the lens only after the exchanged looks.
framecamera('01   雪路初见',1,120,(-.73,-10.879,1.073),(1.131,-7.67,1.43),(-.015,-4.46,1.147),(-.184,-4.33,1.62),24.56,5.89,3.4,5.6)
c=obj('01   雪路初见')
for f in range(0,123):
    c.location=tuple(curve(c,'location',i).evaluate(f)for i in range(3))
    t=f/120
    aim=V((-.063,-4.09,1.132+.583*t+.933*t**4))
    c.rotation_euler=(aim-c.location).to_track_quat('-Z','Y').to_euler()
    c.keyframe_insert('rotation_euler',frame=f)
# Keep the existing crane path. Ease the viewing axis towards the uphill walker at mid-shot.
c=obj('02   入云栈');samples=[]
for f in range(120,267):
    sc.frame_set(f)
    focus=(obj('栈客 • 1').location+obj('栈客 • 2').location)*.5+V((0,0,.91))
    a=-c.matrix_world.col[2].xyz
    d=a.lerp((focus-c.location).normalized(),.375*sin((f-121)*pi/144)**2)
    samples.append((f,d.to_track_quat('-Z','Y').to_euler(),(focus-c.location).length))
for f,e,m in samples:
    c.rotation_euler=e;c.keyframe_insert('rotation_euler',frame=f)
    c.data.dof.focus_distance=m;c.data.dof.keyframe_insert('focus_distance',frame=f)
framecamera('03   一炷香',265,96,(.814,32.59,12.138),(1.985,33.236,12.38),(1.583,35.782,12.175),(1.471,35.89,12.386),51.48,3.388,2.721,4.4)
framecamera('04   苍龙照壁',361,168,(-22.719,101.11,18.778),(-16.239,105.94,19.287),(-22.11,136,24.951),(-28.08,148.7,43.74),16.6,8.074,29.,8.)
framecamera('05   须弥金身',529,192,(-3.878,97.91,18.584),(1.485,102.765,19.19),(-.82,211,54.92),(.79,213,72.71),14.89,7.89,8.41,9.)
sc.frame_set(192)
