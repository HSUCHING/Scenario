extends Node3D
## Local coordinates follow the original driving scene. +X faces Pudong.
var east := {}
var river := ShaderMaterial.new()
var lights := ShaderMaterial.new()
var beams := ShaderMaterial.new()
var decorations := Node3D.new()
var batches := {}
var rng := RandomNumberGenerator.new()

func build(city:Node3D):
    rng.seed=20261224
    river.shader=preload("res://Huangpu.gdshader")
    for item in city.find_children("*","MeshInstance3D",true,false):
        if "Lujiazui" in item.name and item.get_aabb().position.x>280:
            item.visible=false
        if "River" in item.name:
            item.material_override=river
    var towers:Node3D=load("res://Pudong.glb").instantiate()
    add_child(towers)
    for part in towers.find_children("*","MeshInstance3D",true,false):
        var mat:StandardMaterial3D=part.get_active_material(0)
        var key:=mat.resource_name.trim_prefix("East_")
        if not east.has(key):
            var glass:=ShaderMaterial.new()
            glass.shader=preload("res://Pudong.gdshader")
            var k:=0
            if key in ["Curtain","Jade","Harbour","Steel","Azure","Silver","Lagoon"]:k=1
            elif key in ["Cloisonne","Rose"]:k=2
            elif key in ["Lamp","Halo","Crown"]:k=3
            elif key in ["Ice","Neon"]:k=4
            elif key=="Beacon":k=5
            elif key in ["Pearl","Gold","Metal"]:k=6
            var family:=["Curtain","Jade","Harbour","Steel","Azure","Silver","Lagoon"].find(key)
            glass.set_shader_parameter("family",float(family))
            glass.set_shader_parameter("mode",k)
            glass.set_shader_parameter("base",mat.albedo_color)
            east[key]=glass
        part.material_override=east[key]
        part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        part.lod_bias=3.0
    lights.shader=preload("res://Festive.gdshader")
    beams.shader=preload("res://FestivalBeam.gdshader")
    add_child(decorations)
    garlands()
    finish()
    print("Winter skyline ",east.size()," materials, seasonal batches ",decorations.get_child_count())

func tick(night:float,t:float):
    decorations.visible=night>.025
    for m in east.values():
        m.set_shader_parameter("night",night)
        m.set_shader_parameter("seconds",t)
    for m in [lights,beams,river]:
        m.set_shader_parameter("night",night)
        m.set_shader_parameter("seconds",t)

func instance(key:String,pos:Vector3,s:Vector3,rot:Basis=Basis.IDENTITY,color:Color=Color.WHITE):
    if not batches.has(key):batches[key]=[]
    batches[key].append([Transform3D(rot*Basis.from_scale(s),pos),color])

func bulb(p:Vector3,r:float,col:Color):
    col.a=rng.randf()
    instance("bulb",p,Vector3.ONE*r*2,Basis.IDENTITY,col)

func star(pos:Vector3,r:float):
    for i in 5:
        var a:=i*TAU/5
        var b:=(i+2)*TAU/5
        var v:=Vector3(0,cos(a),sin(a))*r
        var w:=Vector3(0,cos(b),sin(b))*r
        for k in 11:bulb(pos+v.lerp(w,k/11.),r*.079,Color(1,.62,.12))

func fir(pos:Vector3,height:float):
    instance("bark",pos+Vector3.UP*height*.42,Vector3(.31,height*.84,.31))
    for j in 9:
        var u:=j/9.
        var r:=height*.224*(1.-u*.88)
        for k in 15:
            var a:=TAU*(k+u*.45)/15.
            var direction:=Vector3(cos(a),0,sin(a))
            var rot:=Basis(Vector3.UP,-a)*Basis(Vector3.BACK,1.12-u*.14)
            instance("fir" if (j+k)%3 else "spruce",pos+Vector3.UP*height*(.16+u*.83)+direction*r*.48,
                Vector3(r*.41,r*1.24,r*.55),rot)
        for k in 48:
            var a:=TAU*(k/48.+u*.3)
            var pt:=pos+Vector3.UP*height*(.124+u*.845+.016*sin(a*4))+Vector3(cos(a),0,sin(a))*r*.983
            bulb(pt,.029+height*.0017,Color(1,.52,.12) if k%7!=0 else Color(1,.88,.6))
            if k%5==0:
                instance("ruby" if k%2 else "brass",pt+Vector3.DOWN*.105,Vector3.ONE*height*.024)
    star(pos+Vector3.UP*height*.989,.083*height)

