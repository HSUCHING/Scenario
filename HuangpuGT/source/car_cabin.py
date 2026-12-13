group="Screen & tonneau"
def wind(u,t):
    return V((u*mix(.796,.659,t),mix(.828-.251*u*u,.081-.118*u*u,t)+.043*sin(t*pi),mix(.794+.014*u*u,1.248-.044*u*u,t)+.027*sin(t*pi)))
grid(glass,[[wind(u,t) for u in vals(32,-1,1)] for t in vals(14)],flip=True)
for t,r in [(0,.028),(1,.026)]:
    tube(gloss,[wind(u,t) for u in vals(42,-1,1)],r,12)
    if t:tube(black,[wind(u,t)+Z*.023 for u in vals(42,-1,1)],.004,6)
    grid(gloss,[[wind(u,a) for u in vals(32,-1,1)] for a in [t,t+(.11 if not t else -.046)]],flip=not t)
for s in [-1,1]:
    tube(gloss,[wind(s,t) for t in vals(24)],.031,12)
    tube(black,[wind(s,t)+X*.027*s for t in vals(24)],.006,6)
    tube(coal,[wind(s,t)-Y*.018-Z*.016 for t in vals(24)],.019,9)
    grid(gloss,[[wind(u*s,t) for u in [.961,1]] for t in vals(16)])
    # mirrors
    tube(gloss,[(s*.807,.476,.777),(s*.884,.462,.831),(s*.997,.421,.856)],.026,10,spline=5)
    R=Rz(-s*.203)
    mp=V((s*1.008,.428,.899))
    sph(red,mp,(.128,.069,.06),R,26,12)
    sph(gloss,mp+R@V((0,-.032,-.009)),(.132,.047,.064),R,26,12)
    sph(silver,mp+R@V((0,-.065,-.009)),(.116,.02,.055),R,24,10)
    tube(ivory,[mp+R@V((s*.118*sin(a),.066*cos(a),-.007)) for a in vals(15,0,1.22)],.005)
    # door cards and sill
    box(coal,(.751*s,-.073,.523),(.148,1.583,.579),.065)
    box(tan,(.743*s,-.069,.573),(.174,1.405,.327),.086)
    pts=[lid(y,s*.73) for y in vals(34,-.85,.641)]
    tube(coal,[p-Z*.034 for p in pts],.049,10)
    tube(silver,[p+X*s*.032+Z*.002 for p in pts],.0065,7)
    tube(thread,[p-X*s*.043-Z*.035 for p in pts],.0025,5)
    tube(carbon,[(s*.675,-.699,.601),(s*.658,-.218,.582),(s*.66,.215,.704),(s*.666,.458,.714)],.036,8,spline=8)
    tube(silver,[(s*.637,.013,.657),(s*.629,.161,.701),(s*.648,.246,.717)],.011,7,spline=4)
    for m,r,x in [(silver,.084,.654),(coal,.079,.646)]:
        disk(m,(s*x,.184,.484),r,.013,X,36)
    for i in range(5):ring(black,(s*.636,.184,.484),.031+i*.009,.001,X,24,4)
    # deck outline and rollover fairings
    tube(gap,[lid(y,x*s) for x,y in sp([(.758,-.787),(.78,-.992),(.718,-1.295),(.491,-1.481),(0,-1.51)],8)],.0027,6)
    tube(gap,[lid(y,x*s) for x,y in sp([(.891,-1.654),(.693,-1.638),(.428,-1.631),(0,-1.631)],8)],.0027,6)
    sph(red,(s*.394,-1.094,.874),(.267,.397,.105),Rx(.087),32,14)
    tube(carbon,[(s*.232,-.892,.856),(s*.249,-.917,.97),(s*.319,-.943,1.033),(s*.494,-.943,1.033),(s*.548,-.918,.974),(s*.555,-.91,.88)],.032,10,spline=5)
    tube(steel,[(s*.232,-.922,.856),(s*.249,-.947,.97),(s*.319,-.973,1.033),(s*.494,-.973,1.033),(s*.548,-.948,.974),(s*.555,-.94,.88)],.008,6,spline=5)
