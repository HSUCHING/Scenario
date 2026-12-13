"""Riviera driver. Fit in millimetres relative to the centre between the eyes."""
import numpy as np

SHA='6eb71bde12293cbcbc1c9783efe631997e0f00ccd2359493edacb70942b96b32'

def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def sculpt(points,layer):
    x,y,z=points.T
    s=np.sign(x)
    u=abs(x)
    if layer=='Crown':
        # Bury the former comb edge beneath the newly swept part. This
        # affects only the upper front scalp. The tie and tail stay fixed.
        near=smooth((y-42)/39)*smooth((z-19)/24)
        z+=near*(10*smooth((81-z)/19)-6*smooth((z-70)/20))
        y-=near*(7+smooth((z-58)/18)*9)
        x-=s*near*smooth((u-24)/23)*4
        return
    if layer in ('Sclera','Reference','Catchlight'):
        # Preserve the existing 4 mm blink retraction of the whole globe.
        x-=s*.16
        if layer=='Reference':
            local=x-s*27.74
            dz=z-.13
            y+=np.sqrt(14.15**2-(.978*local-.4*s)**2-(.978*dz)**2)-np.sqrt(14.15**2-local**2-dz**2)+.09
            x-=.022*local+s*.4
            z-=.022*dz
        if layer=='Catchlight':
            x+=.21-s*.4
            y+=.19
            z+=.04
        return
    def patch(cx,cz,w,h):
        return np.exp(-((u-cx)/w)**2-((z-cz)/h)**2)
    front=smooth((y-76)/30)
    eye=np.exp(-((u-28)/17)**6-(z/11)**4)*smooth((y-92)/20)
    # Wider lateral canthi, softly rounded lower lids, slightly more
    # shadow under the upper lid. The liner follows the same deformation.
    dx=eye*(-.055+.048*(u-28))
    dz=eye*(-.32-.041*z-.008*(u-28))
    dy=front*(.54*patch(29,-10,12,3)-.54*patch(30,9,14,2))
    if layer=='Kohl':
        dz+=.06*smooth((u-34)/8)
        dx+=.35*smooth((u-40)/5)
    dx+=front*patch(33,18,24,9)*1.34
    dz-=front*patch(21,19,28,9)*1.15
    dy-=front*patch(33,20,22,9)*.61
    # Rebuild the section down to the jaw in one continuous envelope.
    # Hold the centre of each orbit, ears, neck socket and shoulder still.
    lateral=smooth((y-31)/35)*smooth((u-22)/36)
    lateral*=1-.98*smooth((y-88)/20)*smooth((z+22)/16)*smooth((58-u)/14)
    dx+=lateral*np.interp(z,[-98,-82,-68,-51,-27,-7,12,38],[0,-5.4,-5.4,-6.6,-8.1,-6.3,-3.9,0])
    dx-=3.05*patch(39,-74,12,15)*smooth((y-48)/25)
    # Fullness under the eyes. Keep the cheek continuous through the
    # zygomatic turn instead of pinching it in below the temple.
    dy+=front*(2.53*patch(38,-26,17,16)+1.3*patch(40,-48,16,18))
    dy-=1.4*patch(51,-14,13,21)*front
    # Turn the angle of the jaw into the plane under the ear without
    # removing volume from the cheek.
    dx-=1.39*patch(44,-62,11,17)*smooth((y-41)/33)
    # Fine bridge, rounded tip, more recessed alae and a shorter columella.
    dx-=2.73*(u/11)*patch(0,-34,17,11)*front
    dy+=front*(.86*patch(0,-20,7,19)-1.4*patch(1,-33,13,9)-1.3*patch(12,-35,5,6))
    centre=np.exp(-(u/24)**4)*front
    dz+=centre*np.interp(z,[-96,-78,-69,-62,-55,-47,-36,-27,-15,-5,0],
                           [0,-1,-2.04,-2.05,-1.78,-2.32,-2.47,-2.79,-3.95,-.45,0])
    dz+=1.2*front*patch(0,-40,5,5)
    # Lip rolls, corners and the groove above the cupid's bow.
    lip=np.exp(-(u/24)**4-((z+57)/13)**4)*front
    dx-=2.51*(u/17)*lip
    dz-=2.36*patch(18,-55,9,8)*front
    dz+=front*(.54*patch(4,-50,3,3)-.81*patch(0,-63,12,4))
    dy+=front*(.42*patch(3,-45,2,5)+.75*patch(0,-63,11,4))
    dy-=lip*(1.32+.48*patch(0,-53,14,4))
    # Chin pad and the curved underside between jaw and neck.
    dy+=front*(1.89*patch(0,-85,16,10)-.65*patch(0,-72,13,5))
    dz+=2.25*patch(37,-75,14,15)*smooth((y-37)/32)
    dz+=3.16*np.exp(-((y-41)/30)**2-((z+80)/14)**2)*smooth((u-12)/17)
    dz-=1.82*np.exp(-((y-112)/20)**2-((z+91)/12)**2)
    base=-90.95+.0051*np.maximum(111-y,0)**2+.012*u*u
    region=smooth((z+106)/11)*smooth((y-39)/28)*smooth((-z-61)/16)*smooth((38-u)/14)
    dz+=region*np.logaddexp(0,base-z-dz)
    movable=smooth((z+109)/11)
    x+=s*dx*movable
    y+=dy*movable
    z+=dz*movable

