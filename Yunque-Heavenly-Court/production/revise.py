from pathlib import Path
src=Path('production/R1.py').read_text()
def edit(a,b):
    global src
    assert a in src,a
    src=src.replace(a,b)
def block(a,b,c):
    global src
    i=src.index(a);j=src.index(b,i);src=src[:i]+c+src[j:]
edit("(.52,.736,1.,1)","(.32,.713,1.23,1)")
edit("wire(.43,bg,1)","wire(.89,bg,1)")
edit("(-49,-26,76),2.35,(1,.832,.645),.14","(-55,-12,67),1.69,(.71,.82,1.),.091")
edit("(.54,.70,.93),.32","(.49,.71,.99),.19")
edit("(.94,.99,1.04)","(.88,1.04,1.22)")
edit("(.67,.75,.82)","(.62,.77,.98)")
edit("(.81,.395,.107),.385,.84,scale=3.75,bump=.018,weather=.53","(.56,.323,.097),.49,.77,scale=5.65,bump=.025,weather=.83,coord=(1.7,1.7,.51)")
edit("(.28,.127,.045),.38,.76,scale=.23,bump=.00165,weather=.92","(.17,.089,.041),.47,.72,scale=.19,bump=.00125,weather=.98")
edit("(.72,.384,.103),.26,.85","(.48,.263,.073),.32,.83")
edit("(.17,.079,.031,1)","(.064,.084,.062,1)")
edit("(.017,.105,.082,1)","(.013,.058,.041,1)")
edit("wire(.56 if m!='古铜' else .52,mask,1);wire(.69,mask,2)","wire(.57 if m=='朱漆' else .512,mask,1);wire(.64,mask,2)")
edit("mat('岩层',(1.12,1.18,1.24),.93,0,'rock_face_03',9,.38","mat('岩层',(.63,.79,.92),.93,0,'rock_face_03',6.7,.52")
edit("wire(.77,nd,1)","wire(1.84,nd,1)")
edit("wire(.72,mask,1);wire(.91,mask,2)","wire(1.18,mask,1);wire(1.42,mask,2)")
edit("wire(geo.outputs['Normal'],sep)","wire(geo.outputs['Normal'],sep)")
edit("(-6,24,14.5),730,(1,.414,.126)","(-6,24,14.5),424,(1,.46,.205)")
edit("(13,61,40),29000,(1,.79,.56),13","(18,73,43),11640,(1,.82,.49),8")
edit("(.31,.154,.07)","(.18,.117,.065)")
edit("glow=3.2","glow=1.82")
edit("glow=1.4","glow=.91")
edit("(.32,.713,1.23,1)","(.28,.692,1.22,1)")
edit("38*s*s,radius=.39*s","17*s*s,radius=.39*s")
edit("69*s*s,radius=.41*s","42*s*s,radius=.41*s")
edit("(.0051,", "(.0051,") if "(.0051," in src else None
edit("volume('寒岚',.0051","volume('寒岚',.0043")
edit("(.58,.061,.021),.39,scale=.1,bump=.0011","(.36,.024,.011),.48,scale=.21,bump=.0006")
edit("(.53,.226,.045)", "(.53,.226,.045)") if "(.53,.226,.045)" in src else None
edit("(.68,.78,.9,1)","(.59,.72,.87,1)")
edit("def crag(x,y,z,rx,ry,h,n,k):","""def crag(x,y,z,rx,ry,h,n,k):
    if y>=95 or (n>35 and 25<y<90):n=int(n*2.6);k=int(k*3.1)""")
edit("w=r*(1+.33*g+.18*q+.12*sin(8*t+phase))","""fracture=fnoise(c*10+phase,s*10,t*9)
            cleft=.088*max(0,1-abs(fracture)*5.9)
            w=r*(1+.29*g+.135*q+.11*sin(8*t+phase)+.055*fracture-cleft+.023*sin(t*94+c*3))""")
edit("t+.067*g+.044*q","t+.048*g+.018*q")
edit("crag(1,126,-9,26,19,66,46,53)","crag(3,131,-9,28,17,61,46,53)")
edit("z=h+.015+.107*g+min(.135,.009*x*x)+.015*sin(4*x-y)","""trail=abs(x-.36*sin(y*.51)-.42)
            shoulder=min(1,max(0,(trail-1.21-.72*g-.12*cos(y*2.4))*.84))
            z=h-.016+.062*g+.099*shoulder+.015*fnoise(x*6,y*4)
            if abs(x)>.92 and shoulder>.05:z+=.047*max(0,cos(y*.77+x*1.6))
            if j==0:z-=.09""")
