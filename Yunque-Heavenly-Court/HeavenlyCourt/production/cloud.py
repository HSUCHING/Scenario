# Local participating media, animated in world space, fading well before domain edges.
col('29  流云 · 谷雾 / 云海 / 披帛')
def vapor(name,amount,scale,phase,glimmer):
    node,wire,vol=volume(name,amount,(.83,.925,1.),.32)
    tree=materials[name].node_tree
    out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    src=node('ShaderNodeTexCoord',-1340,310)
    center=node('ShaderNodeVectorMath',-1110,610,operation='DISTANCE')
    wire(src.outputs['Generated'],center);wire((.5,.5,.5),center,1)
    weight=node('ShaderNodeMapRange',-841,680)
    wire(center.outputs[1],weight);wire(.06,weight,1);wire(.49,weight,2);wire(1.,weight,3);wire(0.,weight,4)
    coord=node('ShaderNodeVectorMath',-1128,58,operation='ADD')
    wire(src.outputs['Object'],coord)
    for frame,x in [(1,-phase),(721,phase*.35)]:
        wire((x,.3,.02*x),coord,1);coord.inputs[1].keyframe_insert('default_value',frame=frame)
    tex=node('ShaderNodeTexNoise',-845,-41)
    wire(coord.outputs[0],tex);wire(scale,tex,'Scale');wire(5.,tex,'Detail');wire(.677,tex,'Roughness');wire(.24,tex,'Distortion')
    density=node('ShaderNodeMath',-559,322,operation='MULTIPLY_ADD')
    wire(weight.outputs[0],density);wire(.386,density,1);wire(tex.outputs[0],density,2)
    clip=node('ShaderNodeMapRange',-307,337)
    wire(density.outputs[0],clip);wire(.666,clip,1);wire(.939,clip,2);wire(0.,clip,3);wire(amount,clip,4)
    smooth=node('ShaderNodeMath',-55,346,operation='MULTIPLY')
    wire(clip.outputs[0],smooth);wire(weight.outputs[0],smooth,1);wire(smooth.outputs[0],vol,1)
    # Replace scattering-only node with principled volume for soft multiple-scattering fill.
    pv=node('ShaderNodeVolumePrincipled',290,489)
    wire((.79,.909,1.,1),pv,'Color');wire(.33,pv,'Anisotropy');wire(smooth.outputs[0],pv,'Density')
    factor=node('ShaderNodeMath',123,31,operation='MULTIPLY')
    wire(smooth.outputs[0],factor);wire(glimmer,factor,1);wire(factor.outputs[0],pv,'Emission Strength')
    wire((.587,.814,1.,1),pv,'Emission Color')
    tree.nodes.remove(vol);wire(pv.outputs[0],out,1);out.location=(614,485)
def puff(p,size,material,angle=0,bank=0):
    # Local coordinates are in metres, generated coordinates provide the edge falloff.
    box((0.,0.,0.),size,material)
    o=flush(material+' · '+str(round(p[2],1)));o.location=p;o.rotation_euler=(0,bank,angle);o.display_type='WIRE'
vapor('雪寺谷雾',.088,.179,5.,.37)
vapor('楼间流云',.172,.096,14.,.69)
vapor('高空卷云',.128,.056,19.,.9)
for p,s,a in [((-18,24,26),(24,13,7),.48),((22,29,34),(26,18,10),-.34),((-5,43,39),(58,18,9),0),((-19,14,14),(21,9,5),.25)]:
    puff(p,s,'雪寺谷雾',a)
for s in [-1,1]:
    puff((s*35,134,21.84),(52,47,13),'楼间流云',s*.38)
    puff((s*38,170,16.33),(90,60,23),'楼间流云',s*.42)
    puff((s*72,228,56.81-s*9),(110,54,28),'高空卷云',-.24*s,s*.091)
    puff((s*37,204,68.1+s*3),(84,55,22),'高空卷云',s*.33,-s*.146)
    puff((s*71,253,117.+s*16),(128,56,33),'高空卷云',.21*s,-.19*s)
    puff((s*113,316,162.-s*21),(155,67,42),'高空卷云',.34*s,.12)
puff((-28,166,39),(51,24,14),'楼间流云',-.48,.39)
puff((11,194,44),(81,35,13),'楼间流云',.08,.15)
puff((-3.2,235,90.2),(158,59,18),'高空卷云',-.28,.064)
puff((8,313,143),(283,96,42),'高空卷云',.12,.06)
# Floating embers and ice crystals inhabit the upper court and move with the wind.
col('30  星屑 · 光尘与雪晶')
for i in range(5):
    for j in range(1704):
        x=u(-122,122);y=u(120,343);z=u(18,229)
        radius=u(.017,.118)*(.49 if y<150 else 1)
        add([(x+radius,y,z),(x-radius,y,z),(x,y+radius,z),(x,y-radius,z),(x,y,z+radius),(x,y,z-radius)],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(0,3,5),(3,1,5),(1,2,5),(2,0,5)],pick(['冷焰','日轮','珠光']))
    o=flush('天尘 '+str(i))
    for f in range(0,750,30):
        t=f/24;o.location=(1.8*sin(.237*t+i),.89*sin(t*.63),t*(.16-i*.08))
        o.keyframe_insert('location',frame=f)
# A winter sky seen at increasing elevations. The HDRI continues to drive indirect lighting.
tr=sc.world.node_tree;node,wire=shader(tr)
bg=next(n for n in tr.nodes if n.type=='BACKGROUND')
sky0=bg.inputs['Color'].links[0].from_socket
co=node('ShaderNodeTexCoord',-1010,736);se=node('ShaderNodeSeparateXYZ',-781,685);wire(co.outputs['Generated'],se)
dye=node('ShaderNodeValToRGB',-531,702)
ramp(dye,[(0.,(.71,.914,1.102)),(.32,(.177,.492,.682)),(.71,(.036,.188,.29)),(1.,(.011,.069,.145))]);wire(se.outputs[2],dye)
mul=node('ShaderNodeMixRGB',-236,631,blend_type='MULTIPLY')
wire(.834,mul);wire(sky0,mul,1);wire(dye.outputs[0],mul,2)
lp=node('ShaderNodeLightPath',-281,1135)
bl=node('ShaderNodeMixRGB',46,771);wire(lp.outputs['Is Camera Ray'],bl);wire(sky0,bl,1);wire(mul.outputs[0],bl,2);wire(bl.outputs[0],bg,'Color')
log('clouds')
