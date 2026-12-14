# Silk, gilt thread, spacer beads, carved jade and velvet.
for name,color,micro in [('霜绢',(.716,.797,.763),.51),('灰狐',(.539,.593,.598),.78),('孔蓝织锦',(.015,.136,.163),.56),('玄青绫',(.014,.034,.061),.43),('枣罗',(.259,.015,.009),.55),('乌纱',(.019,.012,.011),.47)]:
    mat(name,color,micro,scale=.075,bump=.00046,coord=(.64,.62,.173),weather=.43)
    b=principled(name);b.inputs['Sheen Weight'].default_value=.32;b.inputs['Sheen Roughness'].default_value=.54
    n,w0=shader(materials[name].node_tree)
    v=n('ShaderNodeTexNoise',-653,-1744);w0(n('ShaderNodeTexCoord',-900,-1676).outputs['Object'],v);w0(826.,v,'Scale')
    a=n('ShaderNodeBump',132,-1624);w0(v.outputs[0],a,'Height');w0(.13,a,'Strength');w0(.00039,a,'Distance')
    w0(a.outputs[0],b,'Normal')
mat('点翠',(.023,.379,.292),.198,.21,scale=.037,bump=.00013)
mat('绣金',(.678,.361,.099),.29,.873,scale=.038,bump=.00007)
mat('素珠',(.812,.715,.46),.25,.22,scale=.06,bump=.00011)
for i,c in enumerate([(.008,.004,.004),(.024,.014,.009),(.061,.035,.019)]):
    mat('鬓丝'+str(i),c,.341+.072*i,scale=.023,bump=.00013,coord=(2.8,2.8,.17))
    principled('鬓丝'+str(i)).inputs['Anisotropic'].default_value=.49
thread='绣金';gem='点翠'
def clothbind(ob,rig,h):
    z=xyz(ob)[:,2]
    a=np.clip((z-.51*h)/(.3*h),0,1)
    for name,weight in [('spine01',a),('root',1-a)]:
        g=ob.vertex_groups.new(name=name)
        for j in range(1,33):
            ids=np.flatnonzero(np.rint(weight*32)==j)
            if len(ids):g.add(ids.tolist(),j/32,'REPLACE')
    bind(ob,rig)
