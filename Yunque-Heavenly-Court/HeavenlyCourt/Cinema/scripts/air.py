# Retain the scanned mandorla, replace the starburst with worked metal.
for ob in list(group(30).objects):drop(ob)
for ob in list(group(25).objects):
    if '360' in ob.name:drop(ob)
col('34  雲隙 • 鏤金冠與濕氣')
def halo(a,r,d=0):
    return V((r*cos(a),277-.375*r*sin(a)-d,190+.927*r*sin(a)))
for r,th,m in [(27,.63,lotus),(28.57,.18,gold),(33.7,.52,gold),(40.1,.31,lotus),(40.8,.11,gold)]:
    cord([halo(tau*j/312,r) for j in range(313)],th,m,12)
for j in range(48):
    a=j*tau/48
    for s in (-1,1):
        curve=[halo(a+s*pi/48*(.62*sin(t*pi)+.32*t),27+t*13.1,.94*sin(pi*t))for t in [k/24 for k in range(25)]]
        cord(curve,lambda t:.093+.147*sin(pi*t),gold,8)
        q=[halo(a+s*pi/48*sin(t*pi)*(.64-.34*t),40.31+t*(6.7 if j%3 else 10.1),1.52*sin(pi*t))for t in [k/20 for k in range(21)]]
        cord(q,lambda t:.212-.168*t,lotus,8)
    ball(halo(a,33.7,.67),(.52,)*3,'日轮',14)
flush('四十八葉 • 忍冬金背',True)
# Physical light and world share the same environment for primary and
# secondary rays. Keep the snow field texture baked into the archive.
tr=sc.world.node_tree
node,wire=shader(tr)
bg=next(n for n in tr.nodes if n.type=='BACKGROUND')
color=next(n for n in tr.nodes if n.name=='Mix (Legacy).001').outputs[0]
wire(color,bg,'Color');wire(.68,bg,'Strength')
sun=next(o for o in sc.objects if o.type=='LIGHT' and o.data.type=='SUN')
sun.rotation_euler=V((-.84,.24,-.51)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=3.45;sun.data.color=(1,.756,.498);sun.data.angle=.061
for o in sc.objects:
    if o.name.startswith('长明金身'):o.data.energy=106000
    if o.name.startswith('上院 · 云海'):o.data.energy=18900
    if o.name.startswith('法轮'):o.data.energy=242000
    if o.name.startswith('壁间光'):
        o.location=(-17,130,58)
        o.rotation_euler=(head-o.location).to_track_quat('-Z','Y').to_euler()
        o.data.energy=12100;o.data.size=14
fog=next(n for n in materials['寒岚'].node_tree.nodes if n.type=='VOLUME_SCATTER')
fog.inputs['Density'].default_value=.00218
fog.inputs['Color'].default_value=(.52,.719,.87,1)
# Non-emitting animated 3D domains. Light travels through the same
# variable density and obstructions as the camera sees.
for name in ('楼间流云','高空卷云','雪寺谷雾'):
    tr=materials[name].node_tree
    node,wire=shader(tr)
    vol=next(n for n in tr.nodes if n.type=='PRINCIPLED_VOLUME')
    tr.links.remove(vol.inputs['Emission Strength'].links[0])
    wire(0.,vol,'Emission Strength')
    wire((.922,.966,.995,1),vol,'Color');wire(.41,vol,'Anisotropy')
    no=next(n for n in tr.nodes if n.type=='TEX_NOISE')
    wire(3.3,no,'Detail');wire(.075 if name=='高空卷云' else .136,no,'Scale')
    clip=next(n for n in tr.nodes if n.type=='MAP_RANGE' and n.inputs[1].default_value>.7)
    wire(.643,clip,1);wire(.922,clip,2)
def vapour(pos,size,angle,name='高空卷云'):
    box((0,0,0),size,name)
    ob=flush('風過山坳 '+str(pos[0]))
    ob.location=pos;ob.rotation_euler=angle;ob.display_type='WIRE'
vapour((52,260,160),(89,49,104),(.1,.59,.32))
vapour((-43,258,182),(103,60,33),(.24,-.62,-.29))
vapour((36,198,79),(65,43,24),(.16,-.14,.31))
vapour((-64,183,53),(71,54,42),(-.22,.32,.2))
vapour((75,205,37),(105,47,34),(.23,.46,.43))
vapour((-46,164,29),(59,48,23),(-.1,-.32,-.18),'楼间流云')
# Cast and tarnish the brass fittings, preserve lamp oil, wick and flame slots.
for ob in group(28).objects:
    if ob.type=='MESH' and '宝盖' not in ob.name:
        for slot in ob.material_slots:
            if slot.name=='泥金':slot.material=materials[lotus if '外阵' not in ob.name else bronze]
            if slot.name=='缂金':slot.material=materials[gold]
sc.cycles.volume_step_rate=4.7
sc.cycles.volume_max_steps=128
sc.view_settings.exposure=.47