edit("nx=74;v=[]","nx=146;v=[]")
edit("flush('融雪 · 迎风阶沿',True)","""flush('融雪 · 迎风阶沿',True)
wet=random.Random(2347).uniform
for i in range(59):
    Y=.4*i+.2;h=(i+1)*.18
    for j in range(3):
        x=.4+.36*sin(Y*.51)+wet(-1.28,1.28)
        y=Y+wet(-.077,.06)
        a=wet(.128,.42);b=wet(.033,.081)
        v=[(x,y,h+.006)]
        for c,t in trig(22):
            fac=wet(.71,1.2)
            v.append((x+a*c*fac,y+b*t*fac,h+.004))
        add(v,[(0,k+1,(k+1)%22+1)for k in range(22)],'融水')
flush('踏步上的浅水洼')""")
edit("tube(p-direction*.27*L*f,q,.149*L*f,'松',7,.021*L)","""tube(p-direction*.27*L*f,q,.031*L*f,'枝',6,.006*L)
                tips=random.Random(int(1e6*(p.x+p.y+p.z)))
                for spr in range(7 if high else 3):
                    stem=p.lerp(q,tips.uniform(-.55,.95))
                    length=L*f*tips.uniform(.17,.35)
                    tip=stem+direction*length*.53+side*length*tips.uniform(-.85,.85)+V((0,0,-length*tips.uniform(.08,.71)))
                    tube(stem,tip,.065*L*f,'松',6,.006*L)
                    if high:
                        for h3 in range(5):
                            origin=stem.lerp(tip,tips.random())
                            needle=origin+V((tips.uniform(-.084,.084),tips.uniform(-.084,.084),tips.uniform(-.122,.023)))*L
                            tube(origin,needle,.013*L,'松',3,.0004,False)
                    if spr%3!=2:
                        crown=stem.lerp(tip,.35)+V((0,0,.036*L*f))
                        ball(crown,(length*.38,length*.29,length*.162),'雪',6)""")
edit("tube(p-direction*.22*L*f+k,q+k,.13*L*f,'霜',7,.014*L)","")
edit(")),.031*L,'松',4,.001)",")),.009*L,'松',4,.001)")
edit("(.89 if s<0 else .38)","(.89 if s<0 else .38)")
edit("o.data.materials.clear();o.data.materials.append(materials['鎏金'] if '.b' not in o.name else materials['古铜'])","""o.data.materials.clear();o.data.materials.append(materials['鎏金'] if '.a' in o.name else materials['莲台铜'] if '.c' in o.name else materials['古铜'])
    if '.c' in o.name:
        mod=o.modifiers.new('厚重莲瓣','SOLIDIFY');mod.thickness=.139;mod.offset=.3;mod.use_even_offset=False""")
edit("mat('火芯',(1,.38,.046),bump=0,glow=34)","""mat('莲台铜',(.31,.18,.069),.56,.67,scale=5.72,bump=.046,weather=.98,coord=(1.6,1.6,.49))
mat('积蜡',(.51,.093,.042),.56,scale=.126,bump=.00057)
mat('烟垢',(.043,.029,.019),.68,.27,scale=.041,bump=.00024)
mat('素纸',(.62,.474,.305),.83,scale=.042,bump=.00022)
mat('火芯',(1,.61,.16),bump=0,glow=7.25)
mat('焰根',(.081,.19,.45),bump=0,glow=1.71)
mat('焰尖',(1,.213,.009),bump=0,glow=3.78)""")
edit("mat('火苗',(1,.165,.012),bump=0,glow=13)","mat('火苗',(1,.165,.012),bump=0,glow=3.25)")
edit("wire(.08,bs,'Subsurface Weight');wire(.013,bs,'Subsurface Scale')","wire(.39,bs,'Subsurface Weight');wire(.022,bs,'Subsurface Scale')")
edit("light('门内反光',(1.33,33.45,13.5),79,(1,.531,.267)","light('门内反光',(1.33,33.45,13.5),28,(1,.641,.427)")
edit("light('雪地回光',(2.45,36.61,13.6),198","light('雪地回光',(2.45,36.61,13.6),117")
edit("(.184+.115*sin(t))","(.184+.115*sin(t)-.045*(t/pi)**3)")
edit("z0+.243-.083*cos(t)+.043*sin(t)","z0+.212-.068*cos(t)+.035*sin(t)")
edit("for i in range(54):\n    t=tau*i/54","""for i in range(54):
    t=tau*i/54""")
