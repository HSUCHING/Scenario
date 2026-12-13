# R9 | Stance correction is in pilgrim.py so the swinging boot, knee and coat move together.
R.seed(19688)
col('56  过桥 • 持灯人')
traveller(3,-.25,113.72,16,9,'蓑呢','绛披风',None,True)
traveller(4,1.12,124.36,17,3,'靛青棉','土布',None,True)
# Let the camera see the ground, and the bronze feet of the two incense burners.
setcam('05   须弥金身',529,192,(-7.47,94.61,19.2),(4.09,109.56,20.28),(-3.62,223,74),(-.91,232,82))
c=obj('05   须弥金身');c.data.lens=14.82;c.data.shift_y=.007
# Individual folds in the streamers. Rephase only the existing cloth keys.
for k,o in enumerate([o for o in sc.objects if o.name.startswith('风幡')]):
    keys=o.data.shape_keys
    for l in keys.animation_data.action.layers:
        for strip0 in l.strips:
            for bag in strip0.channelbags:
                for fc in bag.fcurves:
                    if not fc.data_path.startswith('key_blocks'):continue
                    for key in fc.keyframe_points:
                        t=key.co.x
                        delay=[0,27,-12,-37,16,-25][k]*sin(pi*t/734)
                        key.co.x+=delay;key.handle_left.x+=delay;key.handle_right.x+=delay
                    fc.update()
    for j,block in enumerate(keys.key_blocks[1:]):
        q=np.empty((len(block.data),3),'f')
        block.data.foreach_get('co',q.ravel())
        grid=q.reshape(94,33,3)
        v=np.linspace(0,1,94)[:,None]
        w=np.linspace(-.5,.5,33)[None,:]
        amp=[.4,.68,.34,.72,.54,.31][k]
        grid[:,:,0]+=amp*v*np.sin(5.6*v-j*tau/10+k*2.65)
        grid[:,:,1]-=v*(.62+.74*np.sin(9.5*v-2*j*tau/10+3*w+k))
        block.data.foreach_set('co',q.ravel())
# Closer to the west cliff, rising along the eaves instead of staring into their underside.
setcam('02   入云栈',121,144,(1.07,-1.6,17.25),(-6.76,16.31,38.98),(-7.3,28,23.39),(-21.41,36.26,46.3))
c=obj('02   入云栈');c.data.lens=17.35
col('54  檐雪反照 • 高窗与转折栈台')
light('落雪的天窗',(-4.86,12.6,39.42),23400,(.642,.808,1),18,(-14.08,24.13,30.06),'AREA')
light('山外的反光',(-24.16,10.44,31.61),13540,(.84,.878,1.),14.25,(-12,26,27),'AREA')
light('融雪斜照',(1,31.26,16.44),138,(1,.767,.519),3.61,(1.32,35.05,11.86),'AREA')
# Separate lit paper from the shadowed upper screen. Keep the old dark inserts.
for i,power in enumerate((.11,.45,.87)):onlysurface('雪纸 • '+str(i),power)
for o in [obj('外栈'),obj('栈阁补强')]:
    q=xyz(o)
    # Scale only the long column staves about their own axes.
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
    seen=set()
    for v in bm.verts:
        if v.index in seen:continue
        strand=[v];seen.add(v.index)
        for a in strand:
            for e in a.link_edges:
                b=e.other_vert(a)
                if b.index not in seen:seen.add(b.index);strand.append(b)
        if len(strand) not in (36,40):continue
        ix=[a.index for a in strand]
        p=q[ix];bounds=np.ptp(p,axis=0)
        if bounds[2]>3.65 and max(bounds[:2])<.9:
            q[ix,:2]=p[:,:2].mean(0)+.771*(p[:,:2]-p[:,:2].mean(0))
    bm.free();update(o,q)
