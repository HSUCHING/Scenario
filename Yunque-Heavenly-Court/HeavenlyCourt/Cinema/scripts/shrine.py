# Continuous load path from the old masonry podium to a new lotus.
for ob in list(group(24).objects):
    if ob.name.startswith(('鎏金莲座','莲台')):drop(ob)
buddha=next(o for o in group(24).objects if '云上坐佛' in o.name)
polish=buddha.modifiers.new('衣紋與輪廓 • 細分','SUBSURF')
polish.levels=1
polish.render_levels=2
bs=principled('赤金')
bs.inputs['Metallic'].default_value=.91
tree=materials['赤金'].node_tree
node,wire=shader(tree)
streak=node('ShaderNodeMapRange',380,-630)
wire(next(n for n in tree.nodes if n.type=='TEX_NOISE').outputs[0],streak)
for i,val in enumerate([.27,.72,.235,.484],1):wire(val,streak,i)
wire(streak.outputs[0],bs,'Roughness')
col('32  須彌 • 石心、承重環梁、仰覆蓮')
origin=(0,243,0)
lathe(origin,[(17.27,0),(17.27,17),(66.98,17),(69.6,22),(71.06,27),(71.06,0)],'青石',72)
for i,(cx,cy) in enumerate(trig(24)):
    p=V((22.2*cx,243+22.2*cy,0))
    lathe(p,[(18.39,2.11),(19.59,2.11),(20.4,1.81),(68,1.81),(68.7,2.37),(70.38,2.79),(70.38,0)],'青石',16)
    for k in range(6):
        z0=26.+8.36*k
        beam((cx*15.4,243+cy*15.4,z0),(cx*24.45,243+cy*24.45,z0),2.56,1.57,'青石')
lathe(origin,[(69,0),(69,24),(69.65,25.5),(70.26,27),(70.68,27),(71,26),(71.48,25.6),(76.6,25.6),(77.3,27.5),(78.6,29.2),(79.1,29.21),(80.63,30),(87,32.3),(91.6,37.2),(94.65,37.4),(94.65,0)],'青石',160)
for i,(cx,cy) in enumerate(trig(48)):
    ang=tau*i/48
    pos=(25.42*cx,243+25.42*cy,71.)
    lathe(pos,[(0,.78),(.47,.78),(.95,.58),(4.7,.51),(5.1,.76),(5.6,.76),(6.3,1.31)],bronze,16)
    for j in range(3):
        box((cx*(25.75+.37*j),243+cy*(25.75+.37*j),76.47+j*.48),(2.06+.72*j,1.58+.43*j,.51),gold if j==1 else dark,ang+pi/2)
    if i%3==0:bell(V((27.75*cx,243+27.75*cy,77.68)),1.52)
for h,r0,b in [(70.7,27,.29),(71.44,26,.21),(77.88,28.8,.38),(78.96,29.31,.21),(80.6,30.2,.46),(93.86,37.11,.34)]:
    ring((0,243,h),r0,b,gold,192,segments=12)
flush('金剛座 • 穿樓石心、環柱與托檐')
# Each leaf is a solid two-sided volume. Sections contract at the rolled
# lip. A medial rib, off-axis tip and cupped shoulders break the silhouette.
for tier,(count,rad,z0,height,reach) in enumerate([(37,30,80.8,-3.7,4.5),(31,30.1,80.3,7.2,9.9),(25,32,83.71,8.3,10.3),(21,32.5,87.7,7.49,7.82)]):
    for j in range(count):
        A=tau*(j+.38*tier+u(-.036,.036))/count
        H=height*u(.87,1.08);D=reach*u(.94,1.06)
        twist=u(-.46,.46);bend=u(-1,1);width=u(1.06,1.24)
        def leaf(t,w,back=0):
            width0=.44*(1-t)+.87*sin(pi*t)**.62+.034
            a=A+pi/count*(width0*width*w+twist*(t*t-.3))
            curl=sin(t*pi*.82)
            r=rad+D*(.92*curl+.3*t)-1.52*w*w*curl+.41*exp(-28*w*w)*curl+.44*t**9
            r-=back*(.21+.76*sin(t*pi))
            z=z0+H*(.21*t+.79*t*t)+(.93*w*w+.63*bend*w)*sin(pi*t)+.26*sin(w*7+t*2)*t**4
            return (r*cos(a),243+r*sin(a),z)
        n=21;k=25;nk=n*k
        pts=[leaf(jj/(k-1),2*ii/(n-1)-1,b) for b in (0,1) for jj in range(k)for ii in range(n)]
        faces=strip(n,k)
        edge=list(range(n-1))+[n-1+i*n for i in range(k-1)]+list(range(nk-1,nk-n,-1))+[n*i for i in range(k-1,0,-1)]
        faces+=[tuple(i+nk for i in q[::-1]) for q in faces]
        faces+=[(b,a,a+nk,b+nk)for a,b in zip(edge,edge[1:]+edge[:1])]
        if H<0:faces=[q[::-1] for q in faces]
        add(pts,faces,lotus if j%5 else '莲华')
        for w in (-1,1):
            cord([leaf(i/24,w)for i in range(25)],lambda t:.072+.069*sin(t*pi),gold,8)
        for w in (-.53,0,.53):
            cord([leaf(i/24,w*(1-i/30))for i in range(2,23)],lambda t:.016+.058*sin(pi*t),gold if not w else lotus,6)
    flush('翻瓣 • '+str(tier+1),True)

