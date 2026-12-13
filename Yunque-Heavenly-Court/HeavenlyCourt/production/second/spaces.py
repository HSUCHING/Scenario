# Lower city. Pavilions alternate with the landings of a cut-back mountain stair.
col('19  雪寺 · 五层正楼')
for i,(width,depth,height) in enumerate([(17.2,8.11,4.88),(14.52,7.65,4.14),(10.96,6.76,3.9)]):
    storey(0,32,23.53+[0,5.92,11.11][i],width,depth,height,[5,5,3][i],.98-.057*i,True,True,False,i==2)
for sign in [-1,1]:
    col('20  '+('西' if sign<0 else '东')+'崖 · 凌空栈阁')
    for i in range(5):
        x=sign*(15.36+i*2.96);y=30.15+i*3.75+(1.82 if sign>0 else 0.)
        z=13.01+i*(7.96 if sign<0 else 8.51)
        width=[10.42,12.34,9.58,13.76,10.37][i];d=[7.52,6.4,7.15,6.8,7.76][i]
        if sign==1:width*=1.083
        box((x,y+.44,z*.5-.38),(width-.44,d-.69,z-.7),'墙')
        for j in range(4):
            zz=z-.285-j*.267
            box((x,y,zz),(width+2.4-.37*j,d+2.71-.38*j,.249),'青石' if j%2==0 else '梁')
        for tx in np.linspace(-width*.455,width*.455,6):
            beam((x+tx,y-d*.5+1.0,z-4.27),(x+tx,y-d*.5-1.43,z-.67),.23,.27,'檀木')
        flush('山根 · 悬挑台座 '+str(i+1))
        storey(x,y,z,width,d,4.87 if i!=4 else 5.81,3 if i!=3 else 5,.87+i*.043,True,True,False,i!=4)
        if i==4:
            for j in [0,1,2] if sign<0 else [0,1]:
                storey(x,y,z+7.1+4.95*j,width*.88**(j+1),d*.89**(j+1),4.13,3,.92-j*.07,False,True,False,j==(2 if sign<0 else 1))
        # Independent galleries cross the rock face on the way to the next terrace.
        f=y-d*.5-1.29
        if i<4:
            h=(7.96 if sign<0 else 8.51)*.5
            L=V((x-4.82*sign,f,z));U=V((x+4.75*sign,f,z+h));P=U+V((0,1.76,0));Q=L+V((0,1.76,2*h))
            stairs(L,U,1.6,23,'霜');stairs(P,Q,1.6,23,'青石')
            for p in [L,U,P,Q]:
                box((p.x,p.y,p.z-.14),(1.65,1.87,.28),'石板')
                tube((p.x,p.y,10.72),p,.146,'朱漆',10,.12)
            T=Q+V((sign*2.96,2.1,0))
            beam(Q-V((0,0,.17)),T-V((0,0,.17)),1.48,.32,'檀木')
            flush('崖道 · 折返栈梯 '+str(i+1))
    for i in range(2):
        y=26.09+i*1.17;z=23.16+i*7.9
        for b in [-1,1]:
            anchor=(sign*(7.61+.22*i),y+b*.82,z);end=(sign*(14.66+3*i),y+b*.82,z)
            beam(anchor,end,.28,.43,'梁');balustrade(anchor,end,5,'朱漆')
        box((sign*(11.13+1.61*i),y,z-.08),(7.06+2.8*i,1.71,.253),'檀木')
    flush('穿阁廊桥')
log('lower city')
# Terrace and cloud bridge. The stair on the R4 north pedestal meets this floor at 17.9 m.
col('21  云海 · 礼佛坪和九孔桥')
box((0,122.8,8.772),(90,62.9,17.544),'墙')
box((0,125.4,17.681),(90.63,68.28,.31),'玉陛')
for s in (-1,1):
    stairs((s*11.5,70.1,15.66),(s*11.5,75.2,17.94),2.43,13)
    for j in [-1,1]:
        box((s*26,98.75+j*4.94,17.05),(28.48,10.3,1.36),'青石')
    for yy in [100,123,145]:balustrade((s*44.31,yy-8,17.91),(s*44.31,yy+8,17.91),9)
for j in range(29):
    y=92.3+2.3*j
    for k in range(-12,13):
        x=k*3.6
        box((x,y,17.874+u(-.004,.004)),(3.592,2.291,.126),'薄冰' if R.random()>.28 else '石板')
for x in [-9,-3.51,3.51,9]:
    for d in [-.088,.088]:
        box((x+d,124.49,17.941),(.029,66,.013),'泥金')
for y in [106.,121.4,141.6]:
    for radius in [2.08,2.22,2.86,3.1]:ring((0,y,17.951),radius,.021,'泥金',96)
    for c,s in trig(16):
        beam((1.04*c,y+1.04*s,17.945),(2.05*c,y+2.05*s,17.945),.066,.017,'缂金')
