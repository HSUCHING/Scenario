# Temple roof surfaces are four curved, mitered sides with a real return underneath.
def ring(origin,R,r,m,n=64,axis='z',segments=6):
    x,y,z=origin
    if axis=='z':v=[(x+(R+r*t)*c,y+(R+r*t)*s,z+r*p) for c,s in trig(n) for t,p in trig(segments)]
    else:v=[(x+(R+r*t)*c,y-r*p,z+(R+r*t)*s) for c,s in trig(n)for t,p in trig(segments)]
    add(v,[tuple(a%(n*segments) for a in reversed(q)) for q in strip(segments,n+1,True)],m)
def curved(P,N=6):
    points=list(map(V,P));points=[points[0]]+points+[points[-1]];path0=[]
    for a,b,c,d in zip(points,points[1:],points[2:],points[3:]):
        for k in range(N):
            t=k/N;path0.append((2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)*.5)
    return path0+[points[-1]]
def cord(points,r,m,n=6):
    points=list(map(V,points));v=[];last=V((0,1,0))
    for i,p in enumerate(points):
        tangent=(points[min(len(points)-1,i+1)]-points[max(0,i-1)]).normalized()
        if abs(tangent.dot(last))>.996:last=V((1,0,0))
        a=tangent.cross(last).normalized();b=tangent.cross(a).normalized();last=b
        radius=r(i/(len(points)-1)) if callable(r) else r
        v.extend([tuple(p+radius*(a*c+b*s))for c,s in trig(n)])
    add(v,strip(n,len(points),True)+[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))],m)
def bell(P,s,metal='泥金'):
    x,y,z=P
    tube(P,(x,y,z-.48*s),.014*s,metal,6)
    lathe(P,[(a*s,b*s)for a,b in [(-.94,.179),(-.883,.179),(-.803,.131),(-.68,.118),(-.56,.102),(-.485,.032),(-.485,0)]],metal,12)
    ball((x,y,z-.943*s),(.053*s,.053*s,.083*s),metal,8)
    tube((x,y,z-.95*s),(x,y,z-1.27*s),.016*s,'朱绸',5,.036*s)
def cornice(x,y,z,A,B,h,finish='孔雀釉',snow=False,top=False,detailed=False):
    k=min(1.59,max(.55,h/2.27))
    inset=(min(A,B)-.091 if top else min(max(1.79*k,min(A,B)*.28),min(A,B)*.72))
    for axis in [0,1]:
        aa,bb=(A,B) if axis==0 else (B,A)
        for sign in [-1,1]:
            def p(t,f,dz=0):
                a=t*(aa-inset*f);b=sign*(bb-inset*f)
                l=max(.08,1-f)
                lift=h*(abs(f)**1.84+(.045+.408*abs(t)**5.9)*l**2.65)+dz
                return (x+a,y+b,z+lift) if axis==0 else (x+b,y+a,z+lift)
            count=min(128,max(12,int(aa*(3.7 if detailed else 1.84))))
            rows=9
            for off,m in [(-.24*k,'梁'),(.0,finish)]:
                pts=[p(2*i/count-1,j/(rows-1),off) for j in range(rows) for i in range(count+1)]
                faces=strip(count+1,rows)
                if (sign>0)^(axis==1)^(off<0):faces=[q[::-1]for q in faces]
                add(pts,faces,m)
            for i in range(count):
                a=2*i/count-1;b=2*(i+1)/count-1
                for offset,height,m in [(-.21,.36,'梁'),(-.301,.069,'泥金'),(-.049,.066,'缂金')]:
                    beam(p(a,0,k*offset),p(b,0,k*offset),.209*k,height*k,m)
                if snow:
                    beam(p(a,.018,.072),p(b,.018,.072),.32*k,k*u(.072,.167),'雪')
                if detailed:
                    beam(p(a,.72,-.303*k),p(a,.017,-.284*k),.124*k,.13*k,'檀木')
                    tube(p(a,.055,-.037*k),p(a,-.036,-.037*k),.1*k,'泥金',8)
                if detailed or i%2==0:
                    cord([p(a,j/6,.024*k)for j in range(7)],.064*k,'墨瓦' if finish=='孔雀釉' else '泥金',5)
            if axis:continue
            for corner in (-1,1):
                tip=V(p(corner,0,.063*k))
                q=[p(corner,1-j/12,.064*k)for j in range(13)]
                q+=[tip+V((corner*k*d,sign*k*d,h0*k))for d,h0 in [(.17,.14),(.29,.37),(.37,.609),(.34,.75),(.23,.87)]]
                cord(q,lambda t:k*(.175-.123*t**7),'泥金',9)
                cord([V(a)+V((0,0,.136*k))for a in q[:-3]],.053*k,'霜' if snow else '缂金',6)
                for j in range(3 if detailed else 1):
                    X,Y,Z=p(corner,.125+j*.146,.31*k)
                    ball((X,Y,Z),(.105*k,.12*k,.16*k),'泥金',8)
                    tube((X,Y,Z),(X+corner*k*.098,Y+sign*k*.093,Z+.245*k),.084*k,'缂金',7,.014*k)
                bell(tip-V((0,0,.36*k)),k)
    capx=A-inset;capy=B-inset
    box((x,y,z+h-.106*k),(2*capx+.047,2*capy+.036,.231*k),finish)
    if top:
        tube((x-capx-.32*k,y,z+h+.096*k),(x+capx+.32*k,y,z+h+.096*k),.241*k,'泥金',12)
        for a in (-1,1):
            cord(curved([(x+a*(capx+i*k),y,z+h+j*k)for i,j in [(-.28,.22),(.05,.29),(.25,.6),(.23,1.19),(-.117,1.44),(-.194,1.15)]],4),lambda t:(.218-.14*t)*k,finish,9)
        if capx<1:spire(x,y,z+h,k)
