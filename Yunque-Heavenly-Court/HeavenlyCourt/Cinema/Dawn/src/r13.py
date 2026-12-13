# 1. Join the four post lines at half height. Twin rails, outer pins and lateral struts.
from mathutils.bvhtree import BVHTree
R.seed(130171)
col('66  穿梁 • 抱柱、擎檐和吊结')
elm='榆木 • 残朱';band='熟铁 • 烧蓝';sap='榆木 • 端面'
joints=[]
for x,z,basez in [(-20.41,24.08,19.79),(-8.94,29.69,19.79),(-20.41,35.3,24.08),(-8.94,40.91,29.69)]:
    if z-basez<6:continue
    mid=(z+basez)/2-.12
    for sign in (-1,1):
        y=24.56+sign*1.48
        box((x,y,mid),(3.49,.395,.413),elm)
        box((x,y,mid+.255),(3.27,.442,.119),'青绿')
        box((x,y,mid-.32),(3.02,.315,.19),dark)
        for j in range(-3,4):
            box((x+.252*j,y,mid-.238),(.138,.35,.156),elm)
        for d in (-1,1):
            xx=x+d*1.16
            beam((xx,y,mid-1.63),(x-.155*d,y,mid-.128),.231,.273,'梁')
            beam((xx,y,mid+1.76),(x-.117*d,y,mid+.16),.201,.207,elm)
            box((xx+d*.444,y,mid),(.085,.44,.671),band)
            box((xx+d*.561,y,mid),(.109,.369,.359),sap)
            box((xx,y+sign*.395,mid),(.401,.125,.64),band)
            for h in (-.19,.19):
                tube((xx,y+.43*sign,mid+h),(xx,y+.506*sign,mid+h),.061,old,12,.039)
            for dz in (-.821,.467):
                tube((xx,y,mid+dz),(xx,y,mid+dz+.109),.381,band,18)
            if sign>0:
                beam((xx,y,mid-.52),(xx,32.11,mid-.52),.33,.408,elm)
                beam((xx,y,mid-.52),(xx,31.92,mid-3.626),.284,.368,'梁')
                box((xx,31.9,mid-.521),(.76,.98,.64),stone)
            else:joints.append((xx,y-.472,mid-.176))
        box((x+sign*1.16,24.56,mid-.462),(.382,4.126,.452),elm)
flush('栈阁 • 三层腰枋、穿销和后拉',False,.016)
# 2. Cloth attached to the through-pins, bending progressively away from each fixed knot.
mat('褪绸 • 绛红',(.297,.012,.004),.784,scale=.156,bump=.0025,weather=.78)
for j,seat in enumerate(joints):
    x,y,h=seat
    ring((x,y,h),.133,.024,verd,22,'y')
    ball((x,y,h-.144),(.081,.094,.076),'褪绸 • 绛红')
    flush('系环 • 祈年',True)
    length=u(.55,1.34)
    def flutter(phase):
        stream=[]
        for strand in (0,1):
            for it in range(25):
                t=it/24
                amp=sin(phase+3.78*t+j)+.58*sin(phase*2-6.1*t)
                turn=.58*sin(phase+2*t)+.23*cos(phase*3+5*t)
                for side in (-1,0,1):
                    s=side*(.056-.013*strand)
                    stream.append((x+cos(turn)*s+t*(.19+.16*amp+.28*strand),
                       y-.008*side**2+s*sin(turn)-t*(.328+.116*amp-.111*strand),
                       h-.13-length*t*(1-.189*strand)+.031*t*amp))
        return stream
    v=flutter(0)
    for i in range(2):add(v[i*75:i*75+75],strip(3,25),'褪绸 • 绛红')
    o=flush('祈带 • 木栈 %d'%j,True)
    o.shape_key_add(name='系紧',from_mix=False)
    for k in range(12):
        b=o.shape_key_add(name='北风 %02d'%k,from_mix=False)
        b.data.foreach_set('co',np.array(flutter(k*tau/12),'f').ravel())
        step=(4+j%3)
        for f in range((k-12)*step,330,12*step):
            for offset in (-step,0,step):
                b.value=float(offset==0);b.keyframe_insert('value',frame=f+offset)