# Rebuild all four elevations of the central hall. Keep the original
# tiled roofs and setbacks, replace their templated window walls.
col('33  六重內殿 • 明間、斗栱、迴廊與隔扇')
for ob in list(group(22).objects):
    if ob.name.startswith('廊柱') and len(ob.data.vertices)>20000:drop(ob)
for i,power in enumerate([.035,.24,.68,1.69]):
    mat('紗'+str(i),(.48,.226,.092),.73,scale=.76,bump=.002,glow=power)
for l,(w,d,bays) in enumerate(zip((128,114,99,88,78,68),(92,87,77,72,62,57),(17,15,13,13,11,9))):
    cy=233.68+l*1.4;z0=18.99+l*8.36
    box((0,cy,z0-.22),(w+2.83,d+2.83,.58),'玉陛')
    box((0,cy,z0+6.6),(w+1.23,d+1.23,.49),'梁')
    for side in range(4):
        width,depth=(w,d) if side%2==0 else (d,w)
        n=bays if side%2==0 else round(bays*d/w)
        dx=width/n
        a=side*pi/2
        tangent=V((cos(a),sin(a),0));normal=V((-sin(a),cos(a),0))
        def pt(x,y,z):
            return V((0,cy,z0+z))+tangent*x+normal*(y-depth*.5)
        def block(x,y,z,b,t,h,m):box(pt(x,y,z),(b,t,h),m,a)
        block(0,0,5.35,width+1,.59,.49,'朱漆')
        block(0,-.83,6.12,width+2,.49,.44,'青绿')
        block(0,-1.41,6.49,width+3,.42,.33,'梁')
        for j in range(n+1):
            x=j*dx-width/2
            if j<n:
                lathe(pt(x,0,0),[(.04,.73),(.3,.72),(.46,.55),(.63,.49),(5.28,.42),(5.38,.62)],'朱漆',24)
                for z,r in [(.42,.59),(.62,.51),(4.83,.46)]:ring(pt(x,0,z),r,.067,gold,20)
                for k in range(3):
                    Y=-.36*k;Z=5.22+.41*k
                    block(x,Y,Z,.82+.88*k,.55,.261,'青绿')
                    block(x,Y,Z+.18,.32,1.92+.68*k,.24,'梁')
                    for t in (-1,1):
                        block(x+t*(.32+.36*k),Y,Z+.22,.38,.46,.29,'朱漆')
                        beam(pt(x+t*.13,Y,Z-.11),pt(x+t*(.58+.41*k),Y,Z+.22),.23,.21,gold)
                beam(pt(x,.2,4.83),pt(x,-2.21,6.61),.31,.28,'梁')
            if j==n:continue
            mid=x+dx/2
            portal=(j==n//2 and side%2==0 and l in (0,3,5))
            inset=u(3.35,4.61)
            if not portal or l>0:
                block(mid,9.27,3,dx,.36,6.35,'深檐')
            if j>0:
                block(x,6.36,3.22,.38,6.2,6.38,'梁')
            if l or not portal:
                balustrade(pt(x,-.83,.091),pt(x+dx,-.83,.091),4,'梁',1.25,gold)
            if portal:
                for s in (-1,1):block(mid+s*(dx/2-.66),3.31,2.88,1.12,.23,5.66,'朱漆')
                block(mid,1.29,4.73,dx*.69,.38,1.22,'青金')
                continue
            mood=R.choices([0,1,2,3],[4,2,3 if l in (0,3) else 1,1])[0]
            count=pick([4,6,6,8])
            for i in range(count):
                px=x+dx*(i+.5)/count
                if 0<i<count-1 and R.random()<.31: continue
                D=dx/count
                block(px,inset,1,D-.018,.22,1.86,'朱漆' if mood else '檀木')
                block(px,inset,3.32,D-.046,.13,2.89,'紗'+str(max(0,mood-(i==1))))
                block(px-D*.5,inset-.126,2.69,.106,.18,5.39,'檀木')
                block(px,inset-.118,3.27,.056,.079,2.92,'梁')
                for h in (1.93,2.43,4.25,4.76):block(px,inset-.124,h,D,.155,.104,'檀木')
            block(mid,inset,5.66,dx,.32,1.64,'梁')
            if mood>0:
                block(mid,8.91,3.1,dx*.61,.13,3.51,'紗'+str(min(3,mood+1)))
                lathe(pt(mid+u(-1.95,1.95),6.37,0),[(.12,.42),(1.31,.22),(1.74,.69),(2.12,.83)],bronze,12)
                if mood>=2 and side==0:light('內殿 • 燭光',pt(mid,5.5,2.13),u(95,285),(1,.43,.139),.8)
            if R.random()<.29:
                p=pt(mid+u(-2.4,2.4),-.61,5.91)
                tube(p,p-V((0,0,1.32)),.031,bronze)
                lathe(p,[(-2.21,.12),(-2.07,.32),(-1.73,.394),(-1.32,.33),(-1.21,.13)],'灯纱' if mood or R.random()<.39 else '朱绸',16)
                tube(p-V((0,0,2.21)),p-V((0,0,2.62)),.051,'朱绸')
        flush('第%d重 • %s'%(l+1,'南東北西'[side]))
