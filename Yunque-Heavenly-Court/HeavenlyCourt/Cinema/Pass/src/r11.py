# 1. Seat the courtyard snow on real geometry and replace the detached white borders.
from mathutils.bvhtree import BVHTree
R.seed(71039)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
ground=[BVHTree.FromObject(obj(k),dg)for k in ('前庭残雪','山体驳岸与莲台')]
snow=obj('前庭 • 檐滴');p=xyz(snow).reshape(-1,40,3)
for flake in p:
    x,y,z=flake[0]
    if y<37.65:flake[:,1]+=1.85;y+=1.85
    hit=[g.ray_cast((x,y,11.5),(0,0,-1),2)[0]for g in ground]
    h=max(a.z for a in hit if a is not None)
    flake[:,2]=h-.022+(flake[:,2]-z)*u(.42,.861)
    flake[:,0]=x+(flake[:,0]-x)*u(.42,1.16)
update(snow,p.reshape(-1,3))
drop(obj('屋面 • 沿'))
col('65  雪水 • 风蚀瓦垄和滴水')
mat('薄雪 • 迎风',(.562,.659,.741),.78,scale=.152,bump=.006,weather=.52)
grain('薄雪 • 迎风','snow_02',(.75,.85,.81),.51)
grain('孔雀釉','slate_floor_02',(.412,.531,.47),.47)
grain('墨瓦','slate_floor_02',(.32,.57,.431),.48)
# Build a connected layer on the actual hip panels. Under the wind scour the
# upper layer intersects the tiles and leaves exposed channels between drifts.
roofs=0
for c in sc.collection.children:
    if c.name[:2] not in ('04','05','06','07','08','19','20'):continue
    for o in c.objects:
        if not o.name.startswith(('筒瓦','翼角与檐铃')):continue
        oldroof=o.name.startswith('筒瓦')
        g=o.data;q=xyz(o)
        mats=[m.name for m in g.materials]
        sel='墨瓦' if oldroof else '孔雀釉'
        faces=[list(t.vertices) for t in g.polygons if mats[t.material_index]==sel and t.area>.042 and abs(t.normal.z)>.48 and len(t.vertices)==4]
        if len(faces)<100:continue
        # On early roofs the snow skin is 114 mm above the original surface.
        # The later roofs used short snow boxes. Replace the two systems together.
        bm=bmesh.new();bm.from_mesh(g)
        obsolete=[v for v in bm.verts if v.link_faces and all(mats[f.material_index]=='雪' for f in v.link_faces)]
        bmesh.ops.delete(bm,geom=obsolete,context='VERTS');bm.to_mesh(g);bm.free();g.update()
        idx,inv=np.unique(np.array(faces,dtype='i').ravel(),return_inverse=True)
        pts=q[idx].copy();ff=inv.reshape(-1,4)
        x,y,z=pts.T
        h=np.array([fnoise(px*.411,py*.51,pz*.1)for px,py,pz in pts])
        lift=.048+.084*np.sin(x*1.43-y*.825)+.145*h+.026*np.cos(5.31*x+y*4.01)
        pts[:,2]+=np.clip(lift,-.14,.24)
        norm=np.cross(pts[ff[:,1]]-pts[ff[:,0]],pts[ff[:,2]]-pts[ff[:,0]])[:,2]
        ff[norm<0]=ff[norm<0,::-1]
        add(pts.tolist(),ff.tolist(),'薄雪 • 迎风')
        roofs+=1