# 3. Re-sample the glazed hip roofs and let snow recede into the tile courses.
col('67  檐溜 • 残雪、化水和冰棱')
o=obj('雪被 • 风剥瓦槽')
bm=bmesh.new();bm.from_mesh(o.data)
remove=[v for v in bm.verts if abs(v.co.x)<11.22 and 25.5<v.co.y<38.53 and 27.96<v.co.z<43.1]
bmesh.ops.delete(bm,geom=remove,context='VERTS')
bm.to_mesh(o.data);bm.free();o.data.update()
mat('檐冰 • 铅青',(.454,.604,.731),.146,bump=.0012,scale=.071)
ice=principled('檐冰 • 铅青')
ice.inputs['Transmission Weight'].default_value=.72
ice.inputs['IOR'].default_value=1.31
setrough('孔雀釉',.164,.377)
roofs=[o for o in group(19).objects if o.name.startswith('翼角与檐铃')]
assert len(roofs)==3
for j,o in enumerate(roofs):
    q=xyz(o);g=o.data;ix=g.materials.find('孔雀釉')
    faces=[list(p.vertices) for p in g.polygons if p.material_index==ix and len(p.vertices)==4 and p.area>.008 and abs(p.normal.z)>.47]
    tiles=BVHTree.FromPolygons(q,faces)
    v=q[np.unique(np.array(faces).flatten())]
    x0,y0,z0=v.min(0);x1,y1,z1=v.max(0)
    xx=np.linspace(x0+.017,x1-.017,int((x1-x0)/.058))
    yy=np.linspace(y0+.005,y1-.005,int((y1-y0)/.058))
    idx={};pts=[];skin=[];lip=[]
    for a,y in enumerate(yy):
        for b,x in enumerate(xx):
            loc,normal,fi,dist=tiles.ray_cast((x,y,46),(0,0,-1),21)
            if loc is None:continue
            z=loc.z; d=min(y-y0,y1-y,x-x0,x1-x)
            h=.152*fnoise(.614*x,1.08*y,z)+.066*fnoise(2.65*x,3.91*y,z)+.025*fnoise(9*x,8.13*y,z)
            # Scouring at the outer drip edge, drifting near the returns.
            h+=.024*sin(1.23*x+.65*z)+.041*cos(.611*x+1.08*y)-.032+.024*sin(14.2*x+.278*y)
            h+=.027*exp(-((d-.27)/.28)**2)-.057*exp(-d/.103)
            if h<-.077:continue
            idx[a,b]=len(pts)
            pts.append((x,y,z+max(-.053,h)))
            if (a-1,b-1) in idx and (a,b-1) in idx and (a-1,b) in idx:
                face=[idx[a-1,b-1],idx[a-1,b],idx[a,b],idx[a,b-1]]
                if max(pts[i][2]for i in face)-min(pts[i][2]for i in face)<.32:skin.append(face)
            if not a and h>-.042 and u(0,1)<.45:lip.append((x,y,z))
    add(pts,skin,'薄雪 • 迎风')
    ob=flush('吹雪 • 檐下回流 %d'%j,True)
    mod=ob.modifiers.new('瓦槽内缘','SOLIDIFY');mod.thickness=.168;mod.offset=-1
    for x,y,z in lip:
        size=u(.15,.45)*(.9+.43*sin(2.89*x))
        for k in range(R.randint(1,4)):
            xx=x+u(-.051,.051);r=u(.011,.031)
            zz=z-.113
            lathe((xx,y-.044,zz),[(-size*u(.47,1.31),.002),(-.088,.69*r),(-.021,r),(.078,1.43*r)],'檐冰 • 铅青',8)
    flush('檐冰 • 滴水 %d'%j,True)
    print('TILE SKIN',o.name,len(skin),len(lip))
# 4. Preserve animated wick roots and use a continuous radiance profile across the seams.
fire=obj('烛焰 • 十二芯')
q=xyz(fire).reshape(12,504,3)
m='烛焰 • 焰衣'
mat(m,(1,.37,.048),bump=0)
tree=materials[m].node_tree;tree.nodes.clear();n,w=shader(tree)
H=fire.data.attributes.new('FlameHeat','FLOAT','POINT')
t=(q[:,:,2]-q[:,:,2].min(1,keepdims=True))/np.ptp(q[:,:,2],axis=1,keepdims=True)
H.data.foreach_set('value',t.ravel())
I=fire.data.attributes.new('WickPower','FLOAT','POINT')
power=[1.24,.823,.367,.684,1.12,.763,.824,.95,.89,1.12,.78,.92]
I.data.foreach_set('value',np.repeat(np.array(power,'f'),504))
h=n('ShaderNodeAttribute',-750,300,attribute_name='FlameHeat').outputs['Fac']
v=n('ShaderNodeAttribute',-750,-85,attribute_name='WickPower').outputs['Fac']
def colorprofile(stops,x):
    r=n('ShaderNodeValToRGB',-472,x)
    ramp(r,stops);return w(h,r)
tone=colorprofile([(0,(.008,.022,.24)),(.108,(.019,.121,.55)),(.18,(.47,.115,.027)),(.301,(1,.359,.088)),(.49,(1,.609,.19)),(.741,(1,.207,.023)),(1,(.59,.061,.007))],390)
fall=colorprofile([(t,(a,a,a))for t,a in [(0,.008),(.137,.073),(.284,.454),(.417,1),(.633,.536),(.884,.086),(1,.003)]],-51)
gain=n('ShaderNodeMath',-118,-160,operation='MULTIPLY');w(v,gain);w(19.,gain,1)
amp=n('ShaderNodeMath',116,-51,operation='MULTIPLY');w(fall,amp);w(gain.outputs[0],amp,1)
rad=n('ShaderNodeEmission',297,263);w(tone,rad);w(amp.outputs[0],rad,1)
w(rad.outputs[0],n('ShaderNodeOutputMaterial',581,255))
fire.data.materials.clear();fire.data.materials.append(materials[m])
fire.data.polygons.foreach_set('material_index',np.zeros(len(fire.data.polygons),'i'))
for k,block in enumerate(fire.data.shape_keys.key_blocks):
    p=np.empty_like(q);block.data.foreach_get('co',p.ravel())
    for j,coords in enumerate(p):
        z=coords[:,2].min();coords[:,2]=z+(coords[:,2]-z)*[1.22,.948,.84,1.03][j%4]
        coords[:,0]+=(.0047*sin(2.31*j+.49*k)+.0032*cos(1.7*k))*t[j]**2
    block.data.foreach_set('co',p.ravel())
for j,o in enumerate(sorted([o for o in group(14).objects if o.name.startswith('烛光')],key=lambda o:o.name)):
    for k in curve(o.data,'energy',0).keyframe_points:
        k.co[1]*=.76*power[j]
    o.data.shadow_soft_size=.033
    o.data.color=(1,.236+.057*power[j],.049+.015*power[j])
light('天窗 • 灰铜反照',(1.21,36.94,14.25),34,(.45,.695,1),2.78,(1.58,35.12,11.78),'AREA')
