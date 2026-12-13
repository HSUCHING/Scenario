# 1. Load path from each pair of raking stringers to a crosshead housed in the posts.
R.seed(10618)
col('58  过涧 • 梯颊、枕梁和包铁')
elm='榆木 • 残朱';band='熟铁 • 烧蓝';sap='榆木 • 端面'
mat(elm,(.174,.043,.016),.62,scale=1.07,bump=.009,coord=(.128,2.12,2.76),weather=1.)
mat(sap,(.159,.076,.032),.73,scale=.187,bump=.004,weather=.96)
fieldfinish(band,(.051,.065,.063),.455,.83,.153,.004,(.119,.046,.014),(.506,.631))
def grain(name,img,r,blend=.87):
    t=materials[name].node_tree;n,w=shader(t);bs=principled(name)
    p=n('ShaderNodeNewGeometry',-1647,1433)
    v=n('ShaderNodeVectorMath',-1413,1415,operation='MULTIPLY')
    w(p.outputs['Position'],v);w(r,v,1)
    def tex(k,y):
        x=n('ShaderNodeTexImage',-1158,y,projection='BOX',projection_blend=.146)
        x.image=bpy.data.images[img+'-'+k+'.jpg'];w(v.outputs[0],x)
        return x.outputs[0]
    a=n('ShaderNodeMixRGB',-420,1400,blend_type='MULTIPLY')
    w(blend,a);slot=bs.inputs['Base Color']
    w(slot.links[0].from_socket if slot.is_linked else tuple(slot.default_value),a,1)
    c=n('ShaderNodeVectorMath',-719,1512,operation='SCALE')
    w(tex('Diffuse',1512),c);w(3.4,c,'Scale');w(c.outputs[0],a,2);w(a.outputs[0],bs,'Base Color')
    b=n('ShaderNodeBump',135,1317)
    w(.78,b,'Strength');w(.031,b,'Distance');w(tex('Displacement',1200),b,'Height')
    if bs.inputs['Normal'].is_linked:w(bs.inputs['Normal'].links[0].from_socket,b,'Normal')
    w(b.outputs[0],bs,'Normal')
for name,r in [(elm,(.21,.72,.95)),('崖阴 • 赤木',(1.02,1.17,.26)),('千年朱',(1.4,1.4,.23)),('梁',(.319,.91,.83))]:
    grain(name,'rough_wood',r,.805 if name!='千年朱' else .54)
for k in range(3):
    sign=1 if k%2==0 else -1
    y=23.23 if k<2 else 25.74
    z=24.08+5.61*k;x=-19.22 if sign==1 else -10.13
    a=V((x,y,z));b=V((-10.14 if sign==1 else -19.21,y,z+5.61))
    for side in (-1,1):
        p=a+V((0,side*.947,-.423));q=b+V((0,side*.947,-.423))
        beam(p,q,.287,.615,elm)
        for j in range(1,12):
            r=p.lerp(q,j/12)+V((0,side*.138,.076))
            tube(r,r+V((0,side*.056,0)),.047,sap,10,.039)
        for t in [.061,.169,.831,.939]:
            v=p.lerp(q,t)
            beam(v-(q-p)*.007,v+(q-p)*.007,.326,.644,band)
            for dz in (-.14,.14):
                r=v+V((0,side*.16,dz))
                tube(r,r+V((0,side*.057,0)),.049,band,8,.031)
    for j,seat in enumerate([a,b]):
        x,y,z=seat;d=sign*(1-2*j)
        xx=x+d*.206
        # Lower and upper tenons seat at different elevations on the same stringer.
        h=z-.954+(.115 if j==0 else -.115)
        box((xx,y,h),(.638,2.96,.517),elm)
        for side in (-1,1):
            v=y+side*1.402
            box((xx,v,h),(.689,.14,.562),band)
            box((xx,v+side*.133,h),(.503,.13,.394),sap)
            for i in [-1,1]:
                tube((xx+i*.148,v+side*.175,h),(xx+i*.148,v+side*.243,h),.053,band,12,.042)
        for side in [-1,1]:
            yy=y+side*.858
            low=V((x-.339*d,24.56+1.48*(1 if y>24 else -1),z-3.39))
            high=V((xx+1.56*d,yy,z-.617+(1-2*j)*.782))
            beam(low,high,.251,.316,elm)
            box((xx,yy,h-.351),(1.48,.411,.244),elm)
            box((xx-.14*d,yy,h-.56),(1.05,.358,.218),dark)
for x,z in [(-20.41,24.08),(-8.94,29.69),(-20.41,35.3),(-8.94,40.91)]:
    for d in [-1,1]:
        xx=x+d*1.16
        for side in (-1,1):
            y=24.56+1.48*side
            for off in (2.35,2.57,4.76):
                tube((xx,y,z-off),(xx,y,z-off+.12),.29,band,24)
                for v in range(7):
                    c=V((xx,y,z-off+.06));u0=V((cos(tau*v/7),sin(tau*v/7),0))
                    tube(c+.274*u0,c+.321*u0,.034,band,8,.026)
            beam((xx,y,z-3.71),(x-.16*d,y,z-1.71),.257,.275,elm)
        box((xx,24.55,z-2.27),(.424,5.177,.296),elm)
    for v in (22.965,26.135):
        box((x,v,z-2.102),(3.23,.46,.352),elm)
flush('梯颊 • 六道穿枕节点和铁箍',False,.012)
# 2. Cut actual openings in the solid backing behind selected lattices.
col('59  经阁 • 厢房、壁柜与障扇')
mat('檀墙 • 灰泥',(.213,.16,.105),.85,scale=.82,bump=.004)
for j,basecol in enumerate(((.025,.031,.029),(.097,.068,.038),(.33,.181,.068),(.621,.317,.109))):
    mat('隔扇纸'+str(j),basecol,.83,scale=.317,bump=.0016,glow=[.002,.061,.41,1.06][j])
