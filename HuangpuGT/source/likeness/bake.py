"""Project a registered portrait onto the *model* in Blender.
Input image is used unchanged by image texture nodes. Emit bakes exclude scene light.
"""
from pathlib import Path
import riviera
import hashlib
import bpy
import numpy as np

REFERENCE_SHA='37a36c32b5a928f2ba9988f6a20599cff89dc8eec3bbf50ee3dad691477e1831'

def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def projection(x,y,z):
    """Head mm to pixel centres. The source has a small yaw towards image left."""
    u=abs(x)
    # Horizontal midline follows the nose, philtrum, chin and lip centre.
    centre=np.interp(z,[-95,-58,-36,-5,16,42],[557.3,556.8,555.95,557.7,558,558])
    k=np.interp(u,[0,8,15.5,28.35,40,48,58],[0,6.1,12.9,22.2,32.55,38.4,44.8])
    px=centre-np.sign(x)*k
    py=np.interp(z,[-105,-93,-72,-65,-58,-52,-43,-38,-32,-15,-5,0,5,16,28,48],
                     [558,552.3,537,533,526.75,522.2,514.2,511.5,506,493,485.55,481.3,476.9,468.2,458.8,444])
    # Keep the smile corners and cupid's bow registered on the mobile surface.
    mouth=np.exp(-((z+58)/12)**4-(u/24)**6)
    py+=mouth*(-1.58+.36*smooth((u-7)/10))
    px+=mouth*((556.8-x*.834)-px)
    # The loose hair covers the far temple. Only for this region use the
    # opposite temple and outer brow, sampled from the same seated figure.
    mirror=2*centre-px
    covered=smooth((537-px)/10)*smooth((z+52)/30)
    # Soft material weights leave ear, scalp, tear ducts, lid openings and
    # the interior of the mouth on their own material.
    safe=smooth((y-92)/20)*smooth((z+86)/15)*smooth((36-z)/12)
    safe*=smooth((52-u)/10)*smooth((46-u-17*smooth((-z-30)/42))/10+smooth((z+22)/14))
    orbit=np.exp(-((u-29)/17)**6)
    aperture=orbit*(1-smooth((abs(z+.55)-4.8)/3.9))
    brow=orbit*np.exp(-((z-16)/8)**4)
    eyes=orbit*np.exp(-((z+1)/14)**2)
    nose=np.exp(-(u/16)**4-((z+33)/14)**2)
    weight=(.16+.29*brow+.26*eyes+.16*nose+.39*mouth)*(1-.986*aperture)
    weight*=1-.24*mouth*smooth((x-1)/8)
    weight*=1-.55*mouth*smooth((124-y)/5)
    weight*=1-.82*smooth((533-px)/8)*smooth((-z-33)/14)
    return (px,py,mirror,py,covered,np.clip(weight*safe,0,.89))

