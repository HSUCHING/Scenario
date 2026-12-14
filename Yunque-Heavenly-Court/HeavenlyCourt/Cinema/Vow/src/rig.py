from mathutils import Quaternion,Euler
from mathutils.bvhtree import BVHTree
def photo(name,file,display,eye=False):
    mat(name,display,.17 if eye else .47,bump=0)
    tr=materials[name].node_tree;n,w=shader(tr);bs=principled(name)
    t=n('ShaderNodeTexImage',-510,55);t.image=bpy.data.images.load(str(A/file),check_existing=True)
    if not t.image.packed_file:t.image.pack()
    w(t.outputs[0],bs,'Base Color')
    if eye:
        w(.31,bs,'Coat Weight');w(.09,bs,'Coat Roughness')
    else:
        w(.162,bs,'Subsurface Weight');w(.006,bs,'Subsurface Scale')
        w((1.,.39,.18),bs,'Subsurface Radius')
        noise=n('ShaderNodeTexNoise',-730,-387)
        w(n('ShaderNodeTexCoord',-923,-429).outputs['Object'],noise)
        w(670.,noise,'Scale');w(2.6,noise,'Detail')
        b=n('ShaderNodeBump',80,-420);w(noise.outputs[0],b,'Height')
        w(.259,b,'Strength');w(.00021,b,'Distance');w(b.outputs[0],bs,'Normal')
        r=n('ShaderNodeMapRange',-223,-719)
        for i,v in enumerate((noise.outputs[0],.28,.69,.324,.565)):w(v,r,i)
        w(r.outputs[0],bs,'Roughness')
photo('眸 • 茶珀','brown_eye.png',(.109,.055,.022),True)
photo('岑 • 肤','young_eurasian_female_diffuse.png',(.619,.377,.274))
photo('衡 • 肤',('Aksel_Skin_diffuse.png' if rev==16 else 'young_lightskinned_male_diffuse_Freckles.png'),(.463,.279,.177))
def rigging(label,joint):
    arm=bpy.data.armatures.new(label+' · 形体')
    rig=link(bpy.data.objects.new(label+' · 骨架',arm))
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,spec in armdef['bones'].items():
        b=arm.edit_bones.new(name)
        b.head=joint[spec['head']];b.tail=joint[spec['tail']]
        assert b.length>.00001,name
    for name,spec in armdef['bones'].items():
        if spec['parent']:arm.edit_bones[name].parent=arm.edit_bones[spec['parent']]
    bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    arm.display_type='STICK'
    rig['骨数']=len(arm.bones)
    return rig
def parent(o,rig,bone=''):
    o.parent=rig
    if bone:
        o.parent_type='BONE';o.parent_bone=bone
        b=rig.data.bones[bone];m=b.matrix_local.copy();m.translation=b.tail_local
        o.matrix_parent_inverse=m.inverted()
    o['演员']=rig.name.split(' ·')[0]
    return o
def bind(o,rig):
    parent(o,rig)
    mod=o.modifiers.new('蒙皮 • 身段','ARMATURE');mod.object=rig
    return mod
def surface(o,sub=1):
    if sub:
        m=o.modifiers.new('丝面','SUBSURF');m.levels=1;m.render_levels=sub
    return o
def uv(o,tex):
    t=o.data.uv_layers.new(name='布展')
    t.data.foreach_set('uv',np.array(tex,'f').ravel())
