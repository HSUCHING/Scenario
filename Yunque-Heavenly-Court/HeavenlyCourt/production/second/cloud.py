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
    wire(density.outputs[0],clip);wire(.714,clip,1);wire(.942,clip,2);wire(0.,clip,3);wire(amount,clip,4)
    smooth=node('ShaderNodeMath',-55,346,operation='MULTIPLY')
    wire(clip.outputs[0],smooth);wire(weight.outputs[0],smooth,1);wire(smooth.outputs[0],vol,1)
    # Replace scattering-only node with principled volume for soft multiple-scattering fill.
    pv=node('ShaderNodeVolumePrincipled',290,489)
    wire((.79,.909,1.,1),pv,'Color');wire(.33,pv,'Anisotropy');wire(smooth.outputs[0],pv,'Density')
    factor=node('ShaderNodeMath',123,31,operation='MULTIPLY')
    wire(smooth.outputs[0],factor);wire(glimmer,factor,1);wire(factor.outputs[0],pv,'Emission Strength')
    wire((.56,.78,1.,1),pv,'Emission Color')
    tree.nodes.remove(vol);wire(pv.outputs[0],out,1);out.location=(614,485)
def puff(p,size,material,angle=0,bank=0):
    # Local coordinates are in metres, generated coordinates provide the edge falloff.
    box((0.,0.,0.),size,material)
    o=flush(material+' · '+str(round(p[2],1)));o.location=p;o.rotation_euler=(0,bank,angle);o.display_type='WIRE'
vapor('雪寺谷雾',.088,.179,5.,.37)
vapor('楼间流云',.116,.154,14.,.255)
vapor('高空卷云',.15,.091,19.,.32)
for p,s,a in [((-18,24,26),(24,13,7),.48),((22,29,34),(26,18,10),-.34),((-5,43,39),(58,18,9),0),((-19,14,14),(21,9,5),.25)]:
    puff(p,s,'雪寺谷雾',a)
# Independent overlapping strata, with open air in front of face and gates.
for v,d,m,a,b in [
    ((-32,132,18),(44,42,12),0,-.33,.12),
    ((28,158,20),(46,39,18),0,.14,-.16),
    ((-58,175,23),(81,63,38),1,.51,-.2),
    ((57,173,27),(67,51,36),1,-.25,.26),
    ((65,218,64),(59,46,35),1,-.48,-.06),
    ((-51,204,77),(67,54,32),1,.34,.34),
    ((-24,213,68),(33,25,24),0,.14,.23),
    ((33,211,85),(48,35,30),1,-.67,-.25),
    ((94,275,119),(112,69,57),1,.33,.21),
    ((-111,275,117),(115,81,47),1,-.18,-.43),
    ((-24,325,121),(162,67,42),1,-.19,-.09),
    ((46,347,151),(199,85,59),1,-.23,.12)]:
    puff(v,d,'高空卷云' if m else '楼间流云',a,b)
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
wire(.998,mul);wire(sky0,mul,1);wire(dye.outputs[0],mul,2)
bg.inputs['Strength'].default_value=.79
wash=node('ShaderNodeMixRGB',-148,1329,blend_type='MULTIPLY')
wire(.81,wash);wire(mul.outputs[0],wash,1);wire((.102,.521,.644,1),wash,2)
lp=node('ShaderNodeLightPath',-281,1135)
bl=node('ShaderNodeMixRGB',46,771);wire(lp.outputs['Is Camera Ray'],bl);wire(sky0,bl,1);wire(wash.outputs[0],bl,2);wire(bl.outputs[0],bg,'Color')
log('clouds')