def bake_one(head,slot,reference,output,new,iris=False):
    src=head.data
    polys=[f for f in src.polygons if f.material_index==slot]
    loops=[i for f in polys for i in f.loop_indices]
    # A temporary isolated copy with the exact per-corner UVs of the GLB.
    used=np.unique([src.loops[i].vertex_index for i in loops])
    renumber={v:i for i,v in enumerate(used)}
    verts=np.array([src.vertices[i].co[:] for i in used])
    faces=[[renumber[v] for v in f.vertices] for f in polys]
    proxy=bpy.data.meshes.new('Projection')
    proxy.from_pydata(verts.tolist(),[],faces)
    ob=bpy.data.objects.new('Baking proxy',proxy)
    bpy.context.scene.collection.objects.link(ob)
    native=np.array([src.uv_layers[0].data[i].uv[:] for i in loops])
    if iris:
        # Clean region of the lit eye. Both irises use independent curved
        # geometry, not the image of an open eye on a blinking eyelid.
        a,b=native.T
        px=579.96+(a-.5)*8.3
        py=481.42-(b-.5)*8.3
        if new:
            px=1040+(a-.5)*9.15
            py=306.25-(b-.5)*8.92
        mirror,my=px,py
        covered=px*0
        weight=(.68 if new else .48)*smooth((.51-np.hypot(a-.5,b-.5))/.15)
        side=128
    else:
        xyz=verts[[v.vertex_index for v in proxy.loops]]*1000-[0,-21,137]
        px,py,mirror,my,covered,weight=(riviera.project if new else projection)(*xyz.T)
        side=2048
    def layer(name,coords):
        uv=proxy.uv_layers.new(name=name)
        uv.data.foreach_set('uv',np.asarray(coords,dtype=np.float32).ravel())
    w,h=reference.size
    layer('Target',native)
    layer('Portrait',np.column_stack(((px+.5)/w,1-(py+.5)/h)))
    layer('Temple',np.column_stack(((mirror+.5)/w,1-(my+.5)/h)))
    layer('Influence',np.column_stack((covered,weight)))
    if new and not iris:
        x,y,z=xyz.T
        # Feather the lower skin into the constant neck pigment. Only
        # the underside is affected. Never sample the source backdrop.
        seam=smooth((-z-53)/20)*smooth((101-y)/24)
        # Neutralise the strong vermilion in the legacy lip layer.
        lip=smooth((y-104)/11)*np.exp(-(x/19)**4-((z+60)/9)**4)
        layer('Neck',np.column_stack((seam,lip)))
    proxy.uv_layers.active_index=0
    proxy.uv_layers[0].active_render=True
    mat=bpy.data.materials.new('Albedo projection')
    mat.use_nodes=True
    proxy.materials.append(mat)
    tree=mat.node_tree
    make=tree.nodes.new
    link=tree.links.new
    def uv(name):
        n=make('ShaderNodeUVMap')
        n.uv_map=name
        return n.outputs[0]
    def sample(img,name):
        tex=make('ShaderNodeTexImage')
        tex.image=img
        tex.interpolation='Linear'
        link(uv(name),tex.inputs[0])
        return tex.outputs[0]
    def blend(a,b,w):
        mix=make('ShaderNodeMixRGB')
        link(w,mix.inputs[0])
        link(a,mix.inputs[1])
        link(b,mix.inputs[2])
        return mix.outputs[0]
    base=src.materials[slot]
    diffuse=next(n for n in base.node_tree.nodes if n.type=='TEX_IMAGE')
    masks=make('ShaderNodeSeparateXYZ')
    link(uv('Influence'),masks.inputs[0])
    colour=blend(sample(reference,'Portrait'),sample(reference,'Temple'),masks.outputs[0])
    emission=make('ShaderNodeEmission')
    skin=blend(sample(diffuse.image,'Target'),colour,masks.outputs[1])
    if new and not iris:
        neck=make('ShaderNodeRGB')
        neck.outputs[0].default_value=(.795,.454,.307,1)
        m=make('ShaderNodeSeparateXYZ')
        link(uv('Neck'),m.inputs[0])
        skin=blend(skin,neck.outputs[0],m.outputs[0])
        pigment=make('ShaderNodeHueSaturation')
        pigment.inputs['Saturation'].default_value=.94
        pigment.inputs['Value'].default_value=.96
        link(m.outputs[1],pigment.inputs['Fac'])
        link(skin,pigment.inputs['Color'])
        skin=pigment.outputs[0]
    link(skin,emission.inputs[0])
    link(emission.outputs[0],tree.nodes['Material Output'].inputs[0])
    image=bpy.data.images.new(output.name,side,side,alpha=False)
    target=make('ShaderNodeTexImage')
    target.image=image
    tree.nodes.active=target
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    status=bpy.ops.object.bake(type='EMIT',margin=6,margin_type='EXTEND',uv_layer='Target')
    if 'FINISHED' not in status:raise RuntimeError('material bake failed')
    image.file_format='PNG'
    image.filepath_raw=str(output)
    image.save()
    image.pack()
    old=diffuse.image
    diffuse.image=image
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(proxy)
    bpy.data.materials.remove(mat)
    if not old.users:bpy.data.images.remove(old)

def apply(head,slots,source,dest,new=False):
    source=Path(source).resolve()
    if hashlib.sha256(source.read_bytes()).hexdigest()!=(riviera.SHA if new else REFERENCE_SHA):
        raise ValueError('Unexpected reference. Recalibrate before using a different sheet.')
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=1
    scene.cycles.use_denoising=False
    reference=bpy.data.images.load(str(source))
    assert tuple(reference.size)==((1672,941) if new else (1122,1402))
    bake_one(head,slots['Porcelain'],reference,dest/'lian_skin.png',new)
    bake_one(head,slots['Reference'],reference,dest/'lian_iris.png',new,iris=True)
    bpy.data.images.remove(reference)
