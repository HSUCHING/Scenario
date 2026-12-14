extends "res://Winter.gd"
## A self-contained stretch from the Huaihai junction. Distances parallel the camera rail.
var surfaces := {}
var typeface := SystemFont.new()
var plants:=[]
func setup(city:Node3D,asphalt:ShaderMaterial):
    rng.seed=192412
    typeface.font_names=["Noto Serif CJK SC","Songti SC","Microsoft YaHei"]
    typeface.font_weight=600
    var houses:Node3D=load("res://Wukang.glb").instantiate()
    add_child(houses)
    for piece in houses.find_children("*","MeshInstance3D",true,false):
        var mat:StandardMaterial3D=piece.get_active_material(0)
        var key:String=mat.resource_name.trim_prefix("WK_")
        if key=="Road":
            piece.material_override=asphalt
            continue
        piece.lod_bias=2.3
        if key in ["Brick","Brick2","Glazing","Stone","Buff","Taupe","Wall","Coral","Trim"]:
            if not surfaces.has(key):
                var effect:=ShaderMaterial.new()
                effect.shader=preload("res://Normandie.gdshader")
                var mode=1 if key.begins_with("Brick") else (3 if key=="Glazing" else (2 if key=="Stone" else 4))
                effect.set_shader_parameter("kind",mode)
                effect.set_shader_parameter("body",mat.albedo_color)
                effect.set_shader_parameter("brick",preload("res://Bund_red_brick_03_diff.jpg"))
                effect.set_shader_parameter("stone",preload("res://Bund_granite_tile_diff.jpg"))
                effect.set_shader_parameter("grooves",preload("res://Bund_red_brick_03_nor_gl.jpg"))
                surfaces[key]=effect
            piece.material_override=surfaces[key]
        elif key=="Pavement":
            mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
            mat.albedo_color=Color("b5ada4")
    lights.shader=preload("res://Festive.gdshader")
    add_child(decorations)
    for side in [-1,1]:
        for j in range(-5,45):
            var d:=j*10.83+4
            if side<0 and d>22 and d<107:continue
            if side>0 and d>7 and d<71:continue
            var loc:=Vector3(side*9.77,.149,184.-d)
            plants.append(loc)
            if j%2==0 or d<150:
                for k in 86:
                    var a:=k*TAU/11.
                    bulb(loc+Vector3(.24*cos(a),k*.044,.24*sin(a)),.035,Color(1.,.56,.16))
        for j in range(20,420,26):
            if side<0 and j in [46,72]:continue
            var center=Vector3(side*8.88,4.4,184-j)
            for k in 33:
                var a:=k*TAU/33.
                var d:=Vector3(0,cos(a),sin(a))
                instance("fir",center+d*.56,Vector3(.29,.35,.39),Basis(Vector3.RIGHT,a))
                bulb(center+d*.56+Vector3.LEFT*side*.141,.043,Color(1,.59,.14))
            for b in [-1.,1.]:
                instance("ruby",center+Vector3(-side*.18,-.45,b*.20),Vector3(.27,.31,.54),Basis(Vector3.RIGHT,b*.45))
    for pos in [Vector3(-16.5,.15,125.1),Vector3(-10.88,.15,108.),Vector3(-10.9,.15,85.),Vector3(11.1,.15,69.1),Vector3(-11.5,.15,-49.2),Vector3(11.4,.15,-98.),Vector3(-11.2,.15,-144.)]:
        fir(pos,6.85 if pos.z>120 else 4.42)
    for j in range(26):
        var s:=67.+4.5*j
        for k in range(23):
            var u:=k/23.
            var pos:=Vector3(-12.51,5.86-.52*sin(PI*u),184.-s-4.5*u)
            bulb(pos,.053,Color(1,.51,.11) if k%4 else Color(1,.16,.028))
        if j%2==0:star(Vector3(-12.47,5.09,184.-s-2.25),.32)
    for j in range(10):
        plants.append(Vector3(-26.-j*3.,.149,127.-j*6.5))
    for j in range(9):plants.append(Vector3(-23.3-j*7.47,.149,138.46-j*4.43))
    for j in range(4):plants.append(Vector3(-18.2-j*6.6,.149,153.44+j*3.27))
    grove(city)
    finish()
    placard("武 康 大 楼",Vector3(-16.28,5.88,122.89),.42,.34,Color("38271f"))
    placard("WUKANG  MANSION   ·   1924",Vector3(-16.26,5.64,122.91),.42,.114,Color("39281c"))
    var names=["书    房","BOULANGERIE","花   店","茶    室","CAFÉ   1924","画    廊"]
    for j in range(18):
        var d:=2.+25.44*j
        for side in [-1,1]:
            if side<0 and d>22 and d<196:continue
            placard(names[posmod(j+side,6)],Vector3(side*13.86,3.66,184.-d+2.14),-side*PI/2,.39,Color("ffe5b0"))
    print("WUKANG ",houses.get_child_count()," groups, ",plants.size()," trees")
func placard(words:String,p:Vector3,angle:float,h:float,tint:Color):
    var label:=Label3D.new()
    label.font=typeface
    label.font_size=76
    label.pixel_size=h/76.
    label.text=words
    label.outline_size=0
    label.modulate=tint
    label.position=p
    label.rotation.y=angle
    label.double_sided=false
    label.shaded=true
    label.visibility_range_end=91.
    add_child(label)
func grove(city:Node3D):
    for i in plants.size():
        var angle:=rng.randf_range(0.,TAU)
        var stretch:=rng.randf_range(.43,.62)
        var index:=1+rng.randi_range(0,1)
        for part in ["bark","leaf"]:
            var original=city.find_child("lane"+str(index)+part,true,false) as MeshInstance3D
            var tree:=MeshInstance3D.new()
            tree.mesh=original.mesh
            tree.position=plants[i]
            tree.rotation.y=angle
            tree.scale=Vector3.ONE*stretch
            tree.visibility_range_end=142.
            tree.visibility_range_end_margin=15.
            if part=="leaf":
                var leaf:StandardMaterial3D=original.get_active_material(0).duplicate()
                leaf.albedo_color=Color(["e29e5e","cf9b52","c97d43","cebb7e","a4aa75"][i%5])
                leaf.backlight=Color(.24,.13,.039)
                tree.material_override=leaf
            add_child(tree)
func glow(night:float,t:float):
    lights.set_shader_parameter("seconds",t)
    lights.set_shader_parameter("night",1.18+.43*night)
    for m in surfaces.values():m.set_shader_parameter("night",night)