dirs=[]
for k in (19,20):
    for o in group(k).objects:
        if not o.name.startswith('廊柱、斗栱、隔扇'):continue
        g=o.data;q=xyz(o)
        slots=[m.name for m in g.materials]
        for i in range(4):g.materials.append(materials['隔扇纸'+str(i)])
        remove=[]
        for face in g.polygons:
            if face.material_index>=len(slots) or face.area<1.38 or face.normal.y>-.995:continue
            if not slots[face.material_index].startswith(('窗','雪纸')):continue
            ix=min(face.vertices)
            verts=q[ix:ix+8]
            x,y,z=verts.mean(0)
            width,thick,height=np.ptp(verts,axis=0)
            if y>32 and k==19:continue
            offset=pick([0,0,1,1,1,2,3])
            for f in g.polygons[face.index-2:face.index+4]:f.material_index=len(slots)+offset
            if k!=19 or not (-7<x<4) or not (abs(x)<1 or (x<0 and z<28) or (x>1 and z>29)):continue
            if not g.polygons[face.index-6].material_index<len(slots):continue
            if slots[g.polygons[face.index-6].material_index]!='檀木':continue
            remove+=list(range(ix-8,ix+8))
            dirs.append((float(x),float(y),float(z)))
            w0=width/.899;floor=z-height*.52
            for off in [-1,1]:
                box((x+w0*.49*off,y+1.56,z),(.088,3.34,height*2.13),'檀墙 • 灰泥')
                box((x+width*.491*off,y,z),(.092,.27,height+.17),elm)
                box((x,y,z+off*height*.674),(w0,.23,height*.354),'檀木')
                box((x,y,z+off*height*.506),(w0,.37,.106),elm)
            box((x,y+3.14,z),(w0,.23,height*1.927),'檀墙 • 灰泥')
            box((x,y+1.49,floor-.54),(w0,3.03,.124),'地板')
            for row in range(4):
                h=floor-.116+row*.437
                box((x,y+2.49,h),(w0,.778,.081),elm)
                for book in range(11):
                    xx=x+(book-5)*w0/12.6
                    if u(0,1)<.27:continue
                    tube((xx,y+2.04,h+.133),(xx,y+2.65,h+.133),.085,pick(['素纸','棉纸','竹']),9)
            for s0 in [-1,1]:
                if s0==1 and x<0:continue
                a=x+s0*width*.37
                box((a,y+.118,z),(width*.257,.043,height*.977),'隔扇纸1')
                for j in range(3):
                    box((a,y+.083,z+(j-1)*height*.29),(width*.27,.075,.036),dark)
            if x>=0 or z<27:
                p=V((x+.106,y+1.31,z+.156))
                lathe(p,[(-.232,.117),(-.16,.189),(.139,.189),(.27,.073)],'灯纱',17)
                tube(p+V((0,0,.26)),p+V((0,0,2.26)),.022,band)
                light('厢内藏灯',p+V((-.21,-.24,0)),u(42,83),(1,.359,.116),.26)
        if remove:
            bm=bmesh.new();bm.from_mesh(g);bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm,geom=[bm.verts[j]for j in remove],context='VERTS')
            bm.to_mesh(g);bm.free();g.update()
print('ROOMS',dirs,flush=True)
assert len(dirs)>=2
flush('开间 • 真空窗、卷轴书架和木障',False,.005)
# 3. Replace the two large fill sources. Reduce veiling glare only during the ascent.
obj('落雪的天窗').data.energy=2480
obj('山外的反光').data.energy=5130
obj('融雪斜照').data.energy=63
for f,v in [(0,0),(120.32,0),(120.68,1),(264.31,1),(264.68,0),(360.3,0)]:
    fog.inputs['Density'].default_value=.00286 if v else .0055
    fog.inputs['Density'].keyframe_insert('default_value',frame=f)
    sc.view_settings.exposure=-.06 if v else .44
    sc.view_settings.keyframe_insert('exposure',frame=f)
sc.render.motion_blur_shutter=.301
obj('02   入云栈').data.dof.aperture_fstop=8
onlysurface('灯笼',.73)
setcam('02   入云栈',121,144,(1.02,-1.68,16.97),(-7.46,16.37,39.19),(-12.6,29,24.56),(-21.61,34.61,47.51))
# 4. Control candle reflections at the flame and introduce broken snow at the shrine.
col('60  供前 • 踩雪与洇水')
for name,v,c0 in [('焰根',.31,(.064,.094,.316)),('火芯',2.86,(1,.617,.181)),('火苗',1.77,(1,.169,.009)),('焰尖',.91,(1,.078,.006))]:
    bs=principled(name)
    bs.inputs['Emission Strength'].default_value=v
    bs.inputs['Emission Color'].default_value=(*c0,1)
    bs.inputs['Base Color'].default_value=(.001,.0005,.0004,1)
    bs.inputs['Specular IOR Level'].default_value=.015
for o in group(14).objects:
    if o.type=='LIGHT':o.data.shadow_soft_size=.079
grain('夯雪','snow_02',(.93,.83,.67),.4)
for i in range(59):
    cx=u(-5.,6.);cy=u(36.,49.)
    if abs(cx)<1.26 and R.random()<.7:continue
    for j in range(17):
        xx=cx+u(-.49,.49);yy=cy+u(-.18,.18)
        ball((xx,yy,10.943+u(-.033,.0)),(u(.042,.28),u(.03,.16),u(.026,.077)),pick(['夯雪','雪','夯雪']),8)
flush('前庭 • 檐滴处的碎雪',True)
