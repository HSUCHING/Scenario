# R17. Re-seat the eyes, choreograph a response, bind the hair, load the snow.
R.seed(170053)
def paint_eyes(rig,label,w):
    eye=obj(label+' · 双眸');g=eye.data
    points=xyz(eye);tex=[]
    # The stock corneal cap maps to a dark alpha swatch. Use the iris colour across
    # the forward surface, specular from the wet coat, and keep anatomical pivots.
    for loop in g.loops:
        x,y,z=points[loop.vertex_index]
        pivot=rig.data.bones['eye.'+('L' if x>0 else 'R')].head_local
        tex.append([.707+20.56*(x-pivot.x),.703+20.56*(z-pivot.z-.00034)])
    g.uv_layers.active.data.foreach_set('uv',np.asarray(tex,'f').ravel())
    m=principled(label+' • 肤');m.inputs['Subsurface Weight'].default_value=.065
    m.inputs['Subsurface Scale'].default_value=.0032
    m.inputs['Specular IOR Level'].default_value=.34
    m=principled('眸 • 茶珀')
    m.inputs['Coat Weight'].default_value=.59
    m.inputs['Coat Roughness'].default_value=.058
    m.inputs['Emission Color'].default_value=(.295,.239,.176,1)
    m.inputs['Emission Strength'].default_value=.035
def cues(rig,body,w):
    # Cuts occupy the gap between exposures. Hold both sides of every discontinuity.
    for f in (-1,120.45):place(rig,f,(-.63,-5,.031)if w else(.66,-4.42,.009),pi+(-.28 if w else .231))
    for f in (120.55,360.45):place(rig,f,(1.109 if w else 2.023,35.967 if w else 36.136,10.844),.315 if w else -.467)
    for f in (360.55,528.45):place(rig,f,(-20.32,109,17.935)if w else(-19,109.47,17.934),pi+(.33 if w else .169))
    for f in (528.55,722):place(rig,f,(-.652 if w else .566,105.35 if w else 106.096,17.935),pi+(.185 if w else -.104))
    for prop in ('location','rotation_euler'):
        for ii in range(3):
            for k in curve(rig,prop,ii).keyframe_points:k.interpolation='LINEAR'
    for f in range(-2,725,3):
        turn=lambda t,wid:.5+.5*math.tanh((f-t)/wid)
        breath=sin(f*.076+1.31*w)
        meet=turn(24 if w else 39,9)-turn(67 if w else 81,11)
        watch=turn(276 if w else 281,7)-turn(310 if w else 323,8)
        bow=turn(309 if w else 323,7)-turn(340 if w else 352,6)
        look=turn(385 if w else 412,15)-turn(489,22)
        awe=turn(540+30*w,21)
        yaw=(-.87 if w else .84)*meet+(.55 if w else -.479)*watch+look*.335+.067*cos(.059*f+2.31*w)
        pitch=-.177+.145*meet if f<265 else (.031+bow*.205-.116*watch*(1 if w else -.58) if f<=360 else -.149-.237*look-.238*awe)
        for name,rate in [('neck01',.195),('neck02',.17),('neck03',.172),('head',.463)]:
            rotate(rig,name,((pitch+.019*breath)*rate,(.058*meet-.075*watch+.019*sin(f*.03))*rate,yaw*rate),f)
        rotate(rig,'spine01',(.023*breath+.191*bow,.041*meet+.016*cos(f*.048),.147*yaw),f)
        rotate(rig,'spine02',(.056*bow,.006*cos(f*.048),.035*yaw),f)
        for b in ('eye.L','eye.R'):
            rotate(rig,b,(-.026*breath+.049*bow-.05*awe,0,.157*yaw+.036*sin(f*.19)),f)
    # The second performer answers late. Lids stay down through the bow.
    keys=body.data.shape_keys
    for key in ('微启','含笑','眨眼','凝眉'):
        data=keys.key_blocks[key]
        fc=curve(keys,data.path_from_id('value'),0);fc.keyframe_points.clear()
        track={'眨眼':[(1,0),(47,0),(50,.98),(54,0),(269,0),(274,.9),(278,0),(306,0),(317,.985),(337,.97),(346,0),(398,0),(401,.996),(406,0),(568,0),(571,.951),(576,0),(691,0),(694,.96),(699,0)],
               '含笑':[(2,.01),(29,.01),(61,.39),(96,.05),(269,.02),(300,.32),(322,.015),(709,.013)],
               '微启':[(1,.0),(41,.093),(64,.006),(261,0),(294,.092 if w else 0),(318,0),(416,.08),(490,0),(630,.05)],
               '凝眉':[(1,.12),(48,.32),(87,.02),(305,.23),(330,.01),(414,.49),(501,.087),(642,.31)]}[key]
        for f,value in track:
            data.value=value if key!='含笑' or w else value*.27
            data.keyframe_insert('value',frame=f+(0 if w else 11))
