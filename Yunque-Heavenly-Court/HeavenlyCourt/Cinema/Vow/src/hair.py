def coiffure(rig,label,w,q,joint):
    tree=BVHTree.FromPolygons(q,bfaces)
    h=float(q[:,2].max());cen=V((0,-.042,h-.105));ink='鬓丝0'
    def point(a,t,e=0):
        back=cos(a)
        limit=1.633+.737*back+.116*cos(2*a)+.093*sin(9*a)*max(0,-back)
        th=(1-t)*limit
        d=V((sin(a)*sin(th),cos(a)*sin(th),cos(th)))
        p=tree.ray_cast(cen+d*.257,-d,.245)[0]
        if p is None:p=cen+d*.093
        return p+d*(.003+.013*sin(t*1.645)+e)
    n=132
    add([point(tau*i/n,jj/24)for jj in range(25)for i in range(n)],[f[::-1]for f in strip(n,25,True)],ink)
    bun=V((.004,.027,h+(.028 if w else .009)))
    for i in range(474):
        a=tau*i/474+u(-.003,.003)
        sweep=sin(a+.2)*.49
        r=u(.00031,.00113);lift=u(.0003,.0044)
        path0=[point(a+sweep*t,t,lift) for t in np.linspace(u(.0,.04),.901,18)]
        path0.extend([V((.033*sin(a),-.015+.026*cos(a),h+.019)),bun])
        cord(path0,lambda t:r*(.64+.56*sin(pi*t)),pick([ink,ink,ink,'鬓丝1','鬓丝1','鬓丝2']),5)
    ball(bun,(.062,.06,.068 if w else .058),ink,32)
    for i in range(102):
        a=i*tau/102;z=.064 if w else .055
        path0=[bun+V((.068*cos(t)*sin(a+t*.56),.062*cos(t)*cos(a+t*.56),z*sin(t)))for t in np.linspace(-1.49,1.56,24)]
        cord(path0,u(.00077,.00272),pick([ink,ink,'鬓丝1']),6)
    for side in (-1,1):
        # The swept temple locks and wisps originate on the hair line.
        for i in range(68):
            t=i/67
            path0=[point(pi+side*(.036+.56*t),.127+.091*t,.004),
                V((-side*(.038+.021*t),-.15+.023*t,h-.022-.028*t)),
                V((-side*(.076+.006*t),-.108+.014*t,h-.062-.036*t)),
                V((-side*.08,-.051,h-.12-.043*t)),V((-side*.05,.042,h-.166))]
            cord(curved(path0,4),lambda a:.00169*(1-.83*a),pick([ink,ink,'鬓丝1']),5)
        for i in range(22):
            d=u(-.009,.01)
            p=[V((side*xx,yy+d,h-zz))for xx,yy,zz in [(.062,-.115,.054),(.075,-.092,.093),(.073,-.089,.161),(.078+d,-.117,.22),(.061+d,-.127,.305+u(-.044,.051))]]
            cord(curved(p,6),lambda t:.00062*(1-.95*t),pick([ink,'鬓丝1']),5)
        # Brows grow tangent to the actual forehead surface.
        eye=joint['eye.'+('L'if side>0 else 'R')+'____head']
        for i in range(94):
            t=i/93;z0=eye[2]+(.018 if w else .021)+.006*sin(t*pi)+u(-.002,.003)
            strand=[]
            for k in range(4):
                x=(.012+.045*t+.0013*k)*side;z=z0+.0011*k*(1-t)
                loc=tree.ray_cast((x,-.25,z),(0,1,0),.25)[0]
                if loc:strand.append(loc+V((0,-.00071,0)))
            if len(strand)>1:cord(strand,lambda t:.00041*(1-.859*t),ink,4)
    ob=flush(label+' · 发髻、鬓丝与眉弓',True);parent(ob,rig,'head')
    # Hair cascade clearing the cloak and shoulder line.
    for i in range(142 if w else 83):
        t=u(-1,1);dy=u(-.013,.021)
        path0=[V((.046*t,.012,h+.014)),V((.064*t,.06+dy,h-.081)),
          V((.066*t,.104+dy,h-.219)),V((.075*t,.19+dy,h-.364)),V((.109*t+.029,.257+dy,h-.511)),
          V((.107*t+.059,.288+dy,h-(.759 if w else .583)+u(-.068,.06)))]
        rr=u(.0014,.008)
        cord(curved(path0,5),lambda t:rr*(1-.967*t**4),pick([ink,ink,'鬓丝1']),6)
    hair=flush(label+' · 垂发',True);parent(hair,rig,'head')
    for s in (-1,1):
        origin=bun+V((s*.036,-.047,-.014))
        rod=origin+V((s*(.079 if w else .041),.015,.052 if w else .029))
        tube(origin,rod,.0026,thread,12,.0019)
        ball(rod,(.006,.006,.009),gem,14)
        for j in range(5 if w else 3):
            b=origin+V((s*.014*j,-.007,.008*j))
            for a in np.linspace(-1.2,1.2,5):
                ball(b+V((.006*sin(a)*s,-.001,.009*cos(a))),(.0031,.003,.0051),thread if j%2 else gem,9)
            ball(b,(.0038,.0038,.0049),'素珠',12)
        if w:
            for j in range(3):
                e=rod+V((s*(j-1)*.006,0,-.057-.021*j))
                tube(rod,e,.00059,thread,6)
                for i in range(6):ball(e.lerp(rod,i/7),(.0018,)*3,'素珠',9)
                ball(e,(.0038,.0038,.009),gem,10)
            p=V((s*.08,-.045,h-.158))
            tube(p,p+V((0,0,-.049)),.0008,thread,7)
            ball(p+V((0,0,-.052)),(.005,.005,.012),gem,14)
    for d in (.041,.047):ring(bun-V((0,0,d)),.057,.0033,thread,56)
    o=flush(label+' · 碧玉簪与步摇',True);parent(o,rig,'head')
