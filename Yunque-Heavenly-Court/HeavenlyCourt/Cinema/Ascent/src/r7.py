R.seed(71714)
include(src/'pilgrim.py')
# 2. Mountain pass. A diagonal traverse from the west library to an elevated prayer hall.
col('49  凌谷 • 露栈、柱廊和驻足亭')
mat('崖阴 • 赤木',(.166,.022,.011),.66,scale=2.12,bump=.024,coord=(1,1,.09),weather=.88)
wood='崖阴 • 赤木'
for x,y,z in [(-20.41,23.23,24.08),(-8.94,23.23,29.69),(-20.41,25.74,35.3),(-8.94,25.74,40.91)]:
    k=int(round((z-24.08)/5.61))
    lower=18.36 if x<-14 else 10.71
    if k%2==0:
        box((x,24.59,z-.286),(2.95,5.23,.56),'青石')
    else:
        box((x,24.59,z-.286),(2.95,5.28,.56),'青石')
    for a in (-1,1):
        xx=x+a*1.13
        if k<2:
            tube((xx,24.52,lower),(xx,24.52,z-.31),.42,wood,20,.37)
            box((xx,24.52,lower-.17),(1.47,2.21,.52),stone)
            beam((xx,24.52,lower+.2),(xx,32.34,lower-2.86),.614,.75,'梁')
        else:
            tube((xx,24.52,z-11.19),(xx,24.52,z-.32),.325,wood,20,.282)
        for i in range(4):
            box((xx,24.52,z-1.687+.33*i),(.85+i*.26,1.06+i*1.06,.308),['梁','青绿',wood,'梁'][i])
        for h in (-1,1):
            beam((xx,24.52,z-3.38),(xx,24.52+h*2.39,z-.42),.27,.31,'梁')
    balustrade((x+(-1.31 if k%2==0 else 1.31),22.07,z),(x+(-1.31 if k%2==0 else 1.31),27.07,z),5,'檀木',1.06,'霜')
    if k==3:
        # The top landing is a projecting shrine with knee braces and a side entrance.
        for a in (-1,1):
            for h in (-1,1):
                xx=x+a*1.23;yy=24.67+h*1.87
                tube((xx,yy,z),(xx,yy,z+4.48),.189,wood,16,.154)
                beam((xx,yy,z+3.13),(xx+.99*a,yy,z+4.37),.15,.21,'梁')
        cornice(x,24.67,z+4.4,3.24,3.71,2.65,'墨瓦',True,True,True)
    if k<3:
        a=V((x+(1.19 if k%2==0 else -1.19),y,z))
        b=V(((-10.14 if k%2==0 else -19.21),y,z+5.61))
        stairs(a,b,1.83,29,'青石',False)
        for d in [-.784,.784]:
            p=a+V((0,d,0));q=b+V((0,d,0))
            balustrade(p,q,8,wood,1.19,'霜')
            beam(p+V((0,0,1.075)),q+V((0,0,1.075)),.214,.083,'雪')
            for r in [.2,.48,.8]:
                beam(p.lerp(q,r)-V((0,0,.33)),(x,24.52,z-1.6),.275,.283,'梁')
        for j in range(29):
            p=a.lerp(b,(j+.5)/29)
            box((p.x,p.y-.824,p.z+.122),(.305,u(.171,.44),u(.018,.056)),'雪')
        for t in [.04,.39,.76]:
            p=a.lerp(b,t)+V((0,-.82,1))
            tube(p,p+V((0,0,1.21)),.044,'檀木',9)
            tube(p+V((0,0,1.21)),p+V((0,-.49,1.21)),.043,'檀木')
            lathe(p+V((0,-.43,.77)),[(-.36,.124),(-.214,.248),(.012,.294),(.211,.242),(.37,.115)],'灯笼',18)
            tube(p+V((0,-.43,.43)),p+V((0,-.43,.15)),.037,red,9)
            light('风雪 • 引路灯',p+V((0,-.47,.67)),u(17,33),(1,.27,.065),.39)
# Closed-end stair departure and a small link to the existing library
box((-20.4,21.57,23.81),(2.9,2.19,.53),'梁')
for d in [-1.12,1.12]:beam((-20.41+d,20.57,19.06),(-20.41+d,22.22,23.74),.32,.37,'梁')
flush('外栈 • 抱柱、悬挑梁、雪梯与灯',False,.012)
# Shift some paper bays into shade, varying by adjacent floor rather than by window.
for idx,m in enumerate((.078,.23,.61)):
    name=duplicate('窗纸','雪纸 • '+str(idx))
    onlysurface(name,m)