def wind(ob,w,kind):
    q=xyz(ob);x,y,z=q.T;h=1.684 if w else 1.821
    h1=kind=='hair'
    if h1:
        q[:,1]+=.124*np.clip((h-z-.139)/.34,0,1)**1.7
        q[:,0]+=.023*np.sin(x*51+z*14)*np.clip((h-z-.19)/.46,0,1)
        update(ob,q)
    t=np.clip((h-z-(.207 if h1 else .4))/(.57 if h1 else 1.116),0,1)
    # Two spatial harmonics. Four damped response curves allow independent delayed tips.
    amp=(.149 if h1 else .084)*t**1.71
    if not h1:amp*=np.clip((y+.29)/.47,.24,1.)
    phase=2.67*t+.183*np.sin(47*x+1.3*t)
    ob.shape_key_add(name='松弛',from_mix=False)
    for ix in range(4):
        b=ob.shape_key_add(name='阵风 %d'%ix,from_mix=False);b.slider_min=-1
        a=amp*np.sin(phase*(1+ix//2)+ix%2*pi/2)
        offset=np.stack([a,(.423 if h1 else .65)*a*np.cos(x*19+2*t),.24*a*np.sin(x*29+phase)],axis=1)
        b.data.foreach_set('co',np.float32(q+offset).ravel())
        value=speed=0.
        for f in range(-120,725):
            gain=.09 if 250<f<359 else .82
            a=(.079 if ix<2 else .147)*f+ix%2*pi/2+.41*w
            force=gain*(.715 if ix<2 else .297)*(sin(a+.73*sin(.044*f))+.29*cos(.032*f+.9*w))
            speed+=.073*(force-value)-.213*speed;value+=speed
            if f>=-4 and f%4==0:
                b.value=min(1,max(-1,value));b.keyframe_insert('value',frame=f)
for rig,body,w,label in cast:
    paint_eyes(rig,label,w);cues(rig,body,w)
    hair=obj(label+' · 垂发')
    hair.parent_type='OBJECT';hair.matrix_parent_inverse=Matrix.Identity(4)
    q=xyz(hair);weights0=np.clip(((1.684 if w else 1.821)-q[:,2]-.147)/.21,0.,1.)
    for name,amount in [('head',1-weights0),('spine01',weights0)]:
        grp=hair.vertex_groups.new(name=name)
        for i in range(1,33):
            where=np.flatnonzero(np.rint(amount*32)==i)
            if len(where):grp.add(where.tolist(),i/32,'REPLACE')
    bind(hair,rig)
    wind(hair,w,'hair');wind(obj(label+' · 鹤氅'),w,'robe')
for m in ('玄青绫','孔蓝织锦','霜绢','灰狐','枣罗'):
    setrough(m,.55,.87)
    b=principled(m);b.inputs['Specular IOR Level'].default_value=.242;b.inputs['Sheen Weight'].default_value=.19
# Sculpt the surface that the actors actually stand on. Snow lip follows the local grade.
col('77  雪径 • 并行履痕')
snow=obj('压陷的足迹')
mat('冰屑 • 灰蓝',(.479,.571,.638),.73,scale=.036,bump=.0017,weather=.72)
ground=xyz(snow)
T=np.array(snow.matrix_world)
world=ground@T[:3,:3].T+T[:3,3]
for x,y,height in [(-.63,-5,.034),(.66,-4.42,.012)]:
    for j in range(8):
        zz=1 if j%2 else -1
        xx=x+(.143*zz if j<2 else .12*zz+.041*sin(j))
        yy=y+.039 if j<2 else y-.484*(j-1)
        dx,dy=world[:,0]-xx,world[:,1]-yy
        d2=(dx/.074)**2+(dy/.169)**2
        factor=np.exp(-.12*d2)
        if j<2:
            world[:,2]=world[:,2]*(1-factor)+(height-.012)*factor
        else:world[:,2]-=.034*np.exp(-d2)
        world[:,2]+=.014*np.exp(-((np.sqrt(d2)-1.26)/.489)**2)
update(snow,(world-T[:3,3])@np.linalg.inv(T[:3,:3]).T)
bpy.context.view_layer.update()
terrain=BVHTree.FromObject(snow,bpy.context.evaluated_depsgraph_get())
for x,y in [(-.63,-5),(.66,-4.42)]:
    for j in range(315):
        xx=x+(.14 if j%2 else -.14)+u(-.108,.108);yy=y-.484*(j%7)+u(-.184,.159)
        p=terrain.ray_cast(snow.matrix_world.inverted()@V((xx,yy,2.)),(0,0,-1),4.)[0]
        if p:ball(snow.matrix_world@p,(u(.003,.015),u(.006,.023),u(.002,.01)),'冰屑 • 灰蓝',6)
flush('碎雪 • 鞋跟',True)
# Independent timing, garment colours, body heights and face direction for the congregation.
col('78  听钟 • 旅人')
for i,(source,x,y,yaw,size,delay,dye)in enumerate([
    (2,-8,109,.079,1.033,19,'枣罗'),(1,-7.01,109.48,-.2,.929,-39,'灰狐'),
    (3,4,119,.41,1.058,66,'孔蓝织锦'),(2,4.872,118.63,-.122,.984,87,'玄青绫'),
    (1,8,125,.278,.97,71,'土布'),(3,-16,111,.5,1.01,39,'霜绢'),
    (2,-16.841,111.51,.268,1.098,-83,'玄青绫'),(1,11.,119,.216,.95,-74,'枣罗')]):
    ref=obj('禮佛 • '+str(source));o=link(ref.copy());o.name='听钟 • %02d'%(i+1)
    o.data=ref.data.copy();K=o.data.shape_keys
    a=K.animation_data.action=K.animation_data.action.copy()
    for ly in a.layers:
        for st in ly.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.co.x+=delay
                    fc.update()
    for m in ['紺青','赭衲','緋衣']:assign(o,m,dye)
    prev=[(-1.45,116.64,17.947),(2.37,122.96,17.952),(-2.27,133.2,17.947)][source-1]
    o.matrix_world=Matrix.Translation((x,y,17.938))@Matrix.Rotation(yaw,4,'Z')@Matrix.Scale(size,4)@Matrix.Translation(-V(prev))
framecamera('01   雪路初见',1,120,(-1.27,-10.27,1.053),(.959,-6.901,1.91),(-.216,-4.127,1.477),(-.618,7.09,7.24),25.3,5.47,3.12,5.6)
framecamera('04   苍龙照壁',361,168,(-22.87,102.701,18.901),(-16.082,107.24,20.658),(-23.43,136,27.77),(-28.6,147.8,47.),19.8,6.48,33.,8.)
framecamera('03   一炷香',265,96,(.881,32.287,12.106),(1.885,33.01,12.366),(1.57,35.772,12.235),(1.456,35.884,12.436),52,3.577,2.882,3.2)