def project(x,y,z):
    """Sample the supplied presenter directly. Compensate for yaw and eye-line tilt."""
    u=abs(x)
    mid=np.interp(z,[-96,-75,-60,-43,-35,-20,0,24,52],[1019.6,1018.9,1017.8,1016.7,1015.3,1015.1,1015,1014,1014])
    px=mid-x*.836
    py=307.1-z*.84+.036*x
    orbit=np.exp(-((u-28)/18)**6)
    focus=np.exp(-((z+1)/11)**4)*orbit
    px+=focus*(1016.9-.842*x-px)
    mouth=np.exp(-((z+60)/13)**4-(u/24)**6)
    py+=mouth*(357.3-.85*(z+59.0)+.017*x-py)
    # Clean-side sample under the side part. No hair, open eye or
    # background colours are baked onto the lids or ear.
    opposite=mid+x*.856
    covered=smooth((x-19)/12)*smooth((z+53)/27)
    mask=smooth((y-91)/17)*smooth((z+87)/16)*smooth((48-z)/18)
    mask*=smooth((52-u-19*smooth((-z-28)/44))/9)
    orbit_mask=1-smooth((abs(z+.36)-5.45)/3)
    brow=np.exp(-((z-18)/7)**4-((u-30)/19)**6)
    nose=np.exp(-(u/15)**4-((z+34)/13)**2)
    weight=.26+.58*brow+.35*focus+.2*nose+.62*mouth
    weight*=1-orbit*orbit_mask
    weight*=1-.72*mouth*smooth((124-y)/5)
    return px,py,opposite,py-.073*x,covered,np.clip(weight*mask,0,.92)

