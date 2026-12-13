from pathlib import Path
p=Path(__file__).resolve().parent
def read(file):
    global s,path
    path=p/'second'/(file+'.py');s=(p/(file+'.py')).read_text()
def sub(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
def splice(a,b,c):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+c+s[j:]
def save():path.write_text(s)
read('court')
sub('dest=pdir.parent','dest=pdir.parent.parent')
sub('云阙_HeavenlyCourt.blend','云阙_天宫精修.blend')
sub("default_value=.00146","default_value=.00082")
sub("(.44,.695,.91,1)","(.312,.556,.773,1)")
sub("(.81,.462,.192),.32,.87,scale=14.5,bump=.016,weather=.37","(.571,.313,.099),.397,.827,scale=12.5,bump=.019,weather=.731")
sub("(.58,.264,.072),.41,.81","(.37,.167,.048),.455,.753")
sub("(.94,.496,.123),.36,.68,scale=.27,bump=.0019,glow=.39","(.67,.329,.092),.396,.74,scale=.31,bump=.0025,glow=.133")
sub("(.99,.674,.303),.3,.64,scale=.47,bump=.003,glow=2.55","(.97,.581,.194),.31,.69,scale=.47,bump=.003,glow=1.64")
sub("mat('孔雀釉',","""mat('青烟铜',(.092,.041,.016),.54,.57,scale=.204,bump=.00163,weather=.8)
mat('琉璃烛油',(.122,.043,.009),.159,.37,scale=.099,bump=.00043)
mat('深檐',(.029,.023,.019),.76,scale=.83,bump=.02)
mat('青金',(.016,.056,.066),.35,.42,scale=.46,bump=.0021)
mat('孔雀釉',""")
sub("sc.frame_set(665)","sc.frame_set(621)")
sub("sc.cycles.samples=20;sc.cycles.adaptive_threshold=.063;sc.cycles.volume_step_rate=2.","""sc.cycles.samples=20;sc.cycles.adaptive_threshold=.063;sc.cycles.volume_step_rate=5.5
sc.cycles.volume_max_steps=212
sc.view_settings.exposure=.25
sc.cycles.sample_clamp_direct=12.0
sc['版本']='天宫精修 · 复核上院静帧 432、621'
""")
save()
read('spaces')
splice("            beam(P+H*.35*h","            tcount=9", """            # Screen walls set back from the outer posts; inner warm windows remain shaded by deep eaves.
            F=point(0,r*.79,0);G=point(1,r*.79,0)
            beam(F+H*.41*h,G+H*.41*h,.24,h*.831,'深檐')
            ledge=point(0,r*1.048,.027);opp=point(1,r*1.048,.027)
            beam(ledge,opp,r*.426,.231,'梁')
            T=random.Random(int(x*6521+z*9898+i*321+j*897))
            for b in range(3):
                w1=F.lerp(G,(b+.09)/3);w2=F.lerp(G,(b+.91)/3)
                panel=T.choices(['窗纸','窗影','灯纱','青金'],[34,35,9 if j%3==0 else 2,22])[0]
                beam(w1+H*.411*h,w2+H*.411*h,.302,h*.308,panel)
                for l in range(5):
                    v=w1.lerp(w2,l/4)
                    tube(v+H*.229*h,v+H*.599*h,.058 if l%4 else .108,'梁',5)
            for zfrac in [.264,.322,.49,.569]:
                beam(F+zfrac*h*H,G+zfrac*h*H,.445,.08,'檀木')
            for k in range(3):
                p=P.lerp(Q,k/3)
                tube(p,p+H*h*.746,.196 if k else .283,'朱漆',10,.159 if k else .23)
                for st in range(3):
                    ctr=p+H*(h*.557+st*.242)
                    ax=(Q-P).normalized()*(.24+st*.18)
                    beam(ctr-ax,ctr+ax,.58,.225,['泥金','青绿','朱漆'][st])
                    tube(ctr+H*.134,ctr+H*.258,.23+st*.082,'梁',8)
                tube(p+.18*H,p+.34*H,.32,'泥金',9)
            for b in [.13,.627,.69]:
                beam(P+b*h*H,Q+b*h*H,.43,.128,'梁' if b!=.627 else '缂金')
            if j%3!=1:balustrade(ledge,opp,3,'梁',.94,'泥金')
            else:
                for d in [.24,.76]:
                    v=P.lerp(Q,d)+.55*h*H
                    lathe(v,[(-.99,.073),(-.8,.174),(-.28,.18),(-.18,.069)],'灯纱' if i%3 else '朱绸',8)
""")
sub("add(pts,strip(tcount,rows),'孔雀釉' if j%3 else '泥金')","""add(pts,strip(tcount,rows),'孔雀釉' if j%4 else '泥金')
            add([q-H*.176 for q in pts],[face[::-1]for face in strip(tcount,rows)],'深檐')
            for k in range(8):
                cord([wing(k/8,f/6)+H*.051 for f in range(7)],.067,'青金',5)
                beam(wing(k/8,0)-H*.169,wing(k/8,.49)-H*.173,.131,.146,'梁')""")
sub("1.366-.625*f","1.464-.727*f")
sub("73,213,22,9.65,13,6.48","80,224,22,9.65,13,6.85")
sub("58,162,14,5.91,9,4.77","64,166,14,5.91,9,4.66")
save()
read('halls')
sub("inset=-.91*k","inset=(-1.34 if elite else -.91)*k")
sub("pick(['窗纸','窗纸','灯纱','窗影','窗影']) if elite","pick(['窗纸','窗影','灯纱','深檐','窗影','窗纸','青金']) if elite")
sub("panel=pick(['窗纸','窗影','灯纱','深檐','窗影','窗纸','青金'])","panel=random.Random(round(mid*132.73+z*433)+axis+int(s*51)).choice(['窗纸','窗影','灯纱','深檐','窗影','窗纸','青金'])")
# Preserve scene variant identity for the upper plaza without shifting placement of lower tiers.
save()
read('aureole')
sub("(92,163,219),493000,(1,.741,.37),54","(116,212,209),202000,(1,.764,.446),38")
sub("98700,(1,.67,.451)","29500,(1,.71,.52)")
sub("317000,(1,.76,.49)","177000,(1,.76,.49)")
sub("log('nimbus')","""# Recess dirt on the gilding. Only close neighbouring surfaces contribute.
for matname in ['赤金','莲华']:
    tr=materials[matname].node_tree;node,wire=shader(tr);bs=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED')
    base=bs.inputs['Base Color'].links[0].from_socket
    ao=node('ShaderNodeAmbientOcclusion',-545,925);ao.samples=3;ao.only_local=True
    wire(5.95,ao,'Distance')
    val=node('ShaderNodeValToRGB',-285,825)
    ramp(val,[(0,(.091,.087,.086)),(.68,(.423,.377,.354)),(1,(.912,.861,.799))])
    wire(ao.outputs['AO'],val)
    shade=node('ShaderNodeMixRGB',142,828,blend_type='MULTIPLY');wire(.93,shade);wire(base,shade,1);wire(val.outputs[0],shade,2);wire(shade.outputs[0],bs,'Base Color')
log('nimbus')""")
save()
read('cloud')
sub("wire(.666,clip,1);wire(.939,clip,2)","wire(.714,clip,1);wire(.942,clip,2)")
sub("(.587,.814,1.,1)","(.56,.78,1.,1)")
sub("vapor('高空卷云',.128,.056,19.,.9)","vapor('高空卷云',.15,.091,19.,.32)")
sub("vapor('楼间流云',.172,.096,14.,.69)","vapor('楼间流云',.116,.154,14.,.255)")
splice("for s in [-1,1]:\n    puff((s*35","# Floating embers","""# Independent overlapping strata, with open air in front of face and gates.
for v,d,m,a,b in [
    ((-32,132,18),(44,42,12),0,-.33,.12),
    ((28,158,20),(46,39,18),0,.14,-.16),
    ((-58,175,23),(81,63,38),1,.51,-.2),
    ((57,173,27),(67,51,36),1,-.25,.26),
    ((65,218,64),(59,46,35),1,-.48,-.06),
    ((-51,204,77),(67,54,32),1,.34,.34),
    ((-24,213,68),(33,25,24),0,.14,.23),
    ((33,211,85),(48,35,30),1,-.67,-.25),
    ((94,275,119),(112,69,57),1,.33,.21),
    ((-111,275,117),(115,81,47),1,-.18,-.43),
    ((-24,325,121),(162,67,42),1,-.19,-.09),
    ((46,347,151),(199,85,59),1,-.23,.12)]:
    puff(v,d,'高空卷云' if m else '楼间流云',a,b)
""")
sub("wire(.834,mul);wire(sky0,mul,1);wire(dye.outputs[0],mul,2)","""wire(.998,mul);wire(sky0,mul,1);wire(dye.outputs[0],mul,2)
bg.inputs['Strength'].default_value=.79
wash=node('ShaderNodeMixRGB',-148,1329,blend_type='MULTIPLY')
wire(.81,wash);wire(mul.outputs[0],wash,1);wire((.102,.521,.644,1),wash,2)""")
sub("wire(mul.outputs[0],bl,2)","wire(wash.outputs[0],bl,2)")
save()
read('dragon')
sub("def girth(t):return .24+3.84*min(1.,t*2.75)**.68*(1-.275*t+.08*sin(t*9))","""def girth(t):return .24+3.52*min(1.,t*2.75)**.68*(1-.232*t+.109*sin(t*14))""")
sub("for j in range(4,len(spline)-3,2):","for j in range(4,len(spline)-3):")
sub("for m in range(7):","for m in range(9):")
sub("z=(m-3)*.38+.09*(j%4)","z=(m-4)*.322+.133*(j%2)")
splice('        patch=[','    tube(p-q*r',"""        # Curved scale shells with recessed roots and a raised bronze tip.
        pts=[]
        for kk in range(5):
            t1=kk/4
            for off in np.linspace(-.202,.202,6):
                off2=off*(1-.62*t1**2)
                nrm=a*cos(z+off2)+q*sin(z+off2)
                dome=r*(1+.089*sin(pi*t1)*cos(off*6.3)+.026*t1)
                pts.append(p+nrm*dome+d*(.179-t1*.403)*r)
        add(pts,strip(6,5),'石绿' if (j+m)%5 in (2,3) else '龙鳞')
        cord(pts[-6:],.029,'泥金' if (j+2*m)%3==0 else '青金',5)
    if j%3:continue
""")
sub("p-q*r*1.47-d*r*.42,r*.18,'缂金'","p-q*r*1.235-d*r*.48,r*.119,'泥金'")
sub("if not j%4:tube(p+q*r*.83,p+q*r*1.34-d*r*.41,.33,'泥金'","if not j%9:tube(p+q*r*.84,p+q*r*1.223-d*r*.39,.214,'泥金'")
sub("def headpt(x,y,z):return head+V((x,y,z))","""def headpt(x,y,z):return head+V((.768*x+.641*y,-.641*x+.768*y,z))
for s in [-1,1]:
    for j in range(6):
        cord(curved([headpt(s*(2.15+.18*j),.3*j,1.33),headpt(s*(3.3+.14*j),-2.75,.75*j-1.33),headpt(s*(4.84+.18*j),-6.86,.92*j-2.64)]),lambda f:.352*(1-f)+.06,'泥金' if j%2==0 else '龙鳞',8)
    ball(headpt(s*1.11,6.92,1.11),(.54,.67,.377),'青金',16)
    cord(curved([headpt(s*1.84,2.26,-1.16),headpt(s*2.38,4.15,-1.56),headpt(s*1.64,6.12,-1.65)]),.157,'朱漆',8)""")
sub("light('壁间光',(-27,149,69),26880,(1,.56,.198),15,head,'AREA')","""for o in C.objects:
    o.scale.z=.805;o.location.z=4.67
light('壁间光',(-27,139,58),8600,(1,.58,.24),8,(head.x,head.y,58),'AREA')""")
save()
read('candles')
splice("    tube((x,y,z+.154*k)","def tree(P,k", """    E=random.Random(round(x*723+y*71+z*355))
    lathe(P,[(.161*k,0),(.17*k,.117*k),(.179*k,.129*k),(.181*k,.107*k),(.171*k,0)],'青烟铜',12)
    ball((x,y,z+.175*k),(.104*k,.104*k,.009*k),'琉璃烛油',10)
    tube((x,y,z+.169*k),(x+.012*k,y,z+.218*k),.009*k,'炭',7,.004*k)
    if E.random()<.18:return
    wx=E.uniform(-.056,.016);wy=E.uniform(-.04,.04)
    height=E.uniform(.074,.181)
    pts=[(x+k*(r*c+wx*t*t),y+k*(r*s+wy*t*t),z+k*(.211+height*t)) for t,r in [(0,.003),(.22,.023),(.39,.028),(.65,.017),(1,.001)]for c,s in trig(8)]
    add(pts[:16],strip(8,2,True),'焰根')
    add(pts[8:32],strip(8,3,True),E.choice(['火芯','珠光','火苗','焰尖']))
    add(pts[24:],strip(8,2,True),'火苗')
""")
sub("    for m in range(2):","    for m in range(2 if n>5 else 1):")
sub("yy=111.71+i*5.53+u(-.57,.57);xx=s*u(6.14,6.49)","yy=112.1+i*5.32+u(-1.28,1.35);xx=s*u(5.83,7.14)")
sub("        tree((xx,yy,17.946),u(.72,1.26),pick([5,6,7]),True)","        if (i+s)%5!=2:tree((xx,yy,17.946),u(.62,1.31),pick([4,5,7,8]),True)")
sub("        basin((s*u(8.26,8.78),yy+1.09,17.946),u(1.11,1.42),16)","        if i%3!=1:basin((s*u(8.76,10.1),yy+u(-.93,1.59),17.946),u(.77,1.33),pick([9,11,14,17]))")
sub("(-24.38,113.68,17.946),2.18,7","(-24.38,113.68,17.946),1.79,6")
sub("(-10.26,117.5,17.946),2.05,8","(-10.26,117.5,17.946),1.58,5")
sub("2.17),k*k*54","2.17),k*k*27")
save()