box(coal,(0,-.868,.559),(1.447,.163,.677),.054)
tube(carbon,[lid(-.85,x)-Z*.01 for x in vals(30,-.713,.713)],.027,10)
box(coal,(0,-.08,.244),(1.529,1.725,.106),.049)
tube(gloss,[(0,.162,1.195),(0,.076,1.169),(0,-.008,1.154)],.015)
box(gloss,(0,-.019,1.152),(.257,.043,.081),.019,Rz(-.18))
box(steel,(-.004,-.04,1.152),(.239,.007,.067),.003,Rz(-.18))
group='Sport Plus seats'
def seat(x):
    box(coal,(x,-.362,.327),(.488,.546,.142),.07)
    box(suede,(x,-.332,.398),(.374,.524,.113),.055,Rx(.12))
    for i in range(5):
        box(tan,(x,-.151-i*.061,.468-i*.008),(.301,.067,.046),.023,Rx(.118))
    # moulded seat backs. width, fore-aft depth and centreline
    shape=[(.35,.16,.045,-.535),(.444,.238,.088,-.535),(.56,.245,.078,-.568),(.695,.248,.061,-.604),(.815,.253,.066,-.632),(.868,.244,.067,-.645),(.924,.183,.055,-.658),(.956,.126,.043,-.661),(.974,.062,.031,-.668)]
    def shell(m,spec,dy=0):
        sections=sp([p[:3] for p in spec],4);depth=sp([(0,p[3]) for p in spec],4)
        def sc(v):return copysign(abs(v)**.63,v)
        rows=[[V((x+w*sc(cos(a)),c.y+dy+h*sc(sin(a)),z)) for a in angles(28)] for (z,w,h),c in zip(sections,depth)]
        grid(m,rows,True)
        for i in [0,-1]:push(m,rows[i],[range(28)],False,i==0)
    shell(carbon,shape)
    shell(tan,[(z,w*.95,h,c) for z,w,h,c in shape],.03)
    shell(suede,[(z,w*.59,h*.64,c) for z,w,h,c in shape[:-2]],.068)
    for i in range(7):
        box(tan,(x,-.391-i*.013,.511+i*.054),(.283,.047,.056),.021,Rx(.208))
    for s in [-1,1]:
        sph(tan,(x+s*.192,-.329,.456),(.064,.283,.094),Rx(.093),24,12)
        tube(thread,[(x+s*.164,-.54,.511),(x+s*.147,-.35,.538),(x+s*.139,-.172,.543),(x+s*.154,-.085,.506)],.0027,6,spline=4)
        sph(tan,(x+s*.184,-.483,.681),(.073,.112,.256),Rx(.265),24,12)
        tube(thread,[(x+s*.145,-.351,.527),(x+s*.132,-.395,.662),(x+s*.143,-.447,.808),(x+s*.162,-.509,.876)],.0029,5,spline=5)
        disk(silver,(x+s*.074,-.656,.951),.013,.122,Z,12)
    shell(coal,[(.923,.083,.036,-.647),(.959,.144,.063,-.658),(1.067,.135,.071,-.684),(1.113,.116,.065,-.69),(1.139,.092,.041,-.691),(1.145,.039,.019,-.689)])
    shell(tan,[(.927,.082,.036,-.62),(.962,.135,.067,-.629),(1.067,.127,.071,-.655),(1.118,.104,.056,-.661),(1.135,.066,.029,-.668)])
    tube(thread,[(x+dx,-.701,z) for dx,z in [(-.134,.991),(-.124,1.072),(-.1,1.113),(0,1.136),(.1,1.113),(.124,1.072),(.134,.991)]],.0027,5,spline=4)
    wing((x,-.572,1.031),.109,Rz(pi)@Rx(1.321))
for s in [-1,1]:seat(.395*s)
group='Dashboard'
box(coal,(0,.519,.677),(1.472,.443,.291),.082)
box(tan,(0,.364,.641),(1.375,.229,.195),.055)
box(coal,(0,.435,.772),(1.455,.368,.119),.054)
tube(thread,[(x,.262,.794) for x in vals(20,-.64,.64)],.003)
for i in [-.58,0,.496]:
    w=.137 if i else .323
    for ma,b,h,d in [(steel,w,.064,.246),(gloss,w-.007,.055,.242)]:
        box(ma,(i,d,.755),(b,.017,h),.008)
    for z in [.743,.755,.767]:box(black,(i,.231,z),(w-.012,.007,.004))
    box(silver,(i,.227,.752),(.036,.014,.008),.003)
letters(silver,"V A N T A G E",(.435,.247,.674),.019)
box(carbon,(0,-.153,.386),(.248,1.18,.302),.057)
box(tan,(0,-.466,.529),(.244,.511,.115),.057)
box(gloss,(0,-.028,.549),(.252,.516,.053),.022,Rx(.132))
for i in range(3):
    for s in [-1,1]:
        disk(steel,(s*.088,-.182+i*.071,.564+i*.01),.027,.022,Z)
        disk(gloss,(s*.088,-.182+i*.071,.579+i*.01),.024,.011,Z)
        tube(ice,[(s*.088+x,-.162+i*.071,.585+i*.01) for x in [-.007,.007]],.0015,4)
