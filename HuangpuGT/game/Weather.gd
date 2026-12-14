extends Node3D

var fill:=DirectionalLight3D.new()
var sun: DirectionalLight3D
var env: Environment
var sky: ShaderMaterial
var asphalt := ShaderMaterial.new()
var calendar := 9.0
var rain := 0.0
var wet := 0.0
var night := 0.0
var drops := MultiMeshInstance3D.new()
var windows: Array[ShaderMaterial] = []
var fixtures: Array[StandardMaterial3D] = []
var lamps: Array[OmniLight3D] = []
var beams: Array[SpotLight3D] = []
var halos: Array[ShaderMaterial] = []
var bund_points := PackedVector3Array()
var elevated_points := PackedVector3Array()
var lamp_root := Node3D.new()
var bridge_root := Node3D.new()
var last_light := Vector3.INF
var old_street := -1
var old_sky := Vector3.INF
var cpu := false

func configure(world: Environment, light: DirectionalLight3D, city: Node3D, car: Node3D, soft: bool):
    env=world
    sun=light
    cpu=soft
    sky=env.sky.sky_material
    sky.shader=load("res://Daylight.gdshader")
    sky.set_shader_parameter("photo",load("res://day.hdr"))
    sky.set_shader_parameter("offline",cpu)
    if cpu:sky.set_shader_parameter("surroundings",load("res://StreetReflection.jpg"))
    fill.light_cull_mask=2
    fill.light_color=Color("b3d6ff")
    fill.light_specular=.37
    add_child(fill)
    fill.look_at(Vector3(.86,-.42,.63))
    env.sky.radiance_size=Sky.RADIANCE_SIZE_128 if cpu else Sky.RADIANCE_SIZE_256
    asphalt.shader=load("res://Asphalt.gdshader")
    asphalt.set_shader_parameter("stone",load("res://Bund_asphalt_02_diff.jpg"))
    asphalt.set_shader_parameter("bump",load("res://Bund_asphalt_02_nor_gl.jpg"))
    var groups=[[],["Glass"],["Blue","Pewter","Ocean","Cloud"],["Ivory","Bone","Marl","Belfry","Linen"],["Garnet","Lilac","Pink","Rose"],["Pearl"],["Hedge","Sage","Planter"]]
    var cache={}
    for part in city.find_children("*","MeshInstance3D",true,false):
        var m=part.get_active_material(0) as StandardMaterial3D
        if not m:continue
        var id=m.resource_name
        if id=="Tarmac":
            part.material_override=asphalt
        if id in ["Bulb","Cafe"]:
            if m not in fixtures:fixtures.append(m)
        var far_block:bool="Lujiazui" in part.name
        if far_block and id in ["Shale","Marl","Grey","Steel"]:id="Pewter"
        for i in range(1,groups.size()):
            if id not in groups[i]:continue
            var token:String=id+("_far" if far_block else "")
            if not cache.has(token):
                var mat:=ShaderMaterial.new()
                mat.shader=load("res://Waterfront.gdshader")
                mat.set_shader_parameter("pigment",m.albedo_color)
                mat.set_shader_parameter("kind",i)
                mat.set_shader_parameter("distant",far_block)
                if i==6:mat.set_shader_parameter("foliage",load("res://Bund_lane3leaf.png"))
                cache[token]=mat
                windows.append(mat)
            part.material_override=cache[token]
    add_child(lamp_root)
    add_child(bridge_root)
    for j in 6:
        var lamp:=OmniLight3D.new()
        lamp.light_color=Color("ffcb89") if j%2==0 else Color("ffddad")
        lamp.omni_range=17.5
        lamp.omni_attenuation=1.28
        lamp.light_specular=0.8
        lamp.shadow_enabled=false
        add_child(lamp)
        lamps.append(lamp)
    for s in [-1,1]:
        var beam:=SpotLight3D.new()
        beam.position=Vector3(0.704*s,0.547,-2.08)
        beam.rotation=Vector3(-0.091,-s*0.037,0)
        beam.light_color=Color("d6eaff")
        beam.spot_range=53.0
        beam.spot_angle=22
        beam.spot_angle_attenuation=1.4
        beam.spot_attenuation=0.70
        car.add_child(beam)
        beams.append(beam)
        add_glow(car,[Vector3(.703*s,.59,-2.11)],Vector3(.55,.77,1.0),1.75)
        add_glow(car,[Vector3(.64*s,.621,2.235)],Vector3(1.0,.02,.008),1.18)
    var mm:=MultiMesh.new()
    mm.transform_format=MultiMesh.TRANSFORM_3D
    mm.use_custom_data=true
    var ribbon:=QuadMesh.new()
    var shader:=ShaderMaterial.new()
    shader.shader=load("res://Rain.gdshader")
    ribbon.material=shader
    mm.mesh=ribbon
    mm.instance_count=7500
    var rng:=RandomNumberGenerator.new()
    rng.seed=594
    for i in mm.instance_count:
        mm.set_instance_transform(i,Transform3D.IDENTITY)
        mm.set_instance_custom_data(i,Color(rng.randf(),rng.randf(),rng.randf(),rng.randf()))
    drops.multimesh=mm
    drops.custom_aabb=AABB(Vector3(-14,-14,-14),Vector3(28,28,28))
    drops.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(drops)