def sweep(head,pivot):
    """Comb two banks of loose hair over the tied crown, ending over the near shoulder."""
    import bpy
    rng=np.random.default_rng(323)
    rand=rng.uniform
    points,faces,uv,slots=[],[],[],[]
    def path(controls):
        p=np.pad(controls,((1,1),(0,0)),mode='edge')
        a,b,c,d=(p[i:len(p)-3+i] for i in range(4))
        t=np.arange(5).reshape(1,-1,1)/5
        a,b,c,d=[q[:,None] for q in (a,b,c,d)]
        curve=b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(-a+3*b-3*c+d)))
        return np.vstack((curve.reshape(-1,4),p[-1]))
    def unit(v):
        return v/np.linalg.norm(v,axis=-1,keepdims=True)
    def lock(controls,depth,fibres):
        p=path(controls)
        line=p[:,:3]
        t=np.linspace(0,1,len(line))[:,None]
        tangent=unit(np.gradient(line,axis=0))
        width=unit(np.cross(tangent,[0,1,0]))
        # Parallel transport at the part, where the tangent is almost
        # forward. This keeps the locks from flipping over as they curl.
        for i in range(1,len(line)):
            prior=width[i-1]-np.dot(width[i-1],tangent[i])*tangent[i]
            sign=1 if np.dot(prior,width[i])>0 else -1
            width[i]=unit(prior+.32*sign*width[i])
        normal=unit(np.cross(tangent,width))
        def skin(centres,radius,ratio,n,slot):
            start=len(points)
            offset=rand(0,.55)
            for k in range(len(centres)):
                for j in range(n):
                    theta=j*(np.pi*2/n)
                    v=np.cos(theta)*width[k]+ratio*np.sin(theta)*normal[k]
                    i=start+k*n+j
                    points.append((centres[k]+radius[k]*v+pivot)*.001)
                    uv.append((offset+.24*(.5+.5*np.cos(theta)),t[k,0]))
                    if k:
                        r=i+1 if j+1<n else i+1-n
                        faces.append((i-n,r-n,r,i))
                        slots.append(slot)
        skin(line,p[:,3],depth,10,0)
        for _ in range(fibres):
            theta=rand(0,2*np.pi)+rand(-.62,.62)*t
            if _%2==0:
                # Bring individual strands above the visible face of the lock.
                theta=np.pi*1.5+.62*np.sin(5*t+theta)
            v=np.cos(theta)*width+depth*np.sin(theta)*normal
            wisp=rand(.35,3.6) if rand()<.85 else rand(4,9)
            root=np.sin(t*np.pi)
            offset=root*(.65+.34*np.sin(rand(6,13)*t+rand(0,6)))*wisp
            centres=line+(p[:,3:]+offset)*v
            radius=rand(.09,.215)*(.08+.92*root[:,0]**.45)
            skin(centres,radius,1,3,int(rng.integers(1,6)))
    # Guide coordinates and half-widths at the inner and outer edges.
    inside=np.array([[-27,97,65,2],[-18,124,71,8],[7,135,72,12],[32,131,56,11],
        [48,122,30,8],[55,120,1,7],[55,119,-32,7],[56,121,-66,8],
        [56,135,-105,7],[72,144,-138,7],[72,152,-173,6],[63,158,-204,4],
        [68,148,-227,2],[82,143,-245,.05]])
    outside=np.array([[-26,67,83,4],[-6,86,108,11],[28,92,110,13],[57,84,87,15],
        [78,70,57,15],[88,54,18,14],[91,51,-26,13],[102,67,-68,16],
        [113,88,-99,16],[125,114,-130,15],[124,148,-159,12],[111,169,-183,10],
        [109,167,-212,6],[114,154,-238,.05]])
    for i in range(17):
        t=i/16
        c=inside*(1-t)+outside*t
        c=c.astype(float)
        c[:,1]+=np.sin(t*np.pi)*22
        c[1:6,2]+=np.sin(t*np.pi*2.8)*4
        c[4:,0]+=np.sin(np.linspace(0,7,10)+t*7)*5.4
        c[5:,1]+=np.sin(np.linspace(0,9,9)+t*7)*7.1
        c[2:-1,0]+=rand(-2.5,3,len(c)-3)
        c[2:-1,1]+=rand(-1.3,2.1,len(c)-3)
        c[6:,0]+=rand(-9,9)*np.sin(np.linspace(0,np.pi*1.8,8))
        c[8:,2]+=rand(-27,24)*np.linspace(0,1,6)
        c[:-1,3]*=rand(.61,1.03)
        lock(c,rand(.48,.79),8)
    # Wavy underside, carrying the fall from the jaw towards the shoulder.
    for i in range(5):
        t=i/4
        c=(inside*(1-t*.57)+outside*t*.57)[3:]
        c[:,1]-=np.linspace(34,13,len(c))
        c[4:,0]+=np.sin(np.linspace(0,6,7)+t*3)*8
        c[5:,2]-=np.linspace(0,28*t,6)
        c[0,3]=1
        lock(c,.73,5)
    # Tuck the smaller section behind the ear.
    near=np.array([[-22,96,66,3],[-27,120,66,6],[-41,115,56,7],[-54,107,38,7],
                   [-65,86,20,7],[-72,59,13,6],[-73,30,8,7],[-66,4,-15,6],[-55,0,-36,.05]])
    far=np.array([[-18,62,82,5],[-29,74,99,11],[-54,75,88,10],[-71,66,64,10],
                  [-79,50,41,10],[-83,29,19,10],[-84,9,-3,8],[-77,0,-19,6],[-59,-8,-39,.05]])
    for i in range(8):
        t=i/7
        c=near*(1-t)+far*t
        c[1:-1,1]+=np.sin(t*np.pi)*11+rand(-4,4)
        c[2:-1,2]+=np.sin(t*np.pi*2)*3.6
        lock(c,.56,7)
    # Some individual flyaways leave and rejoin the bundles.
    for pathset in [near,inside,outside]:
        for _ in range(3):
            c=pathset.copy()
            c[:,3]*=.088
            c[:,1]+=np.sin(np.linspace(0,3,len(c)))*rand(3,11)
            c[:,0]+=np.sin(np.linspace(0,7,len(c)))*rand(-6,7)
            lock(c,.42,3)
    strands=bpy.data.meshes.new('Parting')
    strands.from_pydata(points,[],faces)
    channel=strands.uv_layers.new(name='UVMap')
    channel.data.foreach_set('uv',np.asarray(uv,dtype=np.float32)[np.array(faces)].ravel())
    for name in ['Chestnut • gloss']+['Chestnut fibre '+str(i) for i in range(5)]:
        strands.materials.append(head.data.materials[name])
    strands.polygons.foreach_set('material_index',np.array(slots,dtype=np.int32))
    strands.polygons.foreach_set('use_smooth',np.ones(len(slots),dtype=bool))
    strands.update()
    part=bpy.data.objects.new('Parting',strands)
    bpy.context.scene.collection.objects.link(part)
    part.parent=head

def oral_cavity(head,pivot):
    """Curved inner wall behind the lip seam, recessed from both lip rolls."""
    import bpy
    points,faces,uv=[],[],[]
    for i,x in enumerate(np.linspace(-23,23,25)):
        for j in range(2):
            points.append((pivot+[x,124-.022*x*x,-60+.005*x*x+5*(2*j-1)])*.001)
            uv.append((i/24,j))
        k=2*i
        if i:faces.append((k-2,k-1,k+1,k))
    inner=bpy.data.meshes.new('Oral cavity')
    inner.from_pydata(points,[],faces)
    channel=inner.uv_layers.new(name='UVMap')
    channel.data.foreach_set('uv',np.asarray(uv,dtype=np.float32)[np.array(faces)].ravel())
    mat=bpy.data.materials.new('Inner lip')
    mat.use_nodes=True
    shader=mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=(.028,.002,.002,1)
    shader.inputs['Specular IOR Level'].default_value=.04
    shader.inputs['Roughness'].default_value=.95
    inner.materials.append(mat)
    ob=bpy.data.objects.new('InnerLip',inner)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent=head
