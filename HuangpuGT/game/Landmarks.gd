extends Node3D
## Replace only the two archive buildings. Never modify the first-edition GLB.
var shaders:Dictionary={}
var last_value:=-1.0
var replaced:=0

func build(city:Node3D):
    var parts=city.find_children("*","MeshInstance3D",true,false)
    for part in parts:
        if "Hongkong and Shanghai Bank" in part.name or "Customs House" in part.name:
            part.visible=false
            replaced+=1
        if part.name.begins_with("lane"):
            var p:Vector3=part.position
            if p.x< -9.0 and p.x> -11.0 and (absf(p.z-9)<17 or absf(p.z+63)<12):
                # Keep the porches clear, redistributing the paired trunks and crowns.
                part.position.x=18.1
                part.position.z+=(-130 if p.z<0 else 129)
    for id in ["HSBC","Customs"]:
        var model:Node3D=load("res://"+id+".glb").instantiate()
        add_child(model)
        for part in model.find_children("*","MeshInstance3D",true,false):
            for surface in part.mesh.get_surface_count():
                var m=part.get_active_material(surface) as StandardMaterial3D
                if not m:continue
                var key:String=m.resource_name
                if not shaders.has(key):shaders[key]=finish(m,id)
                part.set_surface_override_material(surface,shaders[key])
            part.lod_bias=3.0
    plant_beds()
    print("BUND replacement meshes ",replaced," materials ",shaders.size())

func finish(m:StandardMaterial3D,id:String)->ShaderMaterial:
    var shader:=ShaderMaterial.new()
    shader.shader=preload("res://Landmark.gdshader")
    var surface:=m.resource_name.trim_prefix(id+"_")
    var kind:=6
    if surface in ["Granite","Ashlar","Mortar","Plinth","Stone","Joint","Roof"]:kind=0
    if surface in ["Trim","Carving","Brass","Gold","Seam"]:kind=1
    if surface.begins_with("Glass") or surface=="Smoke":kind=2
    if surface=="Dial":kind=3
    if surface=="Lamp":kind=4
    if surface=="Copper":kind=5
    shader.set_shader_parameter("kind",kind)
    shader.set_shader_parameter("bank",id=="HSBC")
    shader.set_shader_parameter("pigment",m.albedo_color)
    shader.set_shader_parameter("metal",m.metallic)
    shader.set_shader_parameter("rough",m.roughness)
    shader.set_shader_parameter("mapped",m.albedo_texture!=null)
    shader.set_shader_parameter("bumped",m.normal_texture!=null)
    if m.albedo_texture:shader.set_shader_parameter("rock",m.albedo_texture)
    if m.normal_texture:shader.set_shader_parameter("grains",m.normal_texture)
    return shader

func set_night(value:float,t:float=0.0):
    if value>0.:
        for m in shaders.values():m.set_shader_parameter("seconds",t)
    if is_equal_approx(last_value,value):return
    for m in shaders.values():m.set_shader_parameter("night",value)
    last_value=value

# Raised stone beds from source/bund.py. Stagger leaf clusters along their
# exposed rims. Chunked instances keep the full waterfront out of near shots.
func plant_beds():
    var leaves:=StandardMaterial3D.new()
    leaves.albedo_texture=load("res://Bund_lane3leaf.png")
    leaves.vertex_color_use_as_albedo=true
    leaves.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
    leaves.cull_mode=BaseMaterial3D.CULL_DISABLED
    leaves.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
    leaves.alpha_scissor_threshold=.42
    leaves.roughness=.79
    leaves.backlight_enabled=true
    leaves.backlight=Color(.25,.31,.08)
    var card:=QuadMesh.new()
    card.material=leaves
    var rng:=RandomNumberGenerator.new()
    rng.seed=31790
    for start in range(-205,206,32):
        var batch:=MultiMesh.new()
        batch.mesh=card
        batch.transform_format=MultiMesh.TRANSFORM_3D
        batch.use_colors=true
        batch.instance_count=4*2*3*40
        var i:=0
        for y in range(start,mini(start+32,206),8):
            for x in [12.9,18.1]:
                for row in [-1,0,1]:
                    for j in 40:
                        var z:float=-(y-3.59+.184*j+rng.randf_range(-.064,.064))
                        var h:float=(1.06 if row==0 else .945)+rng.randf_range(-.066,.092)
                        var pos:=Vector3(x+.76*row+rng.randf_range(-.083,.083),h,z)
                        var angle:float=rng.randf_range(-.67,.67)+PI*.5
                        var rot:=Basis(Vector3.UP,angle)*Basis(Vector3.RIGHT,rng.randf_range(-1.14,1.14))
                        batch.set_instance_transform(i,Transform3D(rot.scaled(Vector3.ONE*rng.randf_range(.32,.55)),pos))
                        batch.set_instance_color(i,Color(.98,.93,.79).lerp(Color(.48,.65,.45),rng.randf()))
                        i+=1
        batch.visible_instance_count=i
        var strip:=MultiMeshInstance3D.new()
        strip.multimesh=batch
        strip.visibility_range_end=95
        strip.visibility_range_end_margin=6
        add_child(strip)