def spire(x,y,z,k):
    lathe((x,y,z),[(a*k,b*k)for a,b in [(0,.678),(.29,.684),(.53,.451),(.66,.321),(.82,.384),(1.03,.32),(1.18,.153),(2.86,.062),(3.79,.01)]],'泥金',16)
    for i in range(7):
        r=k*(.414-i*.032)
        tube((x,y,z+k*(1.14+i*.196)),(x,y,z+k*(1.208+i*.196)),r,'缂金',16,r*.81)
    ball((x,y,z+k*2.99),(.129*k,.129*k,.22*k),'日轮',10)
def balustrade(a,b,n,material='玉陛',height=1,trim='泥金'):
    P=V(a);D=(V(b)-P)/n;H=V((0,0,height))
    for h,r,m in [(.22,.118,material),(.75,.095,material),(.852,.035,trim)]:beam(P+h*H,P+D*n+h*H,r*1.4,r,m)
    for i in range(n+1):
        p=P+i*D
        tube(p,p+H*.934,.095*height,material,8,.081*height)
        ball(p+.976*H,(.116*height,.116*height,.126*height),trim,8)
        if i<n:
            for t in [.26,.5,.74]:tube(p+D*t+H*.258,p+D*t+H*.73,.039*height,material,6)
def storey(x,y,z,w,d,h,bays,k=1,rich=False,snow=False,elite=False,top=False,style=0):
    # Each facade has an open gallery in front of the recessed screen wall.
    W=w/2;D=d/2;A=W+k*1.78;B=D+k*1.78
    box((x,y,z-.194*k),(w+1.81*k,d+1.81*k,.47*k),'玉陛' if elite else '梁')
    box((x,y,z+.029*k),(w+.94*k,d+.94*k,.087*k),'石板')
    box((x,y,z+h-.29*k),(w+1.36*k,d+1.36*k,.45*k),'青绿')
    for axis in (0,1):
        U,L=(W,D) if axis==0 else (D,W)
        n=bays if not axis else max(2,round(d*bays/w))
        shift=U*2/n
        for s in (-1,1):
            def at(a,b,H):return (x+a,y+s*(L+b),z+H) if axis==0 else (x+s*(L+b),y+a,z+H)
            def lintel(a,b,Z,ww,dep,hh,m):box(at(a,b,Z),(ww,dep,hh)if not axis else(dep,ww,hh),m)
            for H,t,b0,m in [(h-1.056*k,.38,.0,'朱漆'),(h-.895*k,.066,.022,'缂金'),(h-.24*k,.15,.47,'青绿'),(.23*k,.095,.37,'泥金')]:
                lintel(0,b0*k,H,U*2+k,.49*k,t*k,m)
            for j in range(n+1):
                a=-U+j*shift
                if not (axis and j in (0,n)):
                    tube(at(a,0,.026),at(a,0,h-.8*k),.247*k,'朱漆',14,.218*k)
                    for H,r in [(.12,.38),(.33,.31),(h/k-1.33,.249)]:
                        tube(at(a,0,(H-.06)*k),at(a,0,(H+.062)*k),r*k,'泥金' if H>.2 else '青石',12)
                for q in range(3):
                    level=h-(1.121-q*.242)*k
                    lintel(a,q*.21*k,level,(.56+.39*q)*k,.4*k,.157*k,['青绿','梁','孔雀釉'][q])
                    lintel(a,.19*q*k,level+.094*k,.216*k,(.49+.52*q)*k,.168*k,'缂金' if q==1 else '朱漆')
                    if rich:
                        for v in (-1,1):lintel(a+v*(.193+.161*q)*k,q*.207*k,level+.109*k,.167*k,.46*k,.142*k,'青绿')
                if j==n:continue
                mid=a+shift*.5
                portal=(not axis and n%2 and j==n//2 and style==1)
                if not portal:
                    inset=(-1.34 if elite else -.91)*k
                    panel=random.Random(round(mid*132.73+z*433)+axis+int(s*51)).choice(['窗纸','窗影','灯纱','深檐','窗影','窗纸','青金']) if elite else pick(['窗影','窗纸','窗纸','窗影'])
                    lintel(mid,inset,h*.48,shift,.125*k,h-.741*k,'檀木')
                    lintel(mid,inset+.09*k,h*.495,shift*.899,.105*k,h*.482,panel)
                    for t in range(9 if rich else 5):
                        a0=mid+shift*.444*(t/(4 if rich else 2)-1)
                        lintel(a0,inset+.17*k,h*.48,.051*k if t%2 else .096*k,.11*k,h*.59,'檀木')
                    for T in [.241,.33,.692,.744]:
                        lintel(mid,inset+.17*k,h*T,shift,.156*k,.067*k,'梁')
                    if j%2==0 and (not axis or rich):
                        p=at(mid,.341*k,h-1.18*k)
                        tube(p,V(p)-V((0,0,.28*k)),.025*k,'泥金',6)
                        lathe(p,[(i*k,r*k)for i,r in [(-1.18,.1),(-1.071,.23),(-.711,.268),(-.381,.209),(-.269,.103)]],'灯纱' if R.random()>.16 else '朱绸',12)
                        tube(V(p)-V((0,0,1.15*k)),V(p)-V((0,0,1.497*k)),.042*k,'朱绸',6)
                if not portal and rich:
                    balustrade(at(a,.671*k,.011),at(a+shift,.671*k,.011),max(2,round(shift/2.4)),height=min(k,1.46))
    flush('廊柱、斗栱、隔扇 • %.1f m'%z,b=.008 if rich and not elite else 0)
    cornice(x,y,z+h,A,B,(2.94 if top else 2.19)*k,'泥金' if elite and style==2 else '孔雀釉',snow,top,rich)
    flush('翼角与檐铃 • %.1f m'%(z+h))
def stairs(a,b,width,n,finish='青石',guard=True):
    p=V(a);v=(V(b)-p)/n;run=sqrt(v.x**2+v.y**2);t=atan2(v.y,v.x);h=v.z
    for j in range(n):
        q=p+v*(j+.5);q.z+=h/2-.16
        box(q,(run+.015,width,.32),finish,t)
    off=V((-sin(t),cos(t),0))*(width/2-.093)
    for i in (-1,1):
        left=p+i*off;right=V(b)+i*off
        beam(left-V((0,0,.23)),right-V((0,0,.23)),.32,.53,'梁')
        if guard:balustrade(left,right,max(2,round(n/5)))
    beam(p-V((0,0,.389)),V(b)-V((0,0,.389)),width-.13,.36,'檀木')