for c in sc.collection.children:
    if c.name[:2] not in ('04','05','06','07','08','19','20'):continue
    for o in c.objects:
        if o.type=='MESH':
            assign(o,'窗纸',pick(['雪纸 • 0','雪纸 • 1','雪纸 • 2','窗纸']))
            if R.random()<.4:assign(o,'窗影','雪纸 • 0')
# Pull away from the axial gate, allow cliff, open stair and tower to separate.
setcam('02   入云栈',121,144,(5.3,-2.4,4.37),(1.35,8.7,10.77),(-10,29,22.38),(-17.1,31.8,36.41))
obj('02   入云栈').data.lens=18.63
# 3. A second raised, ringed drum between the stone core and the lotus. The rays grazing
# the R6 parapet previously obscured the lower petals and the seat of the figure.
col('50  法台 • 二层石鼓与环形挑梁')
rise=19.75
for o in list(group(24).objects)+[obj('四十八葉')]+[o for o in sc.objects if o.name.startswith('翻瓣')]:
    o.location.z+=rise
for o in [obj('金剛座'),obj('背光架')]:
    q=xyz(o);q[:,2]+=rise*np.clip((q[:,2]-65)/12,0,1);update(o,q)
p=(0,243,0)
lathe(p,[(74.8,0),(74.8,32.5),(77.41,33.6),(78.12,33.6),(80.81,31.7),(91.47,31.7),(94.86,33.96),(96.69,34.35),(96.69,0)],slate,128)
for j in range(9):
    h=77.06+j*1.62
    r=[34.8,35.55,34.22,33.19,32.98,32.99,33.36,34.2,34.81][j]
    for i in range(44):
        a=tau*(i+j%2*.5)/44
        box((r*cos(a),243+r*sin(a),h),(tau*r/44+.046,4.61,1.598),pick([stone,slate,slate,'玄石1']),a+pi/2)
for i,(x,y) in enumerate(trig(36)):
    a=i*tau/36
    q=V((35.22*x,243+35.22*y,80.91))
    lathe(q,[(0,1.36),(.54,1.38),(1.1,1.07),(1.4,.86),(6.27,.749),(7.03,1.01),(7.39,1.3)],red,20)
    for z in (1.66,6.18):ring(q+V((0,0,z)),.868,.153,verd,24)
    for j in range(5):
        box(q+V((x*j*.35,y*j*.35,7.76+j*.785)),(1.86+j*.71,2.79+j*.65,.769),['梁',red,lapis,red,'梁'][j],a+pi/2)
    beam(q+V((.41*x,.41*y,4.1)),q+V((3*x,3*y,10.71)),.592,.75,'梁')
for h,r,w,m in [(77.52,38,.57,slate),(78.7,38.4,.326,verd),(79.61,38,.63,stone),(92.11,39.18,.49,slate),(93.11,39.7,.584,bronze),(94.21,40.58,.64,stone),(95.26,40.7,.42,old)]:
    lathe(p,[(h-w,27),(h-w,r-.75),(h,r),(h+w,r),(h+w,27)],m,160)
flush('莲台 • 叠石鼓、环柱与托梁',False,.045)
# Draw the narrower lower row over the lip. Use the stored mantle and four groups of solid leaves.
o=obj('翻瓣 • 1')
q=xyz(o)
d=q[:,:2]-[0.,243.];q[:,:2]+=d*(.177*np.clip((np.linalg.norm(d,axis=1)-29.6)/4.7,0,1))[:,None];update(o,q)
obj('05   须弥金身').data.lens=15.53
obj('05   须弥金身').data.shift_y=.028
obj('04   苍龙照壁').data.shift_y=.102
# 4. Separate cold morning from the upper sun. Two distinct light states on either side of a cut.
for o in group(47).objects:
    if 19.4<o.location.z<25:
        o.location.y+=14
        o.location.x+=(-13 if o.location.x<0 else 21)
        o.scale.z*=.68
for o in group(29).objects:
    if o.location.z in (18,20):o.scale.z*=.51
for f,day in [(0,False),(360.3,False),(360.7,True),(722,True)]:
    sun.data.energy=3.31 if day else .65
    sun.data.color=(1,.778,.509) if day else (.64,.782,1.)
    sun.data.angle=.069 if day else .225
    for key in ('energy','color','angle'):sun.data.keyframe_insert(key,frame=f)
    fog.inputs['Density'].default_value=.00124 if day else .0055
    fog.inputs['Density'].keyframe_insert('default_value',frame=f)
    bg.inputs['Strength'].default_value=.827 if day else 1.07
    bg.inputs['Strength'].keyframe_insert('default_value',frame=f)
    sc.view_settings.exposure=.18 if day else .44
    sc.view_settings.keyframe_insert('exposure',frame=f)
obj('壁间光').data.energy=6030
obj('法轮').data.energy=56400
sun.rotation_euler=V((-.86,.38,-.476)).to_track_quat('-Z','Y').to_euler()
