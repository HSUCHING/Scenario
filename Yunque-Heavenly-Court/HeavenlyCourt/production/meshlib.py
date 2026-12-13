# Geometric primitives from R4. Loaded by court.py.
def col(name):
    global C
    C=bpy.data.collections.new(name);sc.collection.children.link(C)
def link(obj):C.objects.link(obj);return obj
def mesh(name,verts,faces,mats,ids=None,smooth=False,bevel=0):
    ge=bpy.data.meshes.new(name);ge.from_pydata(verts,[],faces)
    for m in mats:ge.materials.append(materials[m])
    if ids:ge.polygons.foreach_set('material_index',np.array(ids,dtype='i'))
    if smooth:ge.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    if shading:
        attr=ge.attributes.new('Light through paper','FLOAT','POINT')
        for idx,val in shading:attr.data[idx].value=val
        shading.clear()
    ge.update()
    o=link(bpy.data.objects.new(name,ge))
    if bevel:
        mod=o.modifiers.new('磨圆的边 • radius','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.harden_normals=True
    return o
vs=[];fs=[];mi=[];ma=[];shading=[]
def flush(name,sm=False,b=0):
    if not vs:return
    o=mesh(name,vs,fs,ma,mi,sm,b);vs.clear();fs.clear();mi.clear();ma.clear()
    return o
def add(v,f,m):
    a=len(vs);vs.extend(v)
    if m=='灯笼':
        zmin=min(p[2]for p in v);zmax=max(p[2]for p in v)
        atten=.86+.37*math.sin(7*v[0][0]+v[0][1])
        for i,p in enumerate(v):
            z=(p[2]-zmin)/(zmax-zmin)
            shading.append((a+i,atten*(.093+1.36*sin(pi*z)**1.64)*(.92+.08*sin(i*1.4))))

    if m not in ma:ma.append(m)
    k=ma.index(m);fs.extend([tuple(x+a for x in q) for q in f]);mi.extend([k]*len(f))
def box(p,size,m,rot=0):
    x,y,z=p; dx,dy,dz=[w*.5 for w in size]; c=cos(rot);s=sin(rot)
    add([(x+c*i-s*j,y+s*i+c*j,z+k) for k in (-dz,dz) for i,j in [(-dx,-dy),(dx,-dy),(dx,dy),(-dx,dy)]],
      [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def beam(a,b,w,h,m):
    A=V(a);B=V(b);t=(B-A).normalized();r=t.cross(V((0,0,1))).normalized()*w*.5
    if r.length<1e-7:r=V((w*.5,0,0))
    q=t.cross(r).normalized()*(h*.5)
    add([tuple(p+i*r+j*q)for p in [A,B] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def strip(n,k,wrap=False):
    return [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n if wrap else n-1)]
rings={}
def trig(n):
    if n not in rings:rings[n]=[(cos(tau*j/n),sin(tau*j/n)) for j in range(n)]
    return rings[n]
def tube(a,b,r,m,n=8,r2=None,cap=True):
    x,y,z=a;dx,dy,dz=b[0]-x,b[1]-y,b[2]-z
    if dx==dy==0:i,j,k=1,0,0;l,q,h=0,1 if dz>=0 else -1,0
    else:
        d=sqrt(dx*dx+dy*dy);e=sqrt(d*d+dz*dz)
        i,j,k=dy/d,-dx/d,0;l,q,h=dz*dx/d/e,dz*dy/d/e,-d/e
    if r2 is None:r2=r
    v=[(X+rad*(i*c+l*s),Y+rad*(j*c+q*s),Z+rad*(k*c+h*s)) for (X,Y,Z),rad in [(a,r),(b,r2)] for c,s in trig(n)]
    f=strip(n,2,True)
    if cap:f.extend([tuple(reversed(range(n))),tuple(range(n,n+n))])
    add(v,f,m)
def lathe(p,prof,m,n=24,sx=1,sy=1):
    x,y,z=p
    add([(x+r*c*sx,y+r*s*sy,z+h) for h,r in prof for c,s in trig(n)],strip(n,len(prof),True),m)
def ball(p,scale,m,n=10):
    a,b,c=scale
    lathe(p,[(c*sin(pi*(j/(n//2)-.5)),cos(pi*(j/(n//2)-.5))) for j in range(n//2+1)],m,n,a,b)
def path(points,r,m,n=8):
    for a,b in zip(points,points[1:]):tube(a,b,r,m,n,cap=False)
def light(name,p,power,color=(1,.32,.08),radius=.24,target=None,kind='POINT'):
    d=bpy.data.lights.new(name,kind);d.color=color;d.energy=power
    o=link(bpy.data.objects.new(name,d));o.location=p
    if kind=='SUN':d.angle=radius
    elif kind=='AREA':d.shape='DISK';d.size=radius
    else:d.shadow_soft_size=radius
    if target:o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    return o
def shader(tree):
    def node(typ,x,y,**props):
        n=tree.nodes.new(typ);n.location=(x,y)
        for k,v in props.items():setattr(n,k,v)
        return n
    def wire(val,n,socket=0):
        if hasattr(val,'node'):tree.links.new(val,n.inputs[socket])
        else:n.inputs[socket].default_value=val
        return n.outputs[0] if n.outputs else None
    return node,wire
def ramp(n,stops):
    cr=n.color_ramp
    for k,(t,c) in enumerate(stops):
        el=cr.elements[k] if k<2 else cr.elements.new(t);el.position=t;el.color=(*c,1)
    return n
def mat(m,base,rough=.6,metal=0,texture=None,scale=1,bump=.02,glow=0,coord=(1,1,1),weather=.5):
    a=materials[m]=bpy.data.materials.new(m);a.use_nodes=True
    tree=a.node_tree;node,wire=shader(tree);tree.nodes.clear()
    bs=node('ShaderNodeBsdfPrincipled',620,250);out=node('ShaderNodeOutputMaterial',950,240);wire(bs.outputs[0],out)
    a.diffuse_color=(*[min(1,k) for k in base],1)
    wire(rough,bs,'Roughness');wire(metal,bs,'Metallic')
    if glow:wire((*base,1),bs,'Emission Color');wire(glow,bs,'Emission Strength')
    if bump==0:wire((*base,1),bs,'Base Color');return
    geo=node('ShaderNodeNewGeometry',-1310,380)
    vec=node('ShaderNodeVectorMath',-1100,310,operation='MULTIPLY')
    wire(geo.outputs['Position'],vec);p=wire(tuple(t/scale for t in coord),vec,1)
    no=node('ShaderNodeTexNoise',-870,570);wire(p,no);wire(2.75,no,'Scale');wire(6.,no,'Detail');wire(.68,no,'Roughness')
    noise=no.outputs[0]
    var=node('ShaderNodeValToRGB',-590,620)
    ramp(var,[(.22,tuple(b*(1-weather*.93)for b in base)),(.7,tuple(b*(1+weather*.63)for b in base))])
    rgb=wire(noise,var)
    height=noise
    if texture:
        def tex(k,y):
            ti=node('ShaderNodeTexImage',-820,y,projection='BOX',projection_blend=.23)
            ti.image=bpy.data.images.load(root+'/assets/'+texture+'-'+k+'.jpg',check_existing=True)
            if k!='Diffuse':ti.image.colorspace_settings.name='Non-Color'
            return wire(p,ti)
        mix=node('ShaderNodeMixRGB',-215,550,blend_type='MULTIPLY');wire(1.,mix);wire(rgb,mix,1);rgb=wire(tex('Diffuse',200),mix,2)
        height=tex('Displacement',-80)
        mult=node('ShaderNodeMath',-164,-340,operation='MULTIPLY_ADD');wire(tex('Rough',-390),mult);wire(rough*.78,mult,1);wire(.33*rough,mult,2);wire(mult.outputs[0],bs,'Roughness')
    if m in ('岩层','古铜','朱漆','鎏金'):
        if m=='岩层':
            sep=node('ShaderNodeSeparateXYZ',-460,930);wire(geo.outputs['Normal'],sep)
            nd=node('ShaderNodeMath',-280,890,operation='MULTIPLY_ADD');wire(noise,nd,0);wire(1.49,nd,1);wire(sep.outputs[2],nd,2)
            mask=node('ShaderNodeMapRange',0,920);wire(1.392,mask,1);wire(1.724,mask,2);fac=wire(nd.outputs[0],mask);end=(.59,.72,.87,1)
        else:
            mask=node('ShaderNodeMapRange',-75,800);wire(.57 if m=='朱漆' else .512,mask,1);wire(.64,mask,2);fac=wire(noise,mask)
            end={'古铜':(.013,.058,.041,1),'朱漆':(.054,.022,.011,1),'鎏金':(.064,.084,.062,1)}[m]
        mix=node('ShaderNodeMixRGB',280,520);wire(fac,mix,0);wire(rgb,mix,1);rgb=wire(end,mix,2)
    wire(rgb,bs,'Base Color')
    bu=node('ShaderNodeBump',313,-80);wire(.65,bu,'Strength');wire(bump,bu,'Distance');wire(height,bu,'Height');wire(bu.outputs[0],bs,'Normal')
    if m in ('灯笼','窗纸'):
        ink=node('ShaderNodeTexNoise',-341,-816)
        wire(geo.outputs['Position'],ink);wire(21. if m=='灯笼' else 2.75,ink,'Scale');wire(5.,ink,'Detail')
        pigment=node('ShaderNodeValToRGB',-60,-778)
        ramp(pigment,[(.21,(.22,.029,.003)),(.54,(.81,.198,.044)),(.83,(1.,.54,.191))])
        wire(ink.outputs[0],pigment)
        wire(pigment.outputs[0],bs,'Emission Color')
        if m=='灯笼':
            fl=node('ShaderNodeAttribute',-35,-1010,attribute_name='Light through paper')
            intensity=node('ShaderNodeMath',242,-870,operation='MULTIPLY')
            wire(fl.outputs['Fac'],intensity);wire(3.57,intensity,1)
            wire(intensity.outputs[0],bs,'Emission Strength')
            lp=node('ShaderNodeLightPath',574,830)
            tx=node('ShaderNodeBsdfTransparent',884,538);wire((.87,.64,.37,1),tx,0)
            comb=node('ShaderNodeMixShader',1193,381)
            wire(lp.outputs['Is Shadow Ray'],comb);wire(bs.outputs[0],comb,1);wire(tx.outputs[0],comb,2)
            out.location=(1411,242);wire(comb.outputs[0],out)
    if m=='伞纸':wire(.16,bs,'Transmission Weight');wire(.2,bs,'Subsurface Weight')
    if m=='烛蜡':wire(.39,bs,'Subsurface Weight');wire(.022,bs,'Subsurface Scale')
def volume(m,density,color,anis=.1):
    a=materials[m]=bpy.data.materials.new(m);a.use_nodes=True;tree=a.node_tree;tree.nodes.clear();node,wire=shader(tree)
    vol=node('ShaderNodeVolumeScatter',300,0);wire((*color,1),vol);wire(density,vol,1);wire(anis,vol,2)
    wire(vol.outputs[0],node('ShaderNodeOutputMaterial',575,0),1)
    return node,wire,vol
def fnoise(x,y,z=0):
    return N.fractal(V((x,y,z)),.88,2.13,5,noise_basis='PERLIN_NEW')
def rail(a,b,num,scl=1):
    a,b=V(a),V(b);delta=(b-a)/num;H=V((0,0,scl))
    for j in range(num+1):
        p=a+delta*j
        for z,w,h,m in [(0,.36,.25,'青石'),(.2,.226,.84,'青石'),(.925,.297,.083,'青石'),(1.016,.266,.058,'霜')]:
            box(p+H*(z+h*.5),(w*scl,w*scl,h*scl),m)
        lathe(p,[(1.06,.08),(1.1,.135),(1.17,.107),(1.3,.026),(1.32,.001)],'青石',10)
        ball(p+H*1.26,(.093,.095,.074),'霜',8)
        if j==num:break
        for z,w,h,m in [(.21,.19,.18,'青石'),(.83,.17,.125,'青石'),(.91,.183,.061,'霜')]:
            beam(p+H*z,p+delta+H*z,w*scl,h*scl,m)
        for q in [.19,.5,.81]:
            btm=p+delta*q+H*.28
            tube(btm,btm+H*.53,.061*scl,'青石',8)
            ball(btm+H*.25,(.088,.088,.115),'青石',8)