disk(silver,(0,-.156,.567),.044,.032)
disk(lens,(0,-.156,.589),.037,.017)
letters(ice,'START',(0,-.156,.599),.011,M.Identity(3))
box(black,(0,-.027,.594),(.115,.067,.074),.027)
box(silver,(0,-.027,.624),(.109,.059,.022),.011)
letters(coal,'R   N   D',(0,-.027,.637),.013,M.Identity(3))
def panel(p,R,w,h):
    box(black,p,(w+.017,.038,h+.014),.014,R)
    box(gloss,p-R@Y*.019,(w,.009,h),.004,R)
p=V((0,.168,.649));R=Rx(-.565)
panel(p,R,.291,.143)
def ui(x,z):return p+R@V((x,-.025,z))
letters(ice,'NAVIGATION',ui(-.088,.052),.009,R@Rx(pi/2))
letters(ice,'SPORT +',ui(.094,.052),.01,R@Rx(pi/2))
for j in range(8):
    tube(steel,[ui(-.124,-.057+j*.012),ui(-.061,-.061+j*.012),ui(.046,-.042+j*.011)],.0009,4)
for j in range(8):
    tube(black,[ui(-.11+j*.021,-.055),ui(-.093+j*.021,.037)],.001,4)
tube(ice,[ui(x,z) for x,z in [(-.088,-.058),(-.065,-.01),(-.031,-.003),(-.019,.022),(.028,.03)]],.0019,6)
letters(ice,'21.5°',ui(.091,.008),.019,R@Rx(pi/2))
letters(ice,'SYNC',ui(.093,-.028),.008,R@Rx(pi/2))
# binnacle and clocks
p=V((-.395,.215,.851));R=Rx(-.226)
box(coal,p+Y*.103,(.37,.21,.183),.079)
panel(p,R,.324,.145)
for i in [-1,0,1]:
    x=i*.102;r=.044 if i else .065
    ring(black,ui(x,0),r,.003,R@Y)
    ring(ice,ui(x,0),r*.91,.0009,R@Y)
    for j,a in enumerate(vals(40,-.222*pi,1.222*pi)):
        tube(ice if j>7 else tail,[ui(x+t*cos(a)*r,t*sin(a)*r) for t in [.71 if j%5==0 else .79,.87]],.00085,4)
    letters(ice,['V8','S','98'][i+1],ui(x,.004),.026 if i==0 else .017,R@Rx(pi/2))
    letters(ice,['TWIN','SPORT','TEMP'][i+1],ui(x,-.016),.006,R@Rx(pi/2))
    tube(tail,[ui(x-.019,-.001),ui(x-r*.84,0)],.0017)
disk(coal,(-.395,.154,.767),.053,.145,Y)
# wheel axes: rotation_euler.y
P=empty('Steering',(-.395,.067,.797),root)
P.rotation_euler.x=-.365
group="Steering wheel"
def rim(a):return V((.169*cos(a),0,max(-.149,.166*sin(a))))
tube(coal,[rim(a) for a in angles(100)],.021,14,True,up=Y)
tube(thread,[rim(a)*.944-Y*.0182 for a in angles(96)],.0018,5,True,up=Y)
tube(red,[rim(a) for a in vals(6,1.529,1.61)],.022,10)
for s in [-1,1]:
    sph(coal,(s*.156,0,.037),(.03,.027,.054),Ry(-s*.298))
    box(steel,(s*.113,.047,.029),(.039,.012,.135),.006,Ry(-s*.227))
    box(carbon,(s*.099,0,-.011),(.119,.037,.056),.018)
    box(black,(s*.095,-.018,-.009),(.064,.016,.041),.007)
    disk(silver,(s*.094,-.027,-.01),.014,.01,Y)
    disk(gloss,(s*.094,-.033,-.01),.011,.004,Y)
    tube(silver,[(s*.033,-.019,-.037),(s*.048,-.015,-.072),(s*.031,-.015,-.141)],.012,8,spline=4)
    disk(black,(s*.089,-.012,-.056),.024,.023,Y)
    disk(lens,(s*.089,-.029,-.056),.019,.013,Y)
    letters(ice,'S' if s>0 else 'M',(s*.089,-.037,-.056),.015)
disk(silver,(0,0,0),.067,.047,Y,48)
disk(coal,(0,-.013,0),.064,.048,Y,48)
wing((0,-.039,0),.084)
P=root
