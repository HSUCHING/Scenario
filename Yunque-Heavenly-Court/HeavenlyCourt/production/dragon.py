# Tall curved lamellar screen. The gilded stone is a double-sided closed shell.
col('26  苍龙照壁 · 卷轴形山墙')
def wall(v,z,depth=0):
    return V((-43.14-.0025*(v-136.)**2-.071*z+depth,v,z))
nu=82;nv=96
for depth in [-3.67,0]:
    pts=[]
    for j in range(nv+1):
        for i in range(nu+1):
            v=99+72*i/nu;z=3+103*j/nv
            pts.append(wall(v,z,depth+.245*fnoise(v*.24,z*.19)))
    ff=strip(nu+1,nv+1)
    add(pts,ff if depth==0 else [q[::-1]for q in ff],'古壁')
for y in [99,171]:
    for z in [3,106]:
        cord([wall(t,z)for t in np.linspace(99,171,75)],1.4,'泥金')
    a=wall(y,3,-1.695);b=wall(y,106,-1.695)
    tube(a,b,2.82,'莲华',24);tube(b,b+V((0,0,3.21)),3.23,'缂金',24,1.47)
    for h in np.linspace(12,102,12):
        tube(wall(y,h,-1.695),wall(y,h+.33,-1.695),2.92,'泥金',24)
for z in [3,106]:
    for i in range(72):
        add([wall(99+i,z),wall(100+i,z),wall(100+i,z,-3.67),wall(99+i,z,-3.67)],[(0,1,2,3)],'古壁')
for y in [102.7,103.4,165.91,167.2]:
    cord([wall(y,z,.26)for z in [10,105]],.14,'泥金')
for j in range(53):
    sy=u(104,163);sz=u(17,97)
    end=u(.6,1.5)
    e=u(0,tau)
    line=[wall(sy+cos(e+t*tau*end)*3.56*t,sz+sin(e+t*tau*end)*2.15*t,.245) for t in np.linspace(0,1,23)]
    cord(line,lambda t:.026+.151*t,'石绿' if j%4 else '泥金',5)
flush('石青卷壁与如意云纹',True)
col('27  浮雕 · 苍龙逐珠')
# Spine descends over the scroll. Its front claws, jaw, antlers and whiskers
# project into free space rather than being painted onto the wall.
spine=[(121,20,1.4),(116,27,1.7),(125,32,2.34),(143,29,2.73),(155,36,2.64),(154,45,3.12),(144,50,3.21),(131,45,3.2),(126,39,2.84),(117,42,3.52),(115,55,3.8),(127,64,3.1),(142,63,3.41),(147,56,5.38),(143,51.72,7.73),(136,53.6,8.8),(137,61.2,8.4),(145,66.41,9.3)]
spline=curved([wall(*a)for a in spine],11)
def girth(t):return .24+3.84*min(1.,t*2.75)**.68*(1-.275*t+.08*sin(t*9))
cord(spline,girth,'龙鳞',24)
for j in range(4,len(spline)-3,2):
    p=spline[j];t=j/(len(spline)-1);r=girth(t);d=(spline[j+1]-spline[j-1]).normalized()
    q=V((1,0,0)).cross(d).normalized();a=d.cross(q).normalized()
    for m in range(7):
        z=(m-3)*.38+.09*(j%4)
        side=q*sin(z)+a*cos(z)
        patch=[p+(a*cos(z+off)+q*sin(z+off))*(r+.084)-d*math.cos(off*6.4)*r*.16 for off in np.linspace(-.219,.219,7)]
        cord(patch,.038+.034*t,'泥金' if m==4 or j%10==0 else '石绿',5)
    tube(p-q*r*.93,p-q*r*1.47-d*r*.42,r*.18,'缂金',7,.01)
    if not j%4:tube(p+q*r*.83,p+q*r*1.34-d*r*.41,.33,'泥金',7,.01)
flush('龙脊、腹甲与错鳞',True)
head=V(spline[-1])
def headpt(x,y,z):return head+V((x,y,z))
for center0,size,m in [((0,0,.6),(4.25,4.18,3.39),'龙鳞'),((.59,3.85,.21),(2.91,3.83,1.57),'石绿'),((.38,5.6,-1),(2.18,2.57,1.07),'龙鳞'),((.23,4.49,-2.72),(2.19,3.55,.73),'石绿'),((.83,6.28,.47),(2.47,1.16,1.41),'泥金')]:
    ball(headpt(*center0),size,m,28)
for s in (-1,1):
    ball(headpt(s*3.37,2.33,1.54),(1.23,1.04,1.11),'古铜',20)
    ball(headpt(s*3.96,2.64,1.62),(.76,.78,.74),'日轮',20)
    ball(headpt(s*4.52,2.82,1.68),(.268,.29,.54),'炭',16)
    cord(curved([headpt(s*a,b,c)for a,b,c in [(1.16,-5,5.11),(3.45,-1,4.02),(4.29,2.24,2.71),(3.04,4.15,1.42)]]),lambda t:.142+.69*sin(pi*t),'泥金',9)
    cord(curved([headpt(s*a,b,c)for a,b,c in [(2.29,.11,2.14),(3.33,-3.8,5.16),(4.61,-5.51,10.42),(4.7,-10.52,13.84)]]),lambda t:.98*(1-t)**.86+.05,'泥金',10)
    for k in range(3):
        cord(curved([headpt(s*(2.81+k*.48),-2.61-k*1.51,4.38+k*2.06),headpt(s*(3.32+.81*k),-2.21-k*1.51,7.73+2.11*k),headpt(s*(4.41+.69*k),-1.91-k*1.39,9.8+k*2.51)]),lambda t:.53*(1-t)+.01,'泥金',8)
    for j in range(14):
        amp=u(3,8.25)
        cord(curved([headpt(s*2.46,-2,j*.44-2.5),headpt(s*u(4.1,5.1),-5.62,j*.47-3.11),headpt(s*4.71,-8.5-amp,j*.69-5.6+sin(j)*3)]),lambda t:.8*(1-t)+.03,pick(['石绿','泥金','龙鳞']),7)
    for j in range(2):
        curve=[headpt(s*1.62,5.73,.63),headpt(s*3.39,10.93,2.65-j*4.58),headpt(s*4.3,16.62,4.12-8.71*j),headpt(s*3.46,18.1,8.7-16.08*j),headpt(s*2.54,15.9,9.24-19.71*j)]
        cord(curved(curve),lambda t:.25-.223*t,'泥金',8)
for j in [48,116]:
    p=spline[j];k=-1 if j==116 else 1
    f=p+V((4.8,k*8.41,-8.21))
    cord(curved([p,p+V((2,k*7.32,-1)),p+V((2.2,k*5.24,-6.51)),f]),lambda t:1.52-t*.86,'龙鳞',12)
    for i in [-1,0,1]:cord(curved([f,f+V((1.5,k*1.97+i*2.04,-1.83)),f+V((1,k*1.82+i*2.62,-4.35))]),lambda t:.49*(1-t)+.048,'泥金',8)
flush('龙首、角枝、须髯与爪',True)
q=headpt(3.4,13.3,-.67)
ball(q,(1.656,)*3,'日轮',32)
ring(q,2.37,.067,'泥金',64,'y')
flush('悬珠',True)
light('壁间光',(-27,149,69),26880,(1,.56,.198),15,head,'AREA')
log('mural')
