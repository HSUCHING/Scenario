"""A pair of climbing adults. Stance is keyed in stair coordinates, in metres."""
col('48  问雪 • 山门行人')
mat('蓑呢',(.048,.065,.068),.89,scale=.071,bump=.0012,weather=.76)
mat('靛青棉',(.022,.047,.089),.89,scale=.14,bump=.0016,weather=.87)
mat('绛披风',(.286,.022,.008),.86,scale=.227,bump=.002,weather=.82)
mat('油纸 • 桐油',(.641,.457,.28),.72,scale=.12,bump=.0007,weather=.91)
mat('油纸 • 冬枣',(.289,.046,.024),.705,scale=.109,bump=.0008,weather=.7)
mat('雪边',(.773,.877,.964),.83,scale=.12,bump=.003,weather=.43)
for m in ('油纸 • 桐油','油纸 • 冬枣'):
    principled(m).inputs['Transmission Weight'].default_value=.13
def traveller(num,x,step0,period,delay,robe,mantle,paper,level=False):
    def pose(t):
        travel=t-.48
        center=V((.042*cos(t*pi),0,.769+.016*sin(2*pi*(t-.11))))
        hip=center
        # During the swing the boot rises before the toe advances. The other sole stays planted.
        knees=[];ankles=[]
        for j,sign in enumerate((1,-1)):
            n=math.floor(t)
            swing=n%2!=j
            s=t-n
            k=max(0,min(1,(s-.14)/.774)) if rev>=9 and not level else max(0,min(1,(s-.043)/.91))
            k=k*k*(3-2*k)
            dy=(n-1+2*k if swing else n)-travel
            z=(n-1+2*k if swing else n)-t
            h=.18*z+(.203*sin(pi*(k**.72)) if swing else 0)
            if rev>=9:
                # Start clearing the nosing before the toe crosses the riser.
                h=.18*z+(.215*sin(.5*pi*min(s/.42,(1-s)/.58))**1.24 if swing else 0)
            if level:
                h=.074*sin(pi*s)**2 if swing else 0
                dy*=1.24
            ankle=V((sign*.108,.4*dy-.036,h+.09))
            top=hip+V((sign*.096,0,0))
            length=(ankle-top).length
            assert length<.942,(length,t)
            tangent=(ankle-top).normalized()
            forward=(V((0,1,0))-tangent*tangent.y).normalized()
            knee=.5*(top+ankle)+forward*sqrt(.471**2-(length/2)**2)
            boot=V((sign*.108,.4*dy+.007,h))
            ball(boot+V((0,0,.049)),(.076,.139,.047),dark,16)
            ball(boot+V((0,0,.073)),(.071,.123,.058),'蓑呢',16)
            for start,end,r1,r2 in [(ankle,knee,.068,.092),(knee,top,.094,.11)]:
                tube(start,end,r1,robe,16,r2)
            ball(knee,(.093,.095,.1),robe,12)
            knees.append(knee);ankles.append(ankle)
        # Folded coat, knee-driven fullness and delayed travelling creases.
        def robe_mesh(profile,m,n):
            rows=[]
            for z,w,d,y,wind in profile:
                for i,(c,s) in enumerate(trig(n)):
                    a=tau*i/n
                    leg=0 if c>=0 else 1
                    roll=.022*sin(8*a+.63*z)+.026*cos(15*a+z*3)+.034*sin(18*a+z*1.46+.33*sin(pi*t))
                    advance=max(0,knees[leg].y-.083)*max(0,s)**1.4*wind
                    lift=(ankles[leg].z-.09)*wind*.65
                    fl=wind*(.04*sin(6*a+pi*t)+.024*sin(11*a+1.37*pi*t))
                    rows.append(center+V((w*c*(1+roll)+.071*wind*sin(pi*(t-.23)),
                        y+s*d*(1+roll)+advance+fl,z+lift+fl*.37)))
            add(rows,strip(n,len(profile),True),m)
        robe_mesh([(-.53,.272,.312,-.056,1),(-.51,.268,.31,-.051,.98),(-.38,.254,.265,-.03,.94),
             (-.19,.211,.19,0,.63),(-.08,.196,.173,0,.21),(.07,.168,.147,.024,0),
             (.23,.181,.142,.063,0),(.405,.225,.141,.109,0),(.495,.197,.135,.112,0),(.54,.077,.095,.142,0)],robe,56)
        robe_mesh([(-.22,.259,.21,-.045,.41),(.067,.207,.175,.005,.18),
                   (.36,.244,.194,.091,0),(.456,.283,.186,.118,0),(.53,.193,.149,.138,0),(.551,.109,.116,.15,0)],mantle,52)
        neck=center+V((0,.143,.543))
        ball(neck+V((0,.028,.104)),(.121,.143,.164),'蓑呢',24)
        ball(neck+V((0,-.075,.099)),(.119,.102,.128),mantle,22)
        ball(neck+V((0,.05,.125)),(.118,.127,.14),mantle,20)
        ball(neck+V((0,.014,-.004)),(.148,.153,.082),mantle,20)
        hand=center+V((.191,.269,.37))
        for sign in (-1,1):
            shoulder=center+V((.195*sign,.103,.417))
            elbow=center+V((.28*sign,.071+.051*sin(pi*t),.17))
            end=hand if sign>0 else center+V((-.241,.075-.137*cos(pi*t),-.09))
            cord(curved([shoulder,elbow,end]),lambda h:.112-.049*h,robe,16)
            ball(elbow,(.098,.101,.108),robe,12)
            ball(end,(.051,.063,.065),'土布',12)
        # Strap and small palm-fibre satchel across the back.
        cord(curved([center+V((.149,.062,.523)),center+V((.164,-.077,.414)),center+V((.03,-.148,.213)),center+V((-.178,-.184,-.038))]),.019,'竹',9)
        ball(center+V((-.152,-.173,-.022)),(.164,.088,.139),'土布',18)
        cord(curved([center+V((-.278,-.204,.019)),center+V((-.152,-.254,-.038)),center+V((-.027,-.216,.017))]),.012,'檀木',8)
        return hand
    def origin(t):
        if level:return V((x,step0+.496*(t-.48),17.945))
        return V((x,.2+.4*(step0+t-.48),.18*(step0+t+1)+.006))
    poses=[];grips=[]
    for i in range(period*2):
        t=i/period;grips.append(pose(t))
        poses.append(np.asarray(vs,'f').copy())
        if i==0:person=flush(('朝圣 • ' if level else '拾级 • ')+str(num),True)
        else:vs.clear();ma.clear();mi.clear();fs.clear();shading.clear()
    person.shape_key_add(name='起步',from_mix=False)
    for i,v in enumerate(poses):
        block=person.shape_key_add(name='踏步 %02d'%i,from_mix=False)
        block.data.foreach_set('co',v.ravel())
        for f in range(i-delay-2*period+(360 if level else 0),(722 if level else 266)+2*period,2*period):
            for k in [-1,0,1]:
                block.value=float(k==0);block.keyframe_insert('value',frame=f+k)
    for layer in person.data.shape_keys.animation_data.action.layers:
        for st in layer.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
    if level:
        # Grip, short handle and a swaying, ribbed shade. Motion follows the right hand.
        for s in (-1,1):
            tube((0,0,0),(s*.105,0,-.166),.006,burnt,6)
        for z in [-.187,-.475]:
            lathe((0,0,z),[(0,0),(0,.132),(.029,.134),(.032,0)],burnt,16)
        lathe((0,0,0),[(-.452,.095),(-.389,.149),(-.291,.158),(-.19,.105)],'灯笼',20)
        for c,d in trig(8):cord([(r*c,r*d,z)for z,r in [(-.452,.095),(-.389,.15),(-.291,.16),(-.19,.106)]],.004,'竹',6)
        lamp=flush('提灯 • '+str(num),True)
        warm=light('随行灯 • '+str(num),(0,0,0),2.74,(1,.34,.093),.13)
        for f in range(358,724):
            t=(f+delay-360)/period
            keypose(person,f,origin(t))
            hand=origin(t)+grips[(f+delay-360)%(2*period)]
            keypose(lamp,f,hand,(.117*sin(pi*t+.4),.099*cos(pi*t),.19*sin(pi*t)))
            keypose(warm,f,hand+V((0,0,-.34)))
        return
    # Canopy stitched between 32 curved ribs, hub and sliding stretcher.
    tube((0,0,-.174),(0,0,.997),.012,'竹',12)
    for z,r in ((.527,.038),(.967,.059),(-.16,.024)):
        lathe((0,0,z),[(-.051,r),(.034,r),(.043,r*.6)],bronze,18)
    for j in range(32):
        def canopy(t,a):
            r=.832*t
            return V((r*cos(a),r*sin(a),.938-.215*t**1.32-.076*t**5-.014*sin(16*a)**2*t))
        a=j*tau/32
        plate=[canopy(i/15,a+k*tau/128)for i in range(16)for k in range(5)]
        add(plate,[q[::-1] for q in strip(5,16)],paper)
        cord([canopy(t/15,a) for t in range(16)],.006,'竹',7)
        cord([canopy(1,a+k*tau/128)for k in range(5)],.009,'朱绸',6)
        tube((0,0,.54),canopy(.51,a),.005,'竹',6)
        for i in range(3):
            q=canopy(u(.06,.97),a+u(.013,.18))
            ball(q,(u(.009,.059),.023,.009),'雪边',8)
    parasol=flush('桐油伞 • '+str(num),True)
    for o in (person,parasol):
        o['步长秒']=period/24;o['起阶']=step0;o['延迟帧']=delay
    for f in range(-1,267):
        t=(f+delay)/period
        keypose(person,f,origin(t))
        keypose(parasol,f,origin(t)+grips[(f+delay)%(2*period)],(.095+.045*sin(pi*t),-.205+.049*sin(pi*(t-.24)),.134*sin(pi*t)))
traveller(1,.68,3,18,2,'靛青棉','绛披风','油纸 • 桐油')
traveller(2,-1.01,17,21,11,'蓑呢','土布','油纸 • 冬枣')
