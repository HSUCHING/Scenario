# Axis conventions for the head: x points to the tip of the snout. The
# anatomical left and right are sculpted together in one distance field.
from skimage.measure import marching_cubes
for ob in list(group(27).objects):
    if ob.type=='MESH': drop(ob)
col('31  降龍 · 銅胎與翠銹')
F=V((.86,.17,-.484)).normalized()
L=V((0,0,1)).cross(F).normalized()
U=F.cross(L)
head=V((-34.7,148,49.1))
def hp(x,y,z):return head+float(x)*F+float(y)*L+float(z)*U
step=.093
x,y,z=np.ogrid[-6:13:step,-5.5:5.5:step,-6:6:step]
x,y,z=[a.astype(np.float32)for a in (x,y,z)]
v=abs(y)
def oval(cx,cy,cz,a,b,c,slope=0,flank=0):
    return (np.sqrt(((x-cx)/a)**2+((v-cy-flank*(x-cx))/b)**2+((z-cz-slope*(x-cx))/c)**2)-1)*min(a,b,c)
def union(a,b,k):
    return np.minimum(a,b)-.25*k*np.maximum(1.-abs(a-b)/k,0.)**2
def cut(a,b,k):return -union(-a,b,k)
field=oval(-.8,0,.25,4.55,3.62,3.54)
for part,k in [
    ((1.48,2.28,-.72,3.02,1.72,1.81,.18,-.14),.63), # zygoma
    ((1.87,2.27,2.04,2.92,1.31,1.13,-.32,-.22),.36),
    ((4.45,0,.63,5.94,1.99,1.48,-.147),.61),
    ((6.1,1.22,-.19,4.39,1.05,.85,.052),.45),
    ((9.04,0,.39,1.87,2.44,1.59,.27),.4),
    ((8.94,1.89,.84,1.46,.91,1.065,.13),.24),
    ((3.71,0,-2.08,5.05,1.93,1.05,-.20),.55),
    ((7.81,0,-2.99,2.21,2.08,.99,.21),.48),
    ((3.17,1.79,-1.99,2.91,.76,.86,-.24,-.18),.4),
    ((.26,1.67,3.03,1.21,1.12,.97),.45)]:
    field=union(field,oval(*part),k)
field=cut(field,oval(2.83,3.43,.87,1.59,1.45,1.18,-.19,-.19),.16)
field=cut(field,oval(9.36,2.54,1.16,.864,1.14,.594,.24),.089)
field=cut(field,oval(8.63,0,-1.52,5.01,3.58,.64,-.047),.15)
field+=.037*np.sin(x*4.3+v*3.2)*np.sin(z*5-y*.8)+.018*np.sin(7.3*x+4.2*v+5.1*z)
pts,faces,_,_=marching_cubes(field,0,spacing=(step,)*3,gradient_direction='descent')
pts+=(-6,-5.5,-6)
mesh('螭吻 • 頜骨、鼻翼、眶緣',[hp(*p) for p in pts],faces.tolist(),[jade],smooth=True)
del field,pts,faces
mat('茶晶',(.039,.013,.002),.148,.63,bump=0)
mat('象牙黃',(.69,.5,.257),.43,.16,scale=1,bump=.013)
mat('瞳金',(.81,.342,.051),.28,.74,bump=0,glow=.39)
def quill(points,r,m,n=10,tip=.018):
    cord(curved(points,7),lambda t:tip+r*(1-t)**.88*(1+.045*sin(t*59)),m,n)