# Melt patches and icicles at the end of the eaves. Keep their attachment faces.
o=obj('屋面 • 沿瓦当');q=xyz(o)
base0=q.copy()
q[:,2]+=.083*np.sin(2.71*q[:,0]+.93*q[:,1])+.043*np.sin(6.83*q[:,1]+.32*q[:,0])
q[:,2]-=.134*np.maximum(0,np.sin(1.031*q[:,1]-q[:,0]*.477))
update(o,q)
# Carrying poles, storage crates and rice-straw bundles on the inside landings.
for a,x,y,z in [(1,-20.21,26.28,24.1),(-1,-9.07,22.73,29.71),(1,-20.68,23.18,35.32)]:
    for i in range(3):
        p=V((x+u(-.35,.35),y+i*.378,z+.049))
        lathe(p,[(0,.233),(.18,.293),(.45,.271),(.55,.121),(.62,.169)],'土布',16,1,.73)
        ring(p+V((0,0,.51)),.159,.018,'竹',24)
        for j in range(4):
            d=V((u(-.126,.122),u(-.083,.091),.55))
            tube(p+d,p+d+V((u(-.196,.146),.014,u(.65,1.31))),.023,'竹',7)
    box((x-.52,y+.11,z+.253),(.56,.73,.51),'檀木',.32)
    for i in (-.19,.19):box((x-.52+i,y+.14,z+.269),(.059,.786,.534),'梁',.32)
flush('廊上 • 竹篓与行箧',False,.007)
# 3. Transfer only flame faces out of the candle mesh. The wicks and wax stay where made.
col('55  梵烟 • 焰心与新蜡')
wax=obj('蜡油挂壁')
flames={'焰根','火芯','火苗','焰尖'}
bm=bmesh.new();bm.from_mesh(wax.data)
burning=[v for v in bm.verts if v.link_faces and wax.material_slots[v.link_faces[0].material_index].name in flames]
for p in burning:
    for face in p.link_faces:
        if face.verts[0]!=p:continue
        add([tuple(v.co) for v in face.verts],[tuple(range(len(face.verts)))],wax.material_slots[face.material_index].name)
bmesh.ops.delete(bm,geom=burning,context='VERTS');bm.to_mesh(wax.data);wax.data.update();bm.free()
fire=flush('烛焰 • 十二芯',True)
assert fire
# Identify each connected flame by wick position even though adjacent height bands are separate solids.
q=xyz(fire)
flocks={}
for i,v in enumerate(q):
    near=next((p for p in flocks if np.linalg.norm(v[:2]-p)<.037),None)
    if near is None:near=tuple(v[:2]);flocks[near]=[]
    flocks[near].append(i)
assert len(flocks)==12,len(flocks)
fire.shape_key_add(name='无风',from_mix=False)
for j in range(14):
    block=fire.shape_key_add(name='焰相 %02d'%j,from_mix=False)
    coords=q.copy()
    for k,ids in enumerate(flocks.values()):
        a=q[ids];height=np.ptp(a[:,2]);t=(a[:,2]-a[:,2].min())/height
        phase=tau*j/14
        x=phase+2.157*k
        bend=.009*sin(x)+.004*cos(3*phase+.71*k)-.007*sin(1.96*k)
        coords[ids,0]+=bend*t**1.71+.0031*np.sin(t*3.4+x)*t
        coords[ids,1]+=.0081*cos(2*phase+1.33*k)*t**2
        coords[ids,2]+=height*t*(.117*sin(2*phase+k)+.071*cos(x)+.286*sin(1.65*k))
    block.data.foreach_set('co',coords.ravel())
    for f in range(j-14,736,14):
        for delta in (-1,0,1):
            block.value=float(delta==0);block.keyframe_insert('value',frame=f+delta)
for m in flames:onlysurface(m,.71)
for o in group(14).objects:
    if o.type!='LIGHT':continue
    for f in range(1,724,4):
        t=.109*f+o.location.x*6.7
        o.data.energy=2.07+.43*sin(t)+.23*sin(t*1.96+o.location.z)
        o.data.keyframe_insert('energy',frame=f)
    o.data.shadow_soft_size=.056
for m in ('烛蜡','积蜡'):
    b=principled(m);n,w=shader(materials[m].node_tree)
    source=b.inputs['Base Color'].links[0].from_socket
    g=n('ShaderNodeNewGeometry',-1066,-2556)
    no=n('ShaderNodeTexNoise',-843,-2477);w(g.outputs['Position'],no);w(21.,no,'Scale');w(5.,no,'Detail')
    dip=n('ShaderNodeMapRange',-458,-2482)
    for i,x in enumerate((no.outputs[0],.31,.642,.01,.79)):w(x,dip,i)
    varnish=n('ShaderNodeMixRGB',26,-2375);w(dip.outputs[0],varnish);w(source,varnish,1)
    w((.116,.009,.0028,1) if m=='烛蜡' else (.507,.092,.034,1),varnish,2)
    w(varnish.outputs[0],b,'Base Color')
    b.inputs['Subsurface Weight'].default_value=.31
    b.inputs['Subsurface Scale'].default_value=.008