blanket=flush('雪被 • 风剥瓦槽',True)
mod=blanket.modifiers.new('内扣至瓦面','SOLIDIFY')
mod.thickness=.257;mod.offset=-1;mod.use_even_offset=False
print('ROOFS',roofs,flush=True)
# 2. Vary light output and place a real source at the silk shell. Add turned hoops.
o=obj('外栈');q=xyz(o);g=o.data
ix=g.materials.find('灯笼')
li=np.unique([v for f in g.polygons if f.material_index==ix for v in f.vertices])
a=g.attributes['Light through paper']
assert len(li)==9*90,len(li)
lanterns=[ob for ob in group(49).objects if ob.type=='LIGHT']
for i,ids in enumerate(li.reshape(9,-1)):
    x,y,z=q[ids].mean(0)
    j=[.18,.59,.033,.86,.12,.51,.048,.349,.75][i]
    for v in ids:a.data[v].value*=j
    bulb=min(lanterns,key=lambda lamp:(lamp.location-V((x,y,z))).length)
    bulb.data.energy=1.3+74*j
    bulb.data.color=(1,.266+.11*j,.053)
    bulb.data.shadow_soft_size=.144
    for dz,rad in [(-.36,.123),(.366,.132)]:
        tube((x,y,z+dz-.035),(x,y,z+dz+.035),rad,band,16)
    for ca,sa in trig(10):
        cord([V((x+ca*r,y+sa*r,z+zz))for zz,r in [(-.362,.129),(-.216,.25),(.011,.299),(.212,.244),(.37,.115)]],.0065,'竹',5)
    # A separate shade casts a pool of amber light onto the lower rail.
    if j>.24:
        light('木栏 • 纸灯反照',(x,y+.124,z-.292),21*j,(1,.294,.067),.176)
flush('灯笼 • 篾筋与箍',True)
def age(m,s,wet,raw):
    tree=materials[m].node_tree;b=principled(m);n,w=shader(tree)
    pos=n('ShaderNodeNewGeometry',-1560,-4360)
    vec=n('ShaderNodeVectorMath',-1310,-4390,operation='MULTIPLY')
    w(pos.outputs['Position'],vec);w(s,vec,1)
    t=n('ShaderNodeTexNoise',-1150,-4725)
    w(vec.outputs[0],t);w(3.6,t,'Scale');w(6.,t,'Detail');w(.67,t,'Roughness')
    mask=n('ShaderNodeMapRange',-830,-4462)
    for i,v in enumerate([t.outputs[0],.487,.596,0.,.925]):w(v,mask,i)
    colmix=n('ShaderNodeMixRGB',-457,-4198)
    w(mask.outputs[0],colmix)
    slot=b.inputs['Base Color']
    w(slot.links[0].from_socket if slot.is_linked else tuple(slot.default_value),colmix,1)
    w((*raw,1),colmix,2);w(colmix.outputs[0],b,'Base Color')
    r=n('ShaderNodeMapRange',-664,-4456)
    for i,v in enumerate([t.outputs[0],.379,.624,wet,.815]):w(v,r,i)
    w(r.outputs[0],b,'Roughness')