func garlands():
    for z in [35.,23.,-5.,-46.,-79.]:
        fir(Vector3(-10.65,.16,z),6.7 if z==23. or z==-46. else 4.65)
    for z in [16.,-30.,-86.]:fir(Vector3(14.45,.16,z),4.6)
    # Warm scalloped lights and an evergreen wreath on a few west-side street lamps.
    for i in range(4,12):
        var z:=184.-(i+.4)*(736.+80.*PI)/38.
        for k in 75:
            var u:=k/75.
            bulb(Vector3(-8.71,6.97-1.37*sin(PI*u),z-25.965*u),.048,Color(1,.60,.18))
        var center:=Vector3(-8.45,5.6,z)
        for k in 42:
            var a:=TAU*k/42
            var d:=Vector3(0,cos(a),sin(a))
            instance("fir",center+d*.67,Vector3(.32,.38,.37),Basis(Vector3.RIGHT,a))
            bulb(center+d*.67+Vector3.RIGHT*.15,.049,Color(1,.62,.19))
        for side in [-1,1]:
            instance("ruby",center+Vector3(.20,-.49,.18*side),Vector3(.24,.27,.46),Basis(Vector3.RIGHT,.32*side))
    for j in range(12):
        instance("beam",Vector3(-31,33,-88+j*11.7),Vector3.ONE,Basis.IDENTITY,Color(j,0,0))
    # Strings of lights spiral around selected tree trunks on the promenade.
    for z in range(-99,78,9):
        var p:=Vector3(10,.18,z)
        for j in 105:
            var angle:=TAU*j/11.
            bulb(p+Vector3(.255*cos(angle),.042*j,.255*sin(angle)),.037,Color(1,.51,.11))
        instance("bark",p+Vector3.UP*2.22,Vector3(.39,4.55,.39))
        star(p+Vector3.UP*4.72,.38)

func finish():
    for key in batches:
        if key=="bulb":
            var cloud:=SurfaceTool.new()
            cloud.begin(Mesh.PRIMITIVE_TRIANGLES)
            cloud.set_material(lights)
            for entry in batches[key]:
                var tx:Transform3D=entry[0]
                var r:=tx.basis.x.length()*.57
                for corner in [Vector2(-1,0),Vector2(0,-1),Vector2(1,0),Vector2(-1,0),Vector2(1,0),Vector2(0,1)]:
                    cloud.set_color(entry[1])
                    cloud.set_uv(corner*r)
                    cloud.add_vertex(tx.origin)
            var garland:=MeshInstance3D.new()
            garland.mesh=cloud.commit()
            garland.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            decorations.add_child(garland)
            continue
        var mm:=MultiMesh.new()
        mm.transform_format=MultiMesh.TRANSFORM_3D
        mm.use_custom_data=true
        var shape:PrimitiveMesh
        if key=="beam":
            var tube:=CylinderMesh.new()
            tube.height=112
            tube.top_radius=1.
            tube.bottom_radius=1.
            tube.cap_top=false
            tube.cap_bottom=false
            tube.radial_segments=28
            tube.rings=4
            tube.material=beams
            shape=tube
        elif key in ["fir","spruce","bark"]:
            var branch:=CylinderMesh.new()
            branch.top_radius=.5 if key=="bark" else .025
            branch.bottom_radius=.5
            branch.radial_segments=7
            branch.rings=0
            branch.height=1.
            shape=branch
        else:
            var s:=SphereMesh.new()
            s.radial_segments=7
            s.rings=3
            s.radius=.5
            s.height=1.
            shape=s
        if key!="beam":
            var mat:=StandardMaterial3D.new()
            mat.albedo_color=Color({"bark":"4d3320","spruce":"206347","fir":"0b4736","brass":"ffd173","ruby":"d51c2d"}[key])
            mat.metallic=.64 if key in ["brass","ruby"] else .09
            mat.roughness=.25 if mat.metallic>.5 else .71
            mat.emission_enabled=true
            mat.emission=mat.albedo_color
            mat.emission_energy_multiplier=.51
            shape.material=mat
        if key!="beam":
            var surface:=SurfaceTool.new()
            surface.begin(Mesh.PRIMITIVE_TRIANGLES)
            surface.set_material(shape.material)
            for entry in batches[key]:
                surface.append_from(shape,0,entry[0])
            var evergreen:=MeshInstance3D.new()
            evergreen.mesh=surface.commit()
            evergreen.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            decorations.add_child(evergreen)
            continue
        mm.mesh=shape
        mm.instance_count=batches[key].size()
        for i in mm.instance_count:
            mm.set_instance_transform(i,batches[key][i][0])
            mm.set_instance_custom_data(i,batches[key][i][1])
        var node:=MultiMeshInstance3D.new()
        node.multimesh=mm
        if key=="beam":node.custom_aabb=AABB(Vector3(-140,20,-200),Vector3(230,160,350))
        node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        decorations.add_child(node)
    batches.clear()