flush('融冰镜地、嵌铜缝与莲花地纹',b=.007)
for s in (-1,1):balustrade((s*8.71,149,17.94),(s*8.71,190,17.94),24)
for j in range(9):
    yc=156.04+j*3.71
    for x in [-8.33,8.33]:
        v=[]
        for i in range(17):
            a=pi*i/16
            for dx,dr in [(-.41,0),(.41,0),(.41,.53),(-.41,.53)]:
                v.append((x+dx,yc+(1.76+dr)*cos(a),14.72+(2.29+dr)*sin(a)))
        add(v,strip(4,17,True),'玉陛')
        box((x,yc-1.859,7.37),(1.09,.74,14.98),'墙')
box((0,171.01,17.626),(18.66,39.6,.596),'玉陛')
box((0,171.01,17.937),(16.87,39.55,.029),'石板')
flush('九孔飞梁')
col('22  金阙 · 六重天殿')
box((0,239,8.83),(161,108,17.65),'墙')
for i in range(4):
    box((0,239,17.6+i*.36),(161-i*.72,108-i*.72,.45),'玉陛' if i%2 else '青石')
stairs((0,181.5,17.93),(0,185.9,18.91),15.87,7,'玉陛')
flush('天阙须弥台')
for i in range(6):
    w=[128.,114.,99.,88.,78.,68.][i]
    d=[92.,87.,77.,72.,62.,57.][i]
    z=18.99+i*8.36
    storey(0,233.68+i*1.4,z,w,d,6.88,[17,15,13,13,11,9][i],1.63-i*.064,True,False,True,False,[1,0,2,0,2,0][i])
    # oblique buttresses support the next inset terrace
    box((0,233.68+i*1.4,z+7.71),(w-4.27,d-4.83,1.7),'青绿')
    for s in (-1,1):
        for xx in np.linspace(-.427*w,.427*w,12):
            box((xx,233.68+i*1.4+s*(d*.5-1.86),z+7.92),(.73,.77,1.74),'朱漆')
    flush('退台 '+str(i+1))
for s in (-1,1):
    for j in range(3):
        x=s*(28.11+j*16.63);y=172.4+j*12.87+s*2.31
        base=18.92+6.52*j
        w=[15.72,17.83,12.76][j]
        box((x,y,(base-1.0)/2),(w+.28,13.47,base+1),'墙')
        for l in range(2+j%2):
            storey(x,y,base+l*6.24,w-l*1.9,12.77-l*1.96,5.19,5 if j!=2 else 3,1.1-l*.088,False,False,True,l==(1+j%2),2 if j==1 else 0)
        if j==0:
            left=(s*8.45,160.04,17.942);right=(s*21.19,y-4.65,base)
            beam(left,right,3.27,.49,'玉陛')
            balustrade(left,right,9)
            flush('侧桥 · 入配殿')
log('terraces')
# Two distinct octagonal tower groups, tapered and hung with bronze wind bells.
def tower(x,y,z,rad,floors,step,delta):
    bottom=rad*1.23
    lathe((x,y,0),[(0,0),(0,bottom),(z-1.23,bottom),(z-.29,bottom*1.14),(z,bottom*1.14),(z,0)],'墙',8)
    for j in range(floors):
        r=rad*(1-.42*j/floors);h=step*(1-.245*j/floors)
        a0=pi/8+delta
        for i in range(8):
            a=a0+i*tau/8
            def point(t,rr,dz):
                a1=a+t*tau/8
                return V((x+rr*cos(a1),y+rr*sin(a1),z+dz))
            P=point(0,r,0);Q=point(1,r,0);H=V((0,0,1))
            # Screen walls set back from the outer posts; inner warm windows remain shaded by deep eaves.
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
            tcount=9;rows=5
            def wing(t,f):
                rr=r*(1.464-.727*f);q=point(0,rr,0).lerp(point(1,rr,0),t)
                return q+H*(h*(.708+.355*f*f+.205*(abs(t*2-1)**3.11)*(1-f)**2))
            pts=[wing(t/(tcount-1),f/(rows-1)) for f in range(rows) for t in range(tcount)]
            add(pts,strip(tcount,rows),'孔雀釉' if j%4 else '泥金')
            add([q-H*.176 for q in pts],[face[::-1]for face in strip(tcount,rows)],'深檐')
            for k in range(8):
                cord([wing(k/8,f/6)+H*.051 for f in range(7)],.067,'青金',5)
                beam(wing(k/8,0)-H*.169,wing(k/8,.49)-H*.173,.131,.146,'梁')
            cord(pts[:tcount],.146,'缂金',6)
            cord([wing(0,d/7)for d in range(8)],.163,'泥金')
            if i%2==0:bell(wing(0,0),.71)
        z+=h
    lathe((x,y,z-.6),[(0,0),(0,r),(.59,r*.93),(r*.95,.143)],'泥金',8)
    spire(x,y,z+r*.95-.61,1.69)
    flush('八角灯塔 · '+str(floors)+' 层')
col('23  浮图 · 东西宝塔群')
for args in [(-70,197,18,8.27,11,6.32,.09),(80,224,22,9.65,13,6.85,.18),(-91,253,29,10.41,15,6.0,0),(101,278,19,11.57,12,6.89,.25),(-54,161,16,4.24,7,4.96,.23),(64,166,14,5.91,9,4.66,.1)]:tower(*args)