age('崖阴 • 赤木',(1.63,1.55,.281),.368,(.039,.022,.013))
age(elm,(.32,1.23,1.31),.416,(.052,.024,.011))
# Hold both endpoints, raise the aiming point to retain the upper ridge.
setcam('02   入云栈',121,144,(1.02,-1.68,16.97),(-7.46,16.37,39.19),(-12.6,29,27.84),(-21.61,34.61,51.13))
obj('02   入云栈').data.lens=15.8
# 3. Independent bows. Curved rotation around each waist, with delayed neck flexion.
def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3-2*t)
for j,(x,y,k,yaw,kneel,depth,actions) in enumerate([
    (-1.45,116.64,1.06,-.045,False,.901,[(381,413,449,511),(553,596,635,704)]),
    (2.37,122.96,1.,.13,True,.633,[(425,475,522,559),(618,666,685,752)]),
    (-2.27,133.2,.99,-.162,False,.51,[(347,390,407,451),(472,515,535,581),(641,694,735,780)])]):
    o=obj('禮佛 • '+str(j+1))
    vv=xyz(o)
    pivot=np.array([x,y,17.948+k*(.465 if kneel else .894)])
    rot=np.array(Matrix.Rotation(yaw,3,'Z'))
    local=(vv-pivot)@rot
    a,b,c=local.T
    share=smooth((c+.247)/.346)
    o.shape_key_add(name='合掌',from_mix=False)
    for m in range(1,7):
        bend=depth*(m/6)*share
        fwd=b*np.cos(bend)+c*np.sin(bend)
        high=c*np.cos(bend)-b*np.sin(bend)
        v=np.column_stack((a+.024*np.sin(2.71*c)*bend,fwd-.072*bend,high-.038*bend))
        # A softer bend at the nape. Foot and cushion vertices remain fixed.
        neck=smooth((c-.536)/.118)*.18*(m/6)
        v[:,1]+=neck*np.maximum(0,c-.53);v[:,2]-=neck*(b+.061)
        shifted=np.asarray(v@rot.T+pivot,'f')
        shifted[c<-.247]=vv[c<-.247]
        key=o.shape_key_add(name='礼身 %d'%m,from_mix=False)
        key.data.foreach_set('co',shifted.ravel())
        for f in range(358,724,2):
            env=max(float(smooth((f-f0)/(f1-f0))*(1-smooth((f-f2)/(f3-f2))))for f0,f1,f2,f3 in actions)
            key.value=max(0.,1.-abs(6*env-m));key.keyframe_insert('value',frame=f)
    for layer0 in o.data.shape_keys.animation_data.action.layers:
        for st in layer0.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for pt in fc.keyframe_points:pt.interpolation='LINEAR'
    o['note']='礼佛 • 腰部前倾、俯首与起身，跪垫或鞋底静止'
# 4. Tie the six corners of each bronze canopy together and carry the bowl on masonry.
col('61  风炉 • 束柱、雀替与六角井梁')
for i,(x,y,h,rad)in enumerate([(-30.76,126.82,6.83,4.45),(29.,133.,9.42,5.1),(-24.76,150.5,4.8,3.79),(20.52,147.68,5.9,4.)]):
    k=rad/4.45
    pos=V((x,y,17.94))
    lathe(pos,[(0,0),(.003,rad*.774),(.23,rad*.774),(.36,rad*.69),(.414,rad*.69),(.414,0)],slate,36)
    lathe(pos,[(.414,rad*.39),(.47,rad*.4),(.74,rad*.34),(h*.21,rad*.26),(h*.309,rad*.46)],stone,18)
    points=[pos+V((rad*.61*co,rad*.61*si,0))for co,si in trig(6)]
    for j,pt in enumerate(points):
        tube(pt,pt+V((0,0,h)),.321*k,'千年朱',24,.249*k)
        lathe(pt,[(.24,.557*k),(.64,.557*k),(.82,.419*k),(1.21,.381*k)],slate,18)
        for off in (1.24,h-1.474,h-1.295):
            tube(pt+V((0,0,off)),pt+V((0,0,off+.091)),.338*k,verd,24)
        for n in range(4):
            box(pt+V((0,0,h-1.03+n*.269)),(.58+.26*n,.61+.257*n,.248),[elm,lapis,elm,verd][n],j*pi/3)
        q=points[(j+1)%6]
        beam(pt+V((0,0,h-.399)),q+V((0,0,h-.399)),.411,.53,elm)
        for other in [points[j-1],q]:
            beam(pt+V((0,0,h-1.89)),pt.lerp(other,.463)+V((0,0,h-.544)),.237,.281,elm)
flush('香亭 • 六角座、联枋和托斗',False,.025)
# 5. Separate bronze, rain-marked tiles and hammered gilt visually.
age('沉水青铜',(.391,.473,.191),.239,(.021,.082,.072))
age('泥金',(.891,.682,.518),.276,(.175,.061,.016))
age('缂金',(.812,.936,.487),.231,(.061,.078,.031))
age('螭紋青銅',(.342,.361,.11),.262,(.051,.109,.094))
obj('上院 · 云海反照').data.energy=18200
obj('壁间光').data.energy=5650
