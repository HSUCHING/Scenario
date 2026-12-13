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

func set_night(value:float):
    if is_equal_approx(last_value,value):return
    for m in shaders.values():m.set_shader_parameter("night",value)
    last_value=value