edit("for j in range(114):","""lathe(cen,[(.26,.154),(.29,.163),(.293,.176)],'烟垢',82)
for j in range(114):""")
edit("wire(6.,amp,1)","wire(12.5,amp,1)")
block('    lathe(p,[(.111,r)','    if z==z0:',"""    E=random.Random(int((x+y)*4623));e=E.uniform
    heights=[(.11,1.05),(.124,1),(.132,1.001),(.136+H*.48,1),(.1+H,.997),(.121+H,1.013),(.126+H,.95),(.115+H,.78),(.105+H,.62),(.104+H,.001)]
    v=[]
    for i,(h0,r0) in enumerate(heights):
        for c,t in trig(64):
            w=r*r0*(1+.027*sin(c*6+t*14+x))
            delta=(.007*cos(c*7+x)+.005*sin(t*8+x+y)-.012*max(0,-t)) if i in [4,5,6,7] else 0
            v.append((x+w*c,y+w*t,z+h0+delta))
    add(v,strip(64,len(heights),True),'烛蜡')
    for j in range(14):
        t=u(0,tau);length=u(.012,H*.83);rr=u(.004,.012)
        px,py=x+r*cos(t),y+r*sin(t)
        coeff=e(.33,1)
        v=[]
        for k in range(19):
            g=k/18;ang=t+.093*sin(g*6+j)
            rad=rr*coeff*(.37+.89*g**4+.76*exp(-((g-.081)*12)**2))*(.16 if k==0 else 1)
            for ci,si in trig(9):
                v.append((x+.972*r*cos(ang)+rad*ci,y+.972*r*sin(ang)+rad*si,z+.117+H-length*(1-g)))
        add(v,strip(9,19,True),'积蜡')
    for j in range(11):
        a=e(0,tau);rad=e(1.06,1.69)*r;w=e(.009,.027)
        ball((x+cos(a)*rad,y+sin(a)*rad,z+.122),(w,w*.87,e(.002,.009)),'积蜡',14)
    h=z+.104+H
    tube((x,y,h-.002),(x+.002,y,h+.023),.00195,'炭',10,.0012)
    tilt=e(-.011,.013);height=e(.038,.062)
    flame=[(0,.0008),(.06,.0048),(.18,.0061),(.32,.0068),(.46,.0051),(.68,.0028),(.82,.0014),(1,.00018)]
    for j in range(len(flame)-1):
        add([(x+c*w+tilt*v**1.81+.002*sin(v*5+x),y+s*w+.0015,h+.014+v*height)for v,w in flame[j:j+2]for c,s in trig(18)],strip(18,2,True),['焰根','火苗','火芯','火芯','焰尖','焰尖','火苗'][j])
""")
edit("l.data.energy=5.7+u(-.78,.84)","l.data.energy=1.21+u(-.174,.19)")
edit("2.19,35.175,.422,.057","2.19,35.175,.372,.047")
edit("for j in range(5):\n    y=34.792","""for j in range(5):
    y=34.792""")
edit("box((x,y,z),(.42,.201,.013),pick(['棉纸','棉纸','青绿']),.04*j-.07)","""mm=pick(['棉纸','棉纸','青绿'])
    roll=.04*j-.07
    for q in range(5):
        box((x+.0012*cos(2*q+j),y+.0016*sin(q),z-.0056+.0028*q),(.42+.0028*cos(j+q),.201+.0042*sin(q),.0024),mm if q in [0,4] else '素纸',roll)
    if j==4:
        for r in range(3):
            v=[]
            for k in range(13):
                for i in range(27):
                    a=(i-13)*.016;b=(k-6)*.016
                    v.append((x+a*cos(roll)-b*sin(roll),y+a*sin(roll)+b*cos(roll),z+.007+.0018*r+(.013+.008*r)*(i/26)**6+.005*((k-7)/7)**4))
            add(v,strip(27,13),'素纸')
""")
edit("for i in range(54):\n    a=i*tau/54\n    ball((1.49+.281*cos(a),34.764+.083*sin(a)+.015*cos(4*a),z0+.014),(.013,.013,.014),'檀木' if i%14 else '黄铜',12)","""bead=[];prev=None
for a in np.linspace(0,tau,1001):
    pos=V((1.49+.273*cos(a)+.027*sin(3*a),34.77+.073*sin(a)+.014*cos(4*a),z0+.013))
    if not prev or (prev-pos).length>.026:
        if len(bead)>5 and (bead[0]-pos).length<.022:break
        bead.append(pos);prev=pos
for j,p in enumerate(bead):
    ball(p,(.0124,.0125,.0126),'檀木' if j%13 else '黄铜',18)
path(bead+[bead[0]],.00255,'朱绸',7)
flush('串珠与绳结',True)""")
edit("for j in range(55):","""A=random.Random(981).uniform
for j in range(171):
    x=A(1.31,1.87);y=A(34.795,35.21);r=A(.0006,.004)
    ball((x,y,z0+.0016),(r,r*.79,r*.52),['灰','炭','灰'][j%3],6)
for j in range(12):
    a=A(0,6.3);b=A(.056,.118);r=A(.002,.014)
    ball((1.084+b*cos(a),35.08+b*sin(a),z0+.0015),(r,r*.9,r*.25),'积蜡',9)
for j in range(55):""")
Path('production/build.py').write_text(src)