def tailored(rig,w,label,h):
    k=float(h)/1.684;width=1 if w else 1.176
    silk,outer,edging=('霜绢','灰狐','孔蓝织锦')if w else ('孔蓝织锦','玄青绫','枣罗')
    def pos(x,y,z):return V((x*width,y*k,z*k))
    def loom(rows,freq,m,amp,side=0):
        n=104;v=[]
        for z,rx,ry,dy,fall in rows:
            for j,(c,s) in enumerate(trig(n)):
                a=tau*j/n
                rad=1.+amp*(sin(freq*a+.54*z)+.61*sin((freq+9)*a-3.22*z)+.27*cos(29*a+1.32*z))*fall
                v.append(pos(c*rx*rad+side,s*ry*rad+dy,z+.006*fall*sin(6*a+z)))
        add(v,strip(n,len(rows),True),m)
        return v
    v=loom([(.047,.306,.277,.019,1),(.056,.306,.276,.019,1),(.09,.304,.268,.018,1),(.21,.284,.237,.016,1),
        (.42,.247,.203,.013,1),(.64,.217,.185,0,.89),(.84,.191,.151,-.012,.83),(.96,.156,.141,-.025,.704),
        (1.033,.142,.135,-.037,.619),(1.138,.147,.146,-.044,.513),(1.227,.173,.155,-.035,.41),
        (1.295,.195,.137,-.026,.409),(1.338,.212,.114,-.022,.408),(1.37,.192,.106,-.021,.264),
        (1.405,.121,.094,-.019,.21),(1.439,.075,.077,-.017,.156),(1.463,.063,.061,-.022,.09)],17,silk,.054)
    for j in (0,2,14):cord(v[104*j:104*(j+1)]+[v[104*j]],.004,thread,6)
    for d in [-1,1]:
        for ch in range(3):
            path0=[pos(d*x,y-.005*ch,z+.008*ch)for x,y,z in [(.047,-.061,1.46),(.092,-.097,1.391),(.048,-.161,1.322),(-.056,-.199,1.21),(-.13,-.139,1.107)]]
            cord(curved(path0,9),(.029,.019,.006)[ch],(edging,silk,thread)[ch],14)
        for n0 in range(2):
            pts=[pos(d*(.122+.026*n0),-.092,1.38),pos(d*(.169+.027*n0),-.118,1.31),pos(d*(.161+.022*n0),-.128,1.195),pos(d*(.144+.019*n0),-.131,1.093)]
            cord(curved(pts,10),.012 if n0==0 else .0035,edging if not n0 else thread,9)
        # A tube of changing section around bent arm bones, dropped lower seam and cuff facing.
        path0=curved([pos(x*d,y,z)for x,y,z in [(.137,-.014,1.343),(.199,-.021,1.279),(.24,-.002,1.102),(.26,-.073,1.043),(.207,-.184,1.055),(.093,-.253,1.079+d*.023),(.012,-.26,1.073+d*.023)]],7)
        pts=[];rings0=[];last=V((0,1,0))
        for j,c in enumerate(path0):
            s=j/(len(path0)-1);axis=(path0[min(len(path0)-1,j+1)]-path0[max(0,j-1)]).normalized()
            y1=axis.cross(last).normalized();y2=y1.cross(axis);last=y2
            rad=.094*k*(1+.322*s+.169*sin(pi*s));row=[]
            for l,(co,si) in enumerate(trig(48)):
                a=tau*l/48;t=y1*co+y2*si
                drape=.207*k*max(0.,-t.z)**2*(s**1.33)
                row.append(c+rad*(1+.052*sin(8*a+4*s)+.033*cos(13*a-s))*t-V((0,0,drape)))
            pts+=row;rings0.append(row)
        add(pts,strip(48,len(path0),True),outer if not w else silk)
        for j in [-1,-2,-4]:
            row=rings0[j];cord(row+[row[0]],.009 if j==-2 else .0036,edging if j==-2 else thread)
        ball(pos(d*.047,-.245,1.075+d*.022),(.081,.122,.124),silk)
    for j in range(4):
        z=1.013+.022*j
        vs0=loom([(z,.156,.143,-.035,.09),(z+.023,.156,.144,-.035,.073)],9,edging if j in (1,2) else '乌纱',.043)
        cord(vs0[:104]+[vs0[0]],.002,thread)
    ball(pos(0,-.181,1.053),(.053,.014,.042),thread,28)
    ball(pos(0,-.19,1.053),(.037,.01,.031),gem,28)
    for d in [-1,1]:
        ball(pos(.144*d,-.041,.052),(.083,.157,.052),'乌纱',24)
    body=flush(label+' · 交领、褶裙、拱手大袖',True);clothbind(body,rig,h)
    # Half cloak flares from a padded shoulder yoke. Vary vertical fold count and depth.
    def cloak(t,a):
        th=a*(2.39-.28*t+.13*sin(4*t))
        r=(.097+.195*min(1,t*6)**.61+.095*t*t)
        w0=.049*sin(14.51*th+1.711*t)+.035*cos(23*th-2.94*t)+.019*sin(33*th+3*t)
        rx=r*(1+w0);ry=rx*.776
        return pos(rx*sin(th),ry*cos(th)-.003+.097*t*t,1.42-(1.279-.184*abs(a)**2)*t+.016*t*sin(13*a))
    add([cloak(j/54,2*i/112-1)for j in range(55)for i in range(113)],strip(113,55),silk if w else outer)
    for d in [-1,1]:
        for a,r,m in [(1,.008,edging),(.986,.003,thread),(.934,.002,thread)]:
            cord([cloak(j/69,d*a)for j in range(70)],r,m)
    for t in (1,.976,.95):
        cord([cloak(t,2*i/147-1)for i in range(148)],.0031,thread if t!=1 else edging,6)
    for i in range(-7,8):
        a=i/8
        for d in [-1,1]:
            cord([cloak(.92-.055*sin(pi*j/20),a+d*.029*sin(tau*j/20))for j in range(21)],.0019,thread,5)
    cape=flush(label+' · 鹤氅',True);clothbind(cape,rig,h)
    cape.modifiers.new('织物厚度','SOLIDIFY').thickness=.003
    for j in range(4):
        path0=[pos(.153*cos(a),.125*sin(a)-.029,1.39+.017*j+.029*sin(a+.21*j)) for a in np.linspace(-pi/2,1.5*pi,89)]
        cord(path0,.033 if w else .021,outer if j!=0 else edging,12)
    for d in [-1,1]:
        for j in range(4):
            cord(curved([pos(*a) for a in [(d*.067,-.075,1.451-j*.014),(d*.154,-.115,1.386-j*.01),(d*.225,-.08,1.342-j*.014),(d*.262,.014,1.313-j*.021)]]),.032,outer,10)
    # Fine looped pile along the winter collar.
    if w:
        for j in range(1200):
            a=u(0,tau);v=pos(.174*cos(a),.15*sin(a)-.029,1.413+.033*sin(a)+u(-.032,.032))
            d=V((cos(a),sin(a),u(-.48,.71)))
            cord([v,v+d*.018,v+d*u(.028,.043)-V((0,0,.011))],lambda t:.00081*(1.02-t),pick([silk,outer]),4)
    v=flush(label+' · 领缘',True);parent(v,rig,'spine01')
