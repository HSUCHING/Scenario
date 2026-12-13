"""Fit Lian's existing mesh in place in memory, write an independent portrait asset."""
import bpy
import json, sys, os
import numpy as np
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import riviera
new=os.environ.get('DRIVER_VARIANT')=='riviera'
OUT=ROOT/'art'/('Riviera' if new else 'Portrait')
# The clean character sheet supplies the neutral fit. Retain the more
# compact midface and softer smile measured in the seated figure.

c=json.loads((HERE/'controls.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'art/Driver.blend'),load_ui=False,use_scripts=False)
head=bpy.data.objects['DriverHead']
mesh=head.data
pivot=np.array((0,-21,137))
def read(points):
    data=np.empty((len(points),3),np.float32)
    points.foreach_get('co',data.ravel())
    return data
def put(points,data):
    points.foreach_set('co',np.asarray(data,dtype=np.float32).ravel())
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def spot(x,y):
    return np.exp(-x*x-y*y)

def shape(points,layer):
    """Millimetres in eye space. +Y is the direction of travel."""
    x,y,z=points.T
    u=abs(x)
    s=np.sign(x)
    if layer in ('Sclera','Reference','Catchlight'):
        # Keep the sphere and iris concentric even during eyelid closure.
        x+=s*.44
        z+=.11
        if layer=='Reference':
            x-=.038*(x-s*28.34)
            z-=.038*(z-.19)
            # Reproject the resized rim onto the globe. Keeping its old
            # depth let the sclera clip the outer edge at grazing angles.
            r2=(x-s*28.34)**2+(z-.19)**2
            y[:]=111.28+14.15*np.sqrt(1-r2/14.15**2)+.33
        if layer=='Catchlight':
            x-=.34*(x-s*28.34+1.25)
            z-=.34*(z-2.4)
            y+=.14
        return
    face=smooth((y-77)/32)
    eye=smooth((y-93)/21)*np.exp(-((u-28)/18)**6-(z/12)**4)
    brow=spot((u-31)/24,(z-18)/8)*face
    ridge=spot(u/13,(z+20)/24)*face
    bulb=spot(u/15,(z+35)/10)*face
    lips=face*np.exp(-(u/26)**4-((z+57)/13)**4)
    # Symmetric silhouette changes fall off into the swept hair and ears.
    taper=smooth((u-23)/34)*smooth((y-38)/30)*smooth((36-z)/32)*smooth((z+96)/19)
    section=np.interp(z,[-97,-72,-53,-30,-5,35],[0,c['jaw'],c['cheek'],c['cheek'],c['temple'],0])
    dx=taper*section*1.06*(1-.99*smooth((y-83)/23)*smooth((z+25)/18)*smooth((60-u)/14))
    dx+=c['jaw']*.37*spot((u-33)/12,(z+75)/12)*smooth((y-51)/31)
    dx+=.59*eye+1.40*brow+c['brow_tip']*.48*smooth((u-35)/14)*brow
    dx+=c['nose_width']*1.08*(u/12)*spot(u/18,(z+35)/10)*face
    dx+=c['mouth_width']*1.02*(u/17)*lips
    # A continuous depth field rounds the cheekbone, separates the bridge
    # and alae, softens the philtrum and supports the lower lip.
    dy=face*(1.55*spot((u-35)/17,(z+28)/15)-1.4*spot((u-48)/13,(z+54)/18))
    dy+=.51*ridge-.08*bulb-.8*face*spot((u-12)/4,(z+35)/5)
    dy+=.38*face*spot((u-3)/2,(z+45)/5)
    dy-=lips*(1.58+.38*spot(u/12,(z+52)/4))
    dy+=.83*face*spot(u/16,(z+83)/9)
    dy-=.53*brow
    dz=eye*c['lid']*(.25+.74*smooth((z+2)/5))
    dz+=c['brow']*1.10*face*spot((u-29)/32,(z-18)/9)
    dz+=face*np.interp(z,[-99,-87,-68,-56,-36,-14,0,19],
        [0,c['chin']*.5,c['mouth']*1.04,c['mouth']*1.26,c['bridge']*.97,c['bridge']*.86,-1.3,0])*np.exp(-(u/25)**4)
    dz+=c['smile']*2.22*spot((u-18)/9,(z+55)/8)*face
    dz+=face*np.exp(-(u/27)**4)*(1.1*np.exp(-((z+36)/16)**2)+2.04*np.exp(-((z+60)/15)**2))
    dz+=.39*eye*smooth((z+1)/5)
    dx+=.34*eye*smooth((u-23)/9)+.51*(u/18)*lips
    dz+=.68*spot(u/2,(z+51)/2)*face
    dz+=2.3*spot((u-38)/15,(z+75)/14)*smooth((y-36)/34)
    # Form a gradual turn from mandible to neck, keeping the centre
    # of the chin round in profile and protecting the lower lip.
    dz+=2.5*spot((y-38)/38,(z+81)/15)*smooth((u-12)/19)
    dz-=4.08*spot((y-112)/18,(z+91)/12)
    dx-=1.1*spot((u-41)/10,(z+71)/14)
    dx-=1.95*spot((u-58)/9,(z+27)/22)*smooth((y-43)/21)
    dy+=1.6*spot(u/14,(z+87)/9)*face
    # Round off the underside. The old neck met the mandibular edge
    # at a sharp point seen from either three-quarter camera.
    level=-95.1+.0052*np.maximum(110-y,0)**2+.011*u*u
    region=smooth((z+106)/11)*smooth((y-40)/26)*smooth((-z-60)/17)*smooth((37-u)/13)
    dz+=region*np.logaddexp(0,level-z-dz)
    # Keep the buried neck socket outside of the face correction.
    movable=smooth((z+109)/10)
    x+=s*dx*movable
    y+=dy*movable
    z+=dz*movable

materials={m.name.split(' •')[0]:i for i,m in enumerate(mesh.materials)}
layers={}
for name in ('Porcelain','Sclera','Reference','Catchlight','Kohl'):
    layers[name]=np.array(sorted({i for f in mesh.polygons if f.material_index==materials[name] for i in f.vertices}))
if new:
    crown={i for i,m in enumerate(mesh.materials) if m.name.startswith('Chestnut')}
    layers['Crown']=np.array(sorted({i for f in mesh.polygons if f.material_index in crown for i in f.vertices}))
def soften_jaw(pts):
    # Smooth only where the coarse loops turn from cheek to mandible.
    x,y,z=pts.T
    weight=smooth((-z-49)/17)*smooth((z+100)/13)*smooth((y-11)/26)
    weight*=smooth((abs(x)-15)/16)
    edge=np.array([e.vertices[:] for e in mesh.edges if max(e.vertices)<len(pts)])
    i,j=np.vstack((edge,edge[:,::-1])).T
    degree=np.bincount(i,minlength=len(pts)).clip(1)[:,None]
    for _ in range(5 if new else 3):
        near=np.zeros_like(pts)
        np.add.at(near,i,pts[j])
        pts+=.38*weight[:,None]*(near/degree-pts)

keys=mesh.shape_keys.key_blocks
assert list(keys.keys())==['Basis','Blink']
for block in keys:
    coords=read(block.data)
    for name,indices in layers.items():
        patch=coords[indices].astype(float)*1000-pivot
        (riviera.sculpt if new else shape)(patch,name)
        if name=='Porcelain':
            assert np.array_equal(indices,np.arange(len(indices)))
            soften_jaw(patch)
        coords[indices]=(patch+pivot)/1000
    put(block.data,coords)
    if block==keys[0]:put(mesh.vertices,coords)
mesh.update()
for name,roughness,specular in [('Sclera',.4,.16),('Reference',.35,.15),('Porcelain',.49,.38)]:
    bs=mesh.materials[materials[name]].node_tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=roughness
    bs.inputs['Specular IOR Level'].default_value=specular
def fine_brows():
    # Each tapered strand follows five ray hits on the shaped brow ridge.
    # Only use the skin for intersection, never the ponytail or eyelashes.
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons(read(mesh.vertices).astype(float)*1000-pivot,
            [list(f.vertices) for f in mesh.polygons if f.material_index==materials['Porcelain']])
    vertices,faces,uvs=[],[],[]
    rng=np.random.default_rng(103)
    def arch(u):
        if new: return np.interp(u,[9,16,26,34,39,45,49],[14.65,16.3,17.5,18.7,18.9,17.1,14.5])
        return np.interp(u,[9,15,25,35,39,43,48],[12.1,14.7,16.1,17.3,17.6,16.6,14.1])
    for side in (-1,1):
        for _ in range(215):
            u=rng.uniform(11,47 if new else 45)
            taper=np.interp(u,[11,16,35,39,45],[.5,1,.93,.71,.12])
            radius=rng.uniform(.049,.11) if new else rng.uniform(.035,.078)
            width=rng.uniform(1.1,3.45)*np.interp(u,[11,20,41,45],[.55,1,1,.67])
            start=rng.uniform(-2.68,1.49)*taper
            lift=rng.uniform(.3,1.67)*taper+1.27*smooth((21-u)/10)
            if start>0: lift*=.32
            for i in range(5):
                k=i/4
                x=u+k*width
                z=arch(x)+start+lift*k+.2*np.sin(np.pi*k)
                hit,normal,_,_=tree.ray_cast((side*x,180,z),(0,-1,0))
                if hit is None: raise ValueError('brow outside skin')
                n=len(vertices)
                for sign in (-1,1):
                    r=sign*radius*(1-.95*k)
                    vertices.append(((np.array(hit)+pivot+[0,.035+.057*np.sin(k*np.pi),r])/1000).tolist())
                    uvs.append((k,(sign+1)*.5))
                if i:faces.append((n-2,n-1,n+1,n) if side==1 else (n,n+1,n-1,n-2))
    hairs=bpy.data.meshes.new('Brow strands')
    hairs.from_pydata(vertices,[],faces)
    uv=hairs.uv_layers.new(name='UVMap')
    for i,loop in enumerate(hairs.loops): uv.data[i].uv=uvs[loop.vertex_index]
    m=bpy.data.materials.new('Sable')
    m.use_nodes=True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.048,.017,.008,1) if new else (.118,.043,.021,1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.69
    hairs.materials.append(m)
    ob=bpy.data.objects.new('Brows',hairs)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent=head

fine_brows()
if new:
    riviera.sweep(head,pivot)
    riviera.oral_cavity(head,pivot)
    for name,rough,spec in [('Chestnut',.62,.32),('Porcelain',.46,.34),('Reference',.33,.19)]:
        shader=mesh.materials[materials[name]].node_tree.nodes['Principled BSDF']
        shader.inputs['Roughness'].default_value=rough
        shader.inputs['Specular IOR Level'].default_value=spec
    shader=mesh.materials[materials['Sclera']].node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=(.459,.348,.294,1)

OUT.mkdir(parents=True,exist_ok=True)
if '--' in sys.argv:
    import bake
    bake.apply(head,materials,sys.argv[sys.argv.index('--')+1],OUT,new)
else:
    # Rebuild offline with the baked assets, without the original picture.
    for name,file in [('Porcelain','lian_skin.png'),('Reference','lian_iris.png')]:
        tex=next(n for n in mesh.materials[materials[name]].node_tree.nodes if n.type=='TEX_IMAGE')
        tex.image=bpy.data.images.load(str(OUT/file))
        tex.image.pack()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Driver.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'Driver.glb'),export_format='GLB',export_yup=True,export_morph=True)