func add_glow(parent,points,tint:Vector3,diameter:float):
    var effect:=ShaderMaterial.new()
    effect.shader=load("res://Halo.gdshader")
    effect.set_shader_parameter("tint",tint)
    halos.append(effect)
    var sprite:=QuadMesh.new()
    sprite.size=Vector2.ONE*diameter
    sprite.material=effect
    var cloud:=MultiMeshInstance3D.new()
    var mm:=MultiMesh.new()
    mm.transform_format=MultiMesh.TRANSFORM_3D
    mm.mesh=sprite
    mm.instance_count=points.size()
    for i in points.size():
        mm.set_instance_transform(i,Transform3D(Basis.IDENTITY,points[i]))
    cloud.multimesh=mm
    cloud.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    parent.add_child(cloud)

func apply(hour:float, intensity:float, moisture:float):
    calendar=fposmod(hour,24.0)
    rain=clampf(intensity,0,1)
    wet=clampf(moisture,0,1)
    var daylight:=smoothstep(4.65,6.5,calendar)*(1.0-smoothstep(17.5,19.35,calendar))
    night=1-daylight
    var amber:float=1.0-smoothstep(0.1,2.85,minf(absf(calendar-6.0),absf(calendar-17.9)))
    var clouds:float=rain*0.93
    # At 10:00 in clear air, the original daylight is the calibration point.
    var clear:float=(1.0-amber)*(1.0-night)*(1.0-rain)
    var warm=Color("ffebd4").lerp(Color("ffbb86"),amber).lerp(Color("c4d6f1"),clouds)
    sun.light_color=warm.lerp(Color("98b9ff"),night)
    sun.light_energy=lerpf(2.42-amber*.56,0.57,night)*(1.0-0.69*clouds)
    var ray:=Vector3(lerpf(-.82,.82,smoothstep(11,17,calendar)),-1.04+0.72*amber,-.53)
    fill.light_energy=lerpf(.37,.72,night)
    sun.look_at(ray)
    sun.shadow_enabled=night<0.94 and clouds<0.79
    env.ambient_light_color=Color("808caa").lerp(Color("efb69a"),amber*0.45).lerp(Color("687aba"),night)
    env.ambient_light_energy=lerpf(.93+clouds*.22,.91,night)
    env.tonemap_exposure=lerpf(.85,1.13,night)
    env.fog_density=.00049+.0013*clouds+.00018*amber
    env.fog_light_color=Color("bacfe3").lerp(Color("ffb58b"),amber).lerp(Color("27365c"),night)
    env.fog_light_energy=1.0-night*.46
    env.fog_aerial_perspective=.32-.20*night
    env.glow_intensity=.13+night*.42
    env.glow_bloom=.055+night*.026
    if clear>0.0:
        sun.light_color=sun.light_color.lerp(Color(1.0,.921,.808),clear)
        sun.light_energy=lerpf(sun.light_energy,3.2,clear)
        ray.y=lerpf(ray.y,-.99,clear)
        sun.look_at(ray)
        env.ambient_light_color=env.ambient_light_color.lerp(Color(.455,.516,.622),clear)
        env.ambient_light_energy=lerpf(env.ambient_light_energy,1.03,clear)
        env.tonemap_exposure=lerpf(env.tonemap_exposure,.96,clear)
        env.fog_density=lerpf(env.fog_density,.00052,clear)
        env.fog_light_color=env.fog_light_color.lerp(Color(.72,.81,.89),clear)
        env.fog_light_energy=lerpf(env.fog_light_energy,1.05,clear)
        env.fog_aerial_perspective=lerpf(env.fog_aerial_perspective,.36,clear)
        fill.light_energy=lerpf(fill.light_energy,.25,clear)
    var key=Vector3(amber,night,clouds)
    if old_sky.distance_to(key)>(.021 if cpu else .012) or key==Vector3.ZERO and old_sky!=key:
        sky.set_shader_parameter("evening",amber)
        sky.set_shader_parameter("night",night)
        sky.set_shader_parameter("storm",clouds)
        sky.set_shader_parameter("sun_dir",-ray.normalized())
        old_sky=key
    asphalt.set_shader_parameter("wet",wet)
    asphalt.set_shader_parameter("night",night)
    for mat in windows:mat.set_shader_parameter("night",night)
    for bulb in fixtures:bulb.emission_energy_multiplier=lerpf(.74,4.2,night)
    for mat in halos:mat.set_shader_parameter("brightness",night+rain*.25)
    for beam in beams:
        beam.visible=night+rain>.025
        beam.light_energy=13.4*night+3.1*rain
    drops.visible=rain>0.01
    drops.multimesh.mesh.material.set_shader_parameter("amount",rain)

func follow(car:Node3D,camera:Camera3D,seconds:float,v:float,high:bool):
    if drops.visible:
        drops.position=camera.position
        var mat=drops.multimesh.mesh.material
        mat.set_shader_parameter("seconds",seconds)
        mat.set_shader_parameter("drift",-car.basis.z*v)
        mat.set_shader_parameter("to_car",car.global_transform.affine_inverse())
    lamp_root.visible=not high
    bridge_root.visible=high
    var p:=car.position-car.basis.z*9.0
    var changed:=last_light.distance_to(p)>4 or old_street!=int(high)
    if changed and (night+rain>0.01):
        var points=elevated_points if high else bund_points
        var nearby=[]
        for a in points:
            if a.distance_squared_to(p)<87*87:nearby.append(a)
        nearby.sort_custom(func(a,b):return a.distance_squared_to(p)<b.distance_squared_to(p))
        for i in lamps.size():
            var lamp=lamps[i]
            lamp.position=(nearby[i] if i<nearby.size() else p+Vector3(0,1000,0))-Vector3.UP*.52
            lamp.light_color=Color("ffdba1") if not high else Color("ffead4")
        last_light=p
        old_street=int(high)
    for lamp in lamps:
        lamp.visible=night+rain>0.01
        lamp.light_energy=9.1*night+1.3*rain