def characters(w,label):
    q,e,j,f=human(w);h=q[:,2].max()
    rig=rigging(label,j);P=rig.pose.bones
    # The full body remains editable. Mask areas entirely inside the clothes.
    body=mesh(label+' · 形体',q.tolist(),bfaces,[label+' • 肤'],smooth=True);uv(body,buv)
    for key,table in weights.items():
        group0=body.vertex_groups.new(name=key)
        for i,v in table:
            if i<B:group0.add([i],v,'REPLACE')
    body.shape_key_add(name='静息',from_mix=False)
    for name,parts in [('眨眼',['eye-left-closure','eye-right-closure']),('凝眉',['eyebrows-left-inner-up','eyebrows-right-inner-up']),('微启',['mouth-open']),('含笑',['mouth-corner-puller'])]:
        b=body.shape_key_add(name=name,from_mix=False)
        v=sum(target(k)[:B]for k in parts)
        b.data.foreach_set('co',np.asarray(q+v[:,[0,2,1]]*[f,-f,f],'f').ravel())
    g=body.vertex_groups.new(name='领口以上')
    g.add(np.where((q[:,2]>h-.325)&(abs(q[:,0])<.12))[0].tolist(),1.,'REPLACE')
    m=body.modifiers.new('避开内衬 • 保留完整人体','MASK');m.vertex_group=g.name
    bind(body,rig);surface(body,2)
    eyes=mesh(label+' · 双眸',e.tolist(),efaces,['眸 • 茶珀'],smooth=True);uv(eyes,euv)
    for sign in (1,-1):
        gp=eyes.vertex_groups.new(name='eye.'+('L' if sign>0 else 'R'))
        gp.add(np.where(e[:,0]*sign>0)[0].tolist(),1.,'REPLACE')
    bind(eyes,rig);surface(eyes,2)
    # Set upper and lower arm directions in armature space, preserving bone lengths.
    def turn(b,p):
        bone=P[b];m=bone.matrix.copy()
        R0=bone.vector.rotation_difference(V(p)).to_matrix().to_4x4()
        dest=R0@m;dest.translation=m.translation;bone.matrix=dest
        bpy.context.view_layer.update()
    for sign,end in [(1,'.L'),(-1,'.R')]:
        turn('upperarm01'+end,(.082*sign,.005,-.278))
        turn('lowerarm01'+end,(-.139*sign,-.204,.021 if sign==1 else -.036))
        turn('wrist'+end,(-.19*sign,-.022,.032))
        for k in range(1,6):
            b=P['finger%d-2'%k+end];b.rotation_mode='XYZ';b.rotation_euler.x=.19
    return rig,body,q,j
def rotate(rig,bone,v,frame):
    p=rig.pose.bones[bone];M=p.bone.matrix_local.to_quaternion()
    p.rotation_mode='QUATERNION'
    p.rotation_quaternion=M.inverted()@Euler(v).to_quaternion()@M
    p.keyframe_insert('rotation_quaternion',frame=frame)
def place(rig,frame,loc,angle):
    keypose(rig,frame,loc,(0,0,angle))
def act(rig,body,w):
    for f in range(-2,725,3):
        phase=.061*f+2.2*w
        inhale=sin(phase)
        g=math.tanh((f-(311 if w else 318))*.078)
        yaw=(.19 if w else -.195)*(.56-.8*g) if f<361 else .119*sin(phase*.39)
        pitch=.062-.126*g if f<361 else -.268-.091*sin(f*.04+w)
        for name,amp in [('neck01',.214),('neck02',.17),('neck03',.175),('head',.441)]:
            rotate(rig,name,((pitch+.014*inhale)*amp,.021*cos(phase*.48)*amp,yaw*amp),f)
        rotate(rig,'spine01',(.014*inhale,.006*cos(phase),.017*sin(phase*.52)),f)
        for b in ('eye.L','eye.R'):
            rotate(rig,b,(-.031*sin(phase)-.042*g,0,.068*cos(.62*phase)),f)
    keys=body.data.shape_keys.key_blocks
    for j in range(8):
        frame=29+99*j+(0 if w else 21)
        for d,k in [(-4,0),(-1,.88),(0,.971),(3,.13),(5,0)]:
            keys['眨眼'].value=k;keys['眨眼'].keyframe_insert('value',frame=frame+d)
    for name,V0 in [('凝眉',[.021,.098,.32,.21,.107,.024]),('含笑',[.13,.015,.12,.03,.068,.16]),('微启',[.02,.03,.046,.071,.048,.019])]:
        for f,k in zip([1,271,312,343,415,719],V0):
            keys[name].value=k;keys[name].keyframe_insert('value',frame=f+3*w)