for sign in (-1,1):
    def h(x,y,z):return hp(x,sign*y,z)
    def line(points,r,m,n=10):quill([h(*p)for p in points],r,m,n)
    def loop(cx,cy,cz,rx,rz,slope,tilt,r,m):
        cord([h(cx+rx*a,cy+tilt*rx*a,cz+rz*b+slope*rx*a)for a,b in trig(48)+[(1,0)]],r,m,10)
    ball(h(2.74,2.96,.87),(.93,.93,.93),'茶晶',32)
    ball(h(2.91,3.62,.88),(.576,)*3,'瞳金',28)
    ball(h(3.04,3.96,.9),(.309,.29,.42),'茶晶',24)
    loop(2.76,3.61,.92,1.26,.82,-.21,-.264,.146,bronze)
    loop(9.38,2.62,1.137,.866,.549,.21,-.064,.119,bronze)
    ball(h(9.28,1.83,1.06),(.65,.469,.52),'炭',16)
    line([(4.3,2.91,1.42),(2.8,3.76,2.04),(.39,3.83,2.99),(-2.22,4.01,4.75)],.484,bronze,15)
    line([(4.08,3.23,.18),(2.17,4.04,-.27),(.25,4.22,-.1),(-3.74,5.61,1.32)],.352,gold)
    line([(9.69,1.89,-.36),(7.1,2.24,-.74),(5.,2.25,-.73),(2.63,3.45,-1.41),(-.4,3.9,-1.61)],.213,bronze)
    line([(8.96,1.66,-2.48),(7.44,2.,-2.62),(5.13,1.96,-2.29),(1.4,3.41,-2.51)],.167,bronze)
    for i in range(8):
        xx=8.9-.611*i
        height=1.39 if i==1 else u(.31,.72)
        line([(xx,1.53,-.48),(xx+.04,1.69,-.95),(xx-.32*height,1.59,-.82-height)],.305 if i==1 else .175,'象牙黃')
    line([(8.5,1.42,-2.97),(8.75,1.78,-2.11),(8.56,1.9,-1.17)],.249,'象牙黃')
    # Swept antlers and carved combs, with rooted rather than detached tines.
    line([(.41,1.79,2.4),(-1.22,2.5,4.45),(-3.77,3.35,5.19),(-6.66,4.61,7.31),(-11,5.21,8.5)],.91,bronze,16)
    for a,b,c in [(-1.22,2.5,4.45),(-3.77,3.35,5.19),(-6.66,4.61,7.31)]:
        line([(a,b,c-.31),(a-.19,b+.45,c+1.22),(a-1.61,b+.82,c+3.12)],.5,gold)
    for j in range(17):
        zz=j*.34-2.39
        end=u(6.6,12.3)
        line([(1.23,2.91,zz),(-1.,3.87,zz-.3),(-4.81,4.68,zz*1.28+sin(j)),(-end,4.92+sin(j*7),zz*1.64+u(-1.4,1.6))],u(.29,.61),pick([jade,bronze,bronze,gold]))
    for j in range(9):
        t=j*.265
        line([(7.71,t*.69,-3.3),(6.54,t,-4.5),(3.1-u(0,2),t*1.2,-5.94+sin(j)),(-u(1,5),t*1.72,-6.53+u(-1.8,1))],u(.198,.38),bronze if j%3 else gold)
    line([(8.11,1.86,-.2),(9.75,3.12,.15),(12.86,4.53,1.43),(15.91,6.2,2.03+sign),(18.27,7.93,1.4),(18.04,8.86,-.87),(16.71,8.83,-.38)],.225,gold)
    line([(7.54,1.97,-.31),(9.33,3.22,-1.91),(10.26,5.62,-4.3),(9.06,7.05,-6.28),(7.01,7.23,-6.61),(6.75,7.41,-5.15)],.19,bronze)
    flush('眉弓、虬鬚與鹿角 '+str(sign),True)
ball(hp(6.3,0,-1.76),(1.16,.9,.55),dark,20)
flush('舌根',True)
ball(hp(16.91,0,-.91),(1.21,)*3,'日轮',48)
flush('含珠',True)
# Resample by arc length, then build both the continuous skin and the
# staggered overlapping lamellae in its moving local frame.
spine=[(-45,120,21),(-46,115,26),(-45,125,31),(-44,141,28),(-44,156,34),(-44,154,41),(-45,144,43),(-44,130,37),(-43,118,39),(-44,113,49),(-44,124,60),(-43,139,63),(-42,145,59),(-40,147,53),hp(-1,0,0)]
spline=curved(spine,18)
dists=np.cumsum([0]+[(b-a).length for a,b in zip(spline,spline[1:])])
def frame(d):
    d=min(dists[-1]-.001,max(.0001,d))
    j=np.searchsorted(dists,d)
    p=spline[j-1].lerp(spline[j],(d-dists[j-1])/(dists[j]-dists[j-1]))
    axis=(spline[min(j+1,len(spline)-1)]-spline[max(0,j-2)]).normalized()
    side=axis.cross(V((1,0,0))).normalized()
    face=side.cross(axis).normalized()
    r=.18+3.02*min(1,d/72)**.78*(.96+.052*sin(.22*d))
    return p,axis,face,side,float(r)
segments=460
skin=[]
for d in np.linspace(.001,dists[-1],segments):
    p,a,b,c,r=frame(d)
    skin.extend(p+r*(b*co+c*si)for co,si in trig(32))
add(skin,strip(32,segments,True),'孔雀石 • 銅胎')
flush('連續龍軀',True)
d=1.; row=0
while d<dists[-1]-2:
    p,a,b,c,r=frame(d)
    for j in range(-7,8):
        angle=j*.297+.148*(row%2)
        pts=[]
        for k in range(7):
            t=k/6
            for i in range(-4,5):
                w=i/4
                q=angle+w*.172*(1-.78*t**5)
                bulge=.074*sin(pi*t*.85)*(1-.76*w*w)+.025*t-.022
                pts.append(p+r*((cos(q)*b+sin(q)*c)*(1+bulge)+a*(.195-.425*t+.095*w*w*t)))
        add(pts,[q[::-1] for q in strip(9,7)],pick([jade,jade,bronze,jade]))
        if (j+row)%5==1:cord(pts[-9:],.008*r,gold,5)
    if row%2==0:quill([p+c*.87*r,p+c*r*1.16-a*.12*r,p+c*r*1.39-a*.56*r],.134*r,bronze)
    d+=r*.264;row+=1
    if row%42==0:flush('錯甲 • '+str(row),True)
flush('錯甲 • 頸',True)
for d in (77,130):
    p=frame(d)[0]
    tip=p+V((4.3,7.22,-6.6))
    quill([p,p+V((3.2,5,1)),p+V((3.56,4,-4)),tip],1.38,jade,16,.55)
    for j in range(-1,2):
        quill([tip,tip+V((1.1,1+j*1.2,-1.44)),tip+V((.2,2+j*2.1,-3.33))],.47,gold)
flush('探爪',True)