# Rubbed touching surfaces of the censer, only on the lip and tops of the handles.
pot=obj('鎏边铜炉')
fieldfinish('触金 • 熟铜',(.399,.162,.045),.29,.842,.083,.00064,(.104,.061,.031),(.529,.703))
pot.data.materials.append(materials['触金 • 熟铜'])
for face in pot.data.polygons:
    v=face.center
    if (abs(v.x-1.61)>.208 and v.z>11.951) or (11.962<v.z<11.983 and .197<math.hypot(v.x-1.61,v.y-35.045)<.213):
        if pot.material_slots[face.material_index].name in ('古铜','黄铜'):face.material_index=len(pot.data.materials)-1
obj('03   一炷香').data.lens=43.6
obj('03   一炷香').data.shift_y=.041
for j in range(3):
    m=materials['香篆 '+str(j)]
    m.cycles.volume_step_rate=.067
    tr=m.node_tree
    vol=next(v for v in tr.nodes if v.type=='VOLUME_SCATTER')
    n,w=shader(tr)
    d=n('ShaderNodeMath',-45,-684,operation='MULTIPLY')
    w(vol.inputs[1].links[0].from_socket,d);w(1.87,d,1)
    w(d.outputs[0],vol,1)
    vol.inputs[0].default_value=(.876,.902,.976,1)
    vol.inputs[2].default_value=-.12
# 4. Replace the exposed row of short struts with a continuous carved stone bed.
col('57  盘山 • 卷壁石胎与刻痕')
drop(obj('嵌龙龛'))
sp=xyz(obj('連續龍軀')).reshape(-1,32,3)
ax=sp.mean(1)
profiles=[]
for i in range(len(sp)-15):
    x,y,z=ax[i]
    r=float(np.linalg.norm(sp[i,0]-ax[i]))
    tangent=V(ax[min(len(ax)-1,i+1)]-ax[max(0,i-1)])
    side=tangent.cross(V((1,0,0))).normalized()
    for j in range(23):
        t=j/22*2-1
        width=(1.41+.059*sin(.102*i))*r+.211
        a=y+side.y*width*t;b=z+side.z*width*t
        wall=-43.14-.0025*(a-136)**2-.071*b
        ridge=sin(.069*i+9*t)*.081+.031*cos(.27*i-22*t)
        reach=(x-wall-.22*r)*max(0,1-t*t)**.59
        profiles.append((wall-.255+max(.15,reach)+ridge,a,b))
    for t in (1,-1):
        a=y+side.y*width*t;b=z+side.z*width*t
        profiles.append((-44.57-.0025*(a-136)**2-.071*b,a,b))
add(profiles,strip(25,len(profiles)//25,True),'岩彩 • 石灰底')
flush('壁心 • 内嵌盘龙石脊',True)
# Hand-tooled facets and tiny variations on carved ashlar, keeping all arches in place.
for o in [obj('石拱 • 双肩'),obj('整石 • 拱券'),obj('抱墩 • 滴水')]:
    q=xyz(o)
    q[:,1]+=.048*np.sin(.64*q[:,0]+1.27*q[:,2])+.031*np.sin(2.7*q[:,0]+1.99*q[:,2])
    update(o,q)
    for mod in o.modifiers:
        if mod.type=='BEVEL':mod.width=.069;mod.segments=3
# Separate cloud bands from the tower, favour a lateral shaft over a frontal wash.
for c in (group(29),group(47)):
    for o in c.objects:
        x,y,z=o.location
        if y>160 and x>42 and 24<z<116:
            o.location.y+=49;o.scale.z*=.72
obj('壁间光').data.energy=3760
obj('长明金身').data.energy=48500
obj('长明金身').location.z+=rise
sc.frame_set(621)
sun.data.energy=3.65
for f in (360.7,722):sun.data.keyframe_insert('energy',frame=f)
