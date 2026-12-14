extends Node3D
# Distances are metres along the centreline. Heading is relative to its tangent.
const LENGTH := 368.0
const RADIUS := 40.0
const BEND := RADIUS * PI
const HALF := LENGTH+BEND
const LAP := HALF*2.0
const START := 28.0
const FRAMES := 1800
const FPS := 60.0
var vehicle: Node3D
var camera := Camera3D.new()
var wheels: Array[Node3D] = []
var steering: Node3D
var tail: StandardMaterial3D
var wheelbase := 2.705
var spin := 0.0
var steering_base: Basis
var meter := START
var side := 2.2
var speed := 0.0
var slip := 0.0
var steer := 0.0
var yaw := 0.0
var drive_time := 0.0
var timer := 0.0
var best := 0.0
var laps := 0
var result := 0.0
var flash := 0.0
var brake := false
var pause_drive := false
var demonstration := false
var hide_ui := false
var cam_index := 0
var orbit := 0.0
var rise := 0.0
var hold := false
var arg := OS.get_cmdline_user_args()
var capture := "film" in arg or "survey" in arg
var testing := "check" in arg
var guided_test := "controls" in arg
var frame := 0
var target_frames := [0,105,191,192,256,323,330,366,398,440,456,493,552,583,610,617,618,654,770,807,890,948,955,1040,1192,1242,1345,1440,1555,1560,1660,1799]
var warmup := 14
var demo_time := 0.0
var done := false
var out_path := ProjectSettings.globalize_path("res://../review/")
var layer := CanvasLayer.new()
var ui := Control.new()
var motor := AudioStreamPlayer.new()
var exhaust: AudioStreamGeneratorPlayback
var engine_sound:=preload("res://DriveSound.gd").new()
var rpm := 900.0
var gear := 1
var gas := false
var style_font := SystemFont.new()
var digits := SystemFont.new()
var distance_record := 0.0
var prev_shot := -1
var cut_age := 0.0
var test_state := 0
var rivals: Array[Node3D] = []
var rivals_wheels := []
var trace: FileAccess
var views: FileAccess
var probe: ReflectionProbe
const Tour = preload("res://Tour.gd")
var weather = preload("res://Weather.gd").new()
var freeway
var bund: Node3D
var road_id := 0
var wukang:Node3D
var high := false
var track
var driver_head: MeshInstance3D
var driver_body: MeshInstance3D
var blink_shape: int
const BLINKS := [2.38, 6.66, 12.04, 15.71, 21.8, 25.02, 29.8]
var arms: MeshInstance3D
var left_hand := -1
var right_hand := -1
var cabin := false
var muted := false
var weather_mode := 0
var hour_mode := 1
var target_rain := 0.0
var landmarks = preload("res://Landmarks.gd").new()
var winter = preload("res://Winter.gd").new()
var saved_climate:=Vector3.ZERO
var scene_time := 0.0
var tour := "tour" in arg
var cpu := "software" in arg
var tour_fps := 24
var last_frame := 0
var picks := PackedInt32Array()
var trip: FileAccess
var timetable := [6.0,10.0,17.9,20.0,23.5]
var dash: Label3D
var last_speed := -1
var finished := false
var cycle := false
var canopy = preload("res://SoftTop.gd").new()
var long_demo := false

func _ready():
    var city: Node3D = load("res://Bund.glb").instantiate()
    bund=city
    add_child(city)
    if cpu:
        RenderingServer.directional_shadow_atlas_set_size(1536,true)
        get_viewport().msaa_3d=Viewport.MSAA_2X if "still" in arg else Viewport.MSAA_DISABLED
    if tour:
        capture=true
        warmup=3
        frame=int(arg[arg.find("tour")+1])
        last_frame=int(arg[arg.find("tour")+2])
        tour_fps=int(arg[arg.find("tour")+3])
        if "pick" in arg:
            for number in arg[arg.find("pick")+1].split(","):picks.append(int(number))
            frame=picks[0]
        out_path+="tour/" if "pick" in arg else ("winter-preview/production/" if "preview" in arg else "production/")
        DirAccess.make_dir_recursive_absolute(out_path)
        trip=FileAccess.open(out_path+"sound_%06d.csv"%frame,FileAccess.WRITE)
    for item in city.find_children("*","MeshInstance3D",true,false):
        var surf: StandardMaterial3D = item.get_active_material(0)
        if not surf: continue
        if "leaf" in surf.resource_name.to_lower():
            surf.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
            surf.alpha_scissor_threshold = 0.34
            surf.cull_mode = BaseMaterial3D.CULL_DISABLED
            surf.backlight_enabled = true
            surf.backlight = Color(0.13,0.165,0.053)
            surf.roughness = 0.77
            item.visibility_range_end = 192.0
            item.visibility_range_end_margin = 12.0
            item.lod_bias = 0.8 if cpu else 4.0
            if cpu:item.visibility_range_end=94.0
        if "bark" in surf.resource_name.to_lower():
            item.visibility_range_end=94.0 if cpu else 192.0
            item.visibility_range_end_margin=12.0
        if surf.resource_name=="Tarmac":
            surf.albedo_color = Color(0.78,0.81,0.88)
            surf.roughness = 0.73
        if surf.resource_name in ["Glass","Ink","Ocean","Blue"]:
            surf.metallic = 0.32
            surf.roughness = 0.285
        if surf.albedo_texture:
            surf.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
    var world := WorldEnvironment.new()
    var env := Environment.new()
    world.environment = env
    env.background_mode = Environment.BG_SKY
    env.sky = Sky.new()
    var sky := ShaderMaterial.new()
    env.sky.sky_material = sky
    env.sky_rotation = Vector3(0,0.4,0)
    env.background_energy_multiplier = 1.15
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_energy = 1.03
    env.ambient_light_sky_contribution = 0.0
    env.ambient_light_color = Color(0.455,0.516,0.622)
    env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
    env.tonemap_mode = Environment.TONE_MAPPER_ACES
    env.tonemap_exposure = 0.96
    env.tonemap_white = 5.5
    env.ssao_enabled = true
    env.ssao_radius = 1.33
    env.ssao_intensity = 2.0
    env.ssao_power = 1.25
    env.ssao_light_affect = 0.38
    env.glow_enabled = not cpu
    env.glow_intensity = 0.13
    env.glow_bloom = 0.055
    env.glow_hdr_threshold = 1.54
    env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
    env.fog_enabled = true
    env.fog_density = 0.00052
    env.fog_light_color = Color(0.72,0.81,0.89)
    env.fog_light_energy = 1.05
    env.fog_sky_affect = 0.085
    env.fog_aerial_perspective = 0.36
    add_child(world)
    var sunshine := DirectionalLight3D.new()
    sunshine.light_energy = 3.20
    sunshine.light_color = Color(1.0,0.921,0.808)
    sunshine.light_angular_distance = 0.35
    sunshine.shadow_enabled = true
    sunshine.shadow_blur = 1.0
    sunshine.shadow_normal_bias = 0.46
    sunshine.shadow_bias = 0.048
    sunshine.directional_shadow_max_distance = 146
    sunshine.directional_shadow_blend_splits = true
    sunshine.directional_shadow_split_1 = 0.08
    sunshine.directional_shadow_split_2 = 0.225
    sunshine.directional_shadow_split_3 = 0.54
    if cpu:
        sunshine.directional_shadow_mode=DirectionalLight3D.SHADOW_ORTHOGONAL
        sunshine.directional_shadow_max_distance=41
    add_child(sunshine)
    sunshine.look_at(Vector3(-0.82,-0.99,-0.53))
    vehicle = load("res://car.glb").instantiate()
    add_child(vehicle)
    for key in ["WheelFL","WheelFR","WheelRL","WheelRR"]:
        wheels.append(vehicle.find_child(key,true,false))
    steering = vehicle.find_child("Steering",true,false)
    steering_base = steering.basis
    for item in vehicle.find_children("*","MeshInstance3D",true,false):
        item.layers = 2
        item.lod_bias = 14.0
        for j in item.mesh.get_surface_count():
            var m: StandardMaterial3D = item.get_active_material(j)
            if not m: continue
            if "Rosso" in m.resource_name:
                m.clearcoat_enabled = true
                m.clearcoat = 0.96
                m.clearcoat_roughness = 0.078
                m.roughness = 0.204
                m.metallic = 0.46
                m.albedo_color = Color("be162c")
            if "Stop LED" in m.resource_name: tail = m
            if "Windshield" in m.resource_name:
                m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
                m.albedo_color.a = 0.16
                m.roughness = 0.12
                item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    var shade := MeshInstance3D.new()
    var plane := PlaneMesh.new()
    plane.size = Vector2(3.7,6.11)
    var ao := ShaderMaterial.new()
    ao.shader=Shader.new()
    ao.shader.code="shader_type spatial; render_mode unshaded,blend_mix,depth_draw_never,cull_disabled; void fragment(){vec2 d=abs(UV*2.0-1.0);float s=pow(pow(d.x*1.28,5.0)+pow(d.y*1.105,5.0),0.2); ALBEDO=vec3(0.004,0.0045,0.008); ALPHA=0.91*(1.0-smoothstep(.48,1.02,s));}"
    plane.material=ao
    shade.mesh=plane
    shade.layers=2
    shade.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    vehicle.add_child(shade)
    shade.position.y=.037
    for i in 3:
        var actor := vehicle.duplicate() as Node3D
        add_child(actor)
        var axle := []
        for key in ["WheelFL","WheelFR","WheelRL","WheelRR"]:
            axle.append(actor.find_child(key,true,false))
        rivals_wheels.append(axle)
        for piece in actor.find_children("*","MeshInstance3D",true,false):
            piece.lod_bias = 0.75
            for j in piece.mesh.get_surface_count():
                var m := piece.get_active_material(j) as StandardMaterial3D
                if m and "Rosso" in m.resource_name:
                    var paint := m.duplicate() as StandardMaterial3D
                    paint.albedo_color = [Color("aab6c1"),Color("135549"),Color("244162")][i]
                    piece.set_surface_override_material(j,paint)
        rivals.append(actor)
    probe = ReflectionProbe.new()
    probe.size = Vector3(65,35,105)
    probe.origin_offset = Vector3(0,-7.3,0)
    probe.cull_mask = 1
    probe.reflection_mask = 2
    probe.max_distance = 260
    probe.enable_shadows = true
    probe.box_projection = true
    probe.intensity = 0.74
    probe.visible=not cpu
    add_child(probe)
    add_child(motor)
    setup_driver()
    canopy.attach([vehicle]+rivals)
    add_child(weather)
    weather.configure(env,sunshine,city,vehicle,cpu)
    city.add_child(landmarks)
    if "baseline" not in arg:landmarks.build(city)
    if "baseline" not in arg:
        city.add_child(winter)
        winter.build(city)
    for i in 38:
        for s in [-1,1]:weather.bund_points.append(point((i+.4)*LAP/38,s*8.69,7.52))
    weather.add_glow(weather.lamp_root,weather.bund_points,Vector3(1.0,.62,.28),6.0)
    weather.apply(timetable[hour_mode],0,0)
    probe.position = point(START,2,8.5)
    camera.near = 0.043
    camera.far = 1360
    add_child(camera)
    camera.current = true
    style_font.font_names = ["Avenir Next","Helvetica Neue","Arial"]
    style_font.font_weight = 600
    digits.font_names = ["Menlo","SF Mono","monospace"]
    add_child(layer)
    layer.add_child(ui)
    ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    ui.draw.connect(paint_hud)
    if tour:
        ui.visible=false
        Tour.sample(self,frame/float(tour_fps))
    elif capture:
        if "film" in arg:
            get_window().content_scale_size=Vector2i(2560,1440)
            get_window().content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
            get_window().content_scale_aspect=Window.CONTENT_SCALE_ASPECT_KEEP
        get_viewport().msaa_3d=Viewport.MSAA_4X
        get_viewport().screen_space_aa=Viewport.SCREEN_SPACE_AA_FXAA
        ui.visible = false
        if "film" in arg:
            out_path = ProjectSettings.globalize_path("res://../film/frames/")
            DirAccess.make_dir_recursive_absolute(out_path)
            trace = FileAccess.open(out_path+"motion.csv",FileAccess.WRITE)
            views = FileAccess.open(out_path+"views.csv",FileAccess.WRITE)
        if "survey" in arg: frame = target_frames[0]
        if "resume" in arg: frame = int(arg[arg.find("resume")+1])
        film_frame(frame)
    else:
        best = load_best()
        pose()
        view(1.0,true)
        if not testing:
            var stream := AudioStreamGenerator.new()
            stream.mix_rate = engine_sound.RATE
            stream.buffer_length = 0.16
            motor.stream = stream
            motor.play()
            exhaust = motor.get_stream_playback()
    if not tour:update_scene(0)
    print("STAGE ready. ",arg," wheels ",wheels.size()," / ",vehicle.name)

func point(d: float,x: float=0,h: float=0) -> Vector3:
    if road_id==3:return Vector3(x,h,184.-d)
    if high:return track.pos(d,x,h)
    d=fposmod(d,LAP)
    var s:=1.0
    if d>=HALF:
        d-=HALF
        s=-1.0
    if d<LENGTH:
        return Vector3(-RADIUS+s*(RADIUS+x),h,s*(LENGTH/2.0-d))
    var a:=(d-LENGTH)/RADIUS
    return Vector3(-RADIUS+s*(RADIUS+x)*cos(a),h,-s*(LENGTH/2+(RADIUS+x)*sin(a)))

func angle(d: float) -> float:
    if road_id==3:return 0.
    if high:return track.heading(d)
    d=fposmod(d,LAP)
    return (PI if d>=HALF else 0.0)+clampf((fposmod(d,HALF)-LENGTH)/RADIUS,0,PI)

func curve(d: float) -> float:
    if road_id==3:return 0.
    if high:return track.curvature(d)
    return 1.0/RADIUS if fposmod(d,HALF)>=LENGTH else 0.0

func pose():
    vehicle.position = point(meter,side,0.006)
    vehicle.rotation = Vector3(-0.008 if brake else 0.0,angle(meter)+yaw,-steer*0.018)
    for i in 4:
        wheels[i].basis = Basis(Vector3.UP,steer if i<2 else 0.0)*Basis(Vector3.RIGHT,-spin)
    steering.basis = steering_base*Basis(Vector3.BACK,steer*6.0)
    var hand_angle:=clampf(steer*12.0,-1,1)
    arms.set_blend_shape_value(left_hand,maxf(0,hand_angle))
    arms.set_blend_shape_value(right_hand,maxf(0,-hand_angle))
    if tail: tail.emission_energy_multiplier=5.1 if brake else 1.25
    if (probe.position-vehicle.position).length()>35.0:
        probe.position = point(meter+5,side,8.5)
    for i in rivals.size():
        var time := drive_time
        var d: float = [119.0+time*15.7,89.0-time*10.0,493.0-time*12.5][i]
        var x: float = [5.35,-2.32,-5.32][i]
        var actor: Node3D = rivals[i]
        if high:
            # Cruise in adjoining lanes. In a cinematic take avoid crossing the camera.
            var pace:float=[16.4,19.7,23.6][i]
            var lead:float=[74.0,139.0,258.0][i]
            d=START+lead+time*pace
            if tour or long_demo:
                d=meter+[41,85,139][i]+sin(time*.23+i)*14.0
            x=track.lane(d,i%2)
            if d>track.length-3:
                actor.visible=false
                continue
        elif road_id==3:
            d=meter+66.+9.*sin(time*.2) if i==0 else [0.,321.,612.][i]-10.*time
        elif tour or long_demo:
            if i==0:d=meter+48+12*sin(time*.2)
            elif drive_time>=94.:d=40.+[0.,182.,316.][i]-10.*(drive_time-94.)
            else:d=meter+[0,179,218][i]-(speed+10)*cut_age
        actor.position=point(d,x,0.006)
        actor.visible=actor.position.distance_to(vehicle.position)<203
        actor.rotation.y=angle(d)+(PI if i>0 and not high else 0.0)
        for wheel in rivals_wheels[i]:
            wheel.rotation.x=-absf(d-[119,89,493][i])/.351
        if not capture and not demonstration and not long_demo and actor.visible and absf(d-meter if high else wrapf(d-meter,-LAP/2,LAP/2))<4.52 and absf(side-x)<1.95:
            speed=clampf(speed*0.68,0,8)
            side=clampf(x+(1.98 if side>x else -1.98),-6.34,6.34)
            flash=0.32

func view(dt: float,snap: bool=false):
    cockpit(cam_index==1)
    var a := angle(meter)+yaw*.64
    var body := vehicle.global_transform
    var where: Vector3
    var aim: Vector3
    var field := 56.0
    if cam_index==1:
        where=body*Vector3(-.395,1.079,.524)
        aim=body*Vector3(-.395,.033,-7)
        field=68.0
        snap=true
    elif cam_index==2:
        where=body*Vector3(.0,1.03,-.47)
        aim=body*Vector3(0,.43,-12)
        field=60.0
        snap=true
    else:
        var back:=7.23 if cam_index==0 else 5.61
        var height:=2.55 if cam_index==0 else 1.18
        var basis_track := Basis(Vector3.UP,a+orbit)
        where=vehicle.position+basis_track*Vector3(0,height+rise,back+speed*.019)
        aim=vehicle.position+basis_track*Vector3(0,1.07,-2.91 if cam_index==0 else -1.09)
        field=(51.5 if cam_index==0 else 44.0)+minf(7,speed*.2)
    camera.position=where if snap else camera.position.lerp(where,1-exp(-dt*16.0))
    camera.look_at(aim)
    camera.fov=field

func restart():
    meter=START
    side=track.lane(START,1) if high else 2.2
    finished=false
    if long_demo:weather.apply(saved_climate.x,saved_climate.y,saved_climate.z)
    long_demo=false
    speed=0
    drive_time=0
    yaw=0
    slip=0
    steer=0
    spin=0
    timer=0
    laps=0
    result=0
    distance_record=0
    flash=0
    pause_drive=false
    demonstration=false
    demo_time=0.0
    brake=false
    orbit=0
    rise=0
    pose()
    view(0,true)

func _input(event):
    if capture or testing:return
    if event is InputEventKey and event.pressed and not event.echo:
        match event.keycode:
            KEY_C:
                cam_index=(cam_index+1)%4
                orbit=0
                rise=0
                view(0,true)
            KEY_R:restart()
            KEY_P,KEY_ESCAPE:pause_drive=not pause_drive
            KEY_H:hide_ui=not hide_ui
            KEY_M:
                muted=not muted
                motor.volume_db=-80 if muted else 0
            KEY_T:
                cycle=false
                hour_mode=(hour_mode+1)%timetable.size()
                weather.apply(timetable[hour_mode],weather.rain,weather.wet)
            KEY_Y:cycle=not cycle
            KEY_G:
                weather_mode=(weather_mode+1)%3
                target_rain=[0.0,0.48,1.0][weather_mode]
            KEY_K:
                select_road(0 if road_id==3 else 3)
                restart()
            KEY_V:
                select_road((road_id+1)%3)
                restart()
            KEY_F8:
                var was_playing=long_demo
                if not was_playing:saved_climate=Vector3(weather.calendar,weather.rain,weather.wet)
                select_road(0)
                restart()
                long_demo=not was_playing
            KEY_TAB:
                select_road(0)
                if demonstration: restart()
                else:
                    restart()
                    demonstration=true
            KEY_F:
                DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
    if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
        hold=event.pressed
    if event is InputEventMouseMotion and hold:
        orbit-=event.relative.x*.006
        rise=clampf(rise+event.relative.y*.012,-.44,3.55)

func drive(dt: float):
    if finished:return
    var grip:float=1.0-.24*weather.wet
    var accel := Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)
    var slow := Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN)
    var turn := float(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))-float(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT))
    var hand := Input.is_key_pressed(KEY_SPACE)
    if testing:
        accel = drive_time<5.0 or (drive_time>6.0 and speed<20)
        slow = drive_time>=5.0 and drive_time<=6.0
        turn = 0.38 if drive_time<0.5 else (-.31 if drive_time<1.0 else 0.0)
    if not hold:
        orbit=lerpf(orbit,0,1-exp(-dt*4.5))
        rise=lerpf(rise,0,1-exp(-dt*4.5))
    brake=slow or hand
    gas=accel and not brake
    if drive_time>0 or accel or slow:
        drive_time+=dt
        timer+=dt
    if hand:speed=move_toward(speed,0,dt*16*grip)
    elif slow:speed=move_toward(speed,-7.0,dt*grip*(13.7 if speed>0 else 3.9))
    elif accel:speed=move_toward(speed,55.0,dt*(8.45-absf(speed)*.114))
    else:speed=move_toward(speed,0.0,dt*(1.53+speed*speed*.0014))
    var force:=clampf(turn,-1,1)
    var radius:=curve(meter)
    var assist:=atan(wheelbase*radius/(1+side*radius))
    var target:=assist+force*(.43/(1+speed*speed*.0058))
    steer=move_toward(steer,target,dt*1.5)
    var rate:=speed*tan(steer)/wheelbase
    var lateral:=clampf(rate*speed,-17.0*grip,17.0*grip)
    if absf(speed)>.1: rate=lateral/speed
    slip=lerpf(slip,rate,1-exp(-dt*(5 if hand else 14)))
    var travel:=speed*dt*cos(yaw)/(1+radius*side)
    yaw=clampf(yaw+slip*dt-travel*radius,-.85,.85)
    yaw*=exp(-dt*(.75 if hand else (2.87 if absf(force)<.04 else 1.27)))
    side-=speed*dt*sin(yaw)
    var edges:Vector2=track.limits(meter) if high else Vector2(7.6,7.6)
    if side<1.26-edges.x or side>edges.y-1.26:
        side=clampf(side,1.29-edges.x,edges.y-1.29)
        yaw=signf(side)*.065
        speed*=.67
        flash=.36
    meter+=travel
    spin+=speed*dt/.351
    distance_record=maxf(distance_record,meter-START)
    if road_id==3:
        if meter>=440.:
            finished=true
            speed=0.
        if meter<6.:speed=maxf(0.,speed)
        meter=clampf(meter,6.,440.)
    elif high:
        if meter>=track.length-6:
            finished=true
            speed=0
        if meter<6:speed=maxf(0,speed)
        meter=clampf(meter,6,track.length-6)
    elif meter>=START+(laps+1)*LAP:
        result=timer
        if best==0 or timer<best:
            best=timer
            if not testing:
                var cfg:=ConfigFile.new()
                cfg.set_value("time","best",best)
                cfg.save("user://bund.ini")
        timer=0
        laps+=1
    rpm=lerpf(rpm,rpm_for(speed),1-exp(-dt*10))
    flash=maxf(0,flash-dt)
    pose()

func rpm_for(v: float) -> float:
    gear=clampi(1+int(absf(v)/10.2),1,6)
    return 910+absf(v)*540/(1+(gear-1)*.94)

func load_best() -> float:
    var cfg:=ConfigFile.new()
    if cfg.load("user://bund.ini")==OK:return float(cfg.get_value("time","best",0.0))
    return 0

func sound():
    if not exhaust:return
    motor.stream_paused=pause_drive
    if pause_drive or muted:return
    var n:=exhaust.get_frames_available()
    if n<=0:return
    var traffic:=Vector2.ZERO
    for other in rivals:
        if not other.visible:continue
        var relative:=vehicle.to_local(other.position)
        var gain:=.105/(1.+relative.length_squared()*.012)
        var pan:=clampf(relative.x*.16,-.88,.88)
        traffic+=Vector2(1.-pan,1.+pan)*gain
    exhaust.push_buffer(engine_sound.block(n,rpm,speed,gas,cabin,weather.rain,weather.wet,high,traffic))

func label(pos: Vector2,txt: String,size: int,clr: Color,mono=false,align=HORIZONTAL_ALIGNMENT_LEFT,w=-1):
    var f=digits if mono else style_font
    ui.draw_string(f,pos+Vector2(1,2),txt,align,w,size,Color(0,0,0,.55))
    ui.draw_string(f,pos,txt,align,w,size,clr)

func clocktext(t: float)->String:
    return "%02d:%02d.%03d"%[int(t/60),int(t)%60,int(t*1000)%1000]

func paint_hud():
    var sz:=ui.size
    var white:=Color(1,.995,.969)
    var mint:=Color(.68,1,.83)
    if long_demo:return
    if high:
        label(Vector2(36,sz.y-8),"© OpenStreetMap contributors  ·  ODbL  ·  www.openstreetmap.org/copyright",15,white)
    var sky_label=["晴","阵雨","大雨"][weather_mode]
    var hour:=int(weather.calendar)
    if not hide_ui and not demonstration:
        label(Vector2(sz.x-398,82),"%02d:%02d    %s    /    %s"%[hour,int(weather.calendar*60)%60,sky_label,"静音" if muted else "原声"],22,white)
    if pause_drive or finished or (drive_time==0 and not demonstration):
        var location=["THE BUND","YAN’AN  /  WEST","YAN’AN  /  EAST","WUKANG"][road_id]
        var y:=sz.y-228
        for i in 330:
            ui.draw_rect(Rect2(0,sz.y-i,sz.x,1.1),Color(.005,.016,.018,.86*pow(1.0-i/330.0,1.28)))
        label(Vector2(76,y+20),"SHANGHAI    /    "+location,19,mint,true)
        label(Vector2(72,y+100),"到达终点   "+clocktext(timer) if finished else ("HUANGPU  GT" if not pause_drive else "PAUSED"),72,white)
        label(Vector2(78,y+150),"W  加速     S  刹车 / 倒车     A D  转向     空格  手刹     C  切换视角     拖动  环视     Tab  演示     P  暂停     R  重置",22,white)
        label(Vector2(78,y+184),"K  武康大楼    V  外滩 / 延安高架双向    T  时段    Y  自动昼夜    G  天气    M  静音    F8  两分钟演示",19,mint)
        return
    if hide_ui or demonstration:return
    var d:=fposmod(meter-START,LAP)
    ui.draw_rect(Rect2(55,55,350,113),Color(.012,.024,.03,.64))
    ui.draw_rect(Rect2(55,55,4,113),mint)
    label(Vector2(81,91),("%s   %05d / %05d m"%["WEST" if road_id==1 else "EAST",int(meter),int(track.length)] if high else "WUKANG  %03d / 440 m"%int(meter) if road_id==3 else "LAP  %02d     %04d / %04d m"%[laps+1,int(d),int(LAP)]),19,mint,true)
    label(Vector2(78,143),clocktext(timer),38,white,true)
    if best>0 and road_id==0:label(Vector2(65,202),"BEST   "+clocktext(best),22,white,true)
    var p:=Vector2(sz.x-178,sz.y-158)
    ui.draw_circle(p,101,Color(.01,.026,.031,.60))
    ui.draw_arc(p,93,PI*.77,PI*2.23,80,Color(1,1,1,.25),5,true)
    ui.draw_arc(p,93,PI*.77,PI*(.77+1.46*rpm/7200.0),80,mint if rpm<6050 else Color.CORAL,6,true)
    label(p+Vector2(-95,18),str(roundi(absf(speed)*3.6)),62,white,true,HORIZONTAL_ALIGNMENT_CENTER,190)
    label(p+Vector2(-95,53),"KM/H   "+("R" if speed<0 else "D"+str(gear)),19,mint,true,HORIZONTAL_ALIGNMENT_CENTER,190)
    var gap:=LENGTH-fposmod(meter,HALF)
    if road_id==0 and gap>0 and gap<maxf(38,speed*3.6):
        label(Vector2(sz.x/2-190,108),"↰   左弯    %d m"%roundi(gap),32,Color(1,.81,.39),false,HORIZONTAL_ALIGNMENT_CENTER,380)
    if flash>0:ui.draw_rect(Rect2(0,0,sz.x,sz.y),Color(1,.17,.03,flash*.56),false,18)
    if result>0 and timer<4:
        label(Vector2(sz.x/2-280,218),"本圈    "+clocktext(result),40,mint,false,HORIZONTAL_ALIGNMENT_CENTER,560)


# Cinematic run. All views use the same moving world, including the cockpit.
func run_distance(t: float) -> float:
    if t<4: return 28+3.5*t+2.05*t*t
    if t<15: return 74.8+(t-4)*19.9
    if t<19: return 293.7+(t-15)*19.9-.675*pow(t-15,2)
    if t<27: return 362.5+(t-19)*14.5
    return 478.5+(t-27)*14.5+1.04*pow(t-27,2)

func run_side(t: float) -> float:
    return 2.05+.34*sin(t*.98)+2.82*smoothstep(7.2,10.4,t)-2.64*smoothstep(12.5,15.8,t)

func film_frame(f: int):
    var t:=f/FPS
    meter=run_distance(t)
    side=run_side(t)
    drive_time=t
    speed=(run_distance(t+.01)-meter)*100.0
    spin=(meter-28+2.23*angle(meter))/.351
    yaw=-atan2((run_side(t+.02)-side)*50,speed)
    brake=t>=15 and t<19
    steer=atan(wheelbase/RADIUS)*(smoothstep(363,373,meter)-smoothstep(488.66,498.66,meter))+.006*sin(t*2.05)+.006*sin(t*4.8)
    pose()
    var shot:=0
    var offset:=Vector3.ZERO
    var aim:=Vector3.ZERO
    var field:=40.0
    var u:=0.0
    if t<3.2:
        u=t/3.2
        offset=Vector3(-3.62+2.77*u,1.03-.32*u,-4.63-.83*u)
        aim=Vector3(0,.67,-.32)
        field=31.0
    elif t<5.4:
        shot=1
        u=(t-3.2)/2.2
        offset=Vector3(.68*(1-u),1.08+1.6*u,5.65+2.82*u)
        aim=Vector3(0,.97+.45*u,-1.57)
        field=42+7*u
    elif t<7.6:
        shot=2
        u=(t-5.4)/2.2
        offset=Vector3(-5.83,.89+.37*u,4.32-3.92*u)
        aim=Vector3(.0,1.98,.08)
        field=47.0
    elif t<10.3:
        shot=9
        u=(t-7.6)/2.7
        offset=Vector3(4.08-1.98*u,.93+.18*u,6.23-1.12*u)
        aim=Vector3(-1.36,2.98-1.07*u,-1.45)
        field=66-3*u
    elif t<13.34:
        shot=3
        u=(t-10.3)/3.04
        offset=Vector3(-.392+.02*sin(PI*u),1.07+.006*cos(t*14),.51+.04*u)
        aim=Vector3(-.36-1.48*sin(PI*u),-.33,-7.5)
        field=67
    elif t<15.9:
        shot=4
        u=(t-13.34)/2.56
        offset=Vector3(1.49+1.88*u,1.35+2.22*u,5.83+1.72*u)
        aim=Vector3(-.5,1.63+.58*u,-1.22)
        field=44.0+u*6
    elif t<19.3:
        shot=5
        u=(t-15.9)/3.4
        offset=Vector3(-1.82+u*2.34,1.39-.46*u,5.65+.22*u)
        aim=Vector3(0,.93,-1.6)
        field=37+u*5
    elif t<22.7:
        shot=6
        u=(t-19.3)/3.4
        offset=Vector3(-.397,1.084+.004*sin(t*15),.533)
        aim=Vector3(-1.23-.83*u,-.05,-8.5)
        field=64
    elif t<26:
        shot=7
        u=(t-22.7)/3.3
        offset=Vector3(-5.9-.18*u,1.12+1.02*u,-4.28+6.63*u)
        aim=Vector3(0,.84,.04)
        field=36
    else:
        shot=8
        u=(t-26)/4
        offset=Vector3(-1.28+1.15*u,1.63+6.9*u*u,6.44+5.73*u*u)
        aim=Vector3(0,1.08,-2.21-2.8*u)
        field=40+14*u
    var tx:=vehicle.global_transform
    camera.position=tx*offset
    camera.look_at(tx*aim)
    camera.fov=field
    if trace: trace.store_line("%d,%.5f,%.4f,%.4f,%d"%[f,speed,meter,side,shot])
    if views:
        var loc:=camera.position
        var dir:Vector3=-camera.basis.z
        views.store_line("%d,%.6f,%.6f,%.6f,%.7f,%.7f,%.7f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f"%[f,loc.x,-loc.z,loc.y,dir.x,-dir.z,dir.y,field,tx.origin.x,-tx.origin.z,tx.origin.y,angle(meter)+yaw,spin,steer,vehicle.rotation.x])
    prev_shot=shot
    cockpit(shot in [3,6])

func _process(delta):
    if done: return
    if tour:
        record_tour()
        return
    if capture:
        if warmup>0:
            warmup-=1
            return
        await RenderingServer.frame_post_draw
        var img:=get_viewport().get_texture().get_image()
        var path:=out_path+("take" if "survey" in arg else "gt")+"%04d.jpg"%frame
        var err:=img.save_jpg(path,.973)
        if err!=OK:
            push_error("Image write failed "+path)
            get_tree().quit(2)
            return
        if frame%30==0 or "survey" in arg: print("SHOT ",frame," ",img.get_size()," ",Time.get_ticks_msec())
        if "survey" in arg:
            target_frames.pop_front()
            if target_frames.is_empty():
                done=true
                get_tree().quit()
                return
            frame=target_frames[0]
            warmup=3
        else:
            frame+=1
            if frame>=FRAMES:
                done=true
                trace.close()
                views.close()
                get_tree().quit()
                return
        film_frame(frame)
        return
    if testing:
        for i in range(3700):
            drive(1.0/60)
            if i in [25,298,358,1291,2450,3699]:
                print("TEST ",i, " m ",meter," v ",speed," x ",side," laps ",laps)
        var ok:=laps>0 and best>0 and absf(side)<=6.35
        for j in 4:
            cam_index=j
            view(.016,true)
            ok=ok and camera.position.is_finite()
        restart()
        print("TEST PASS ",ok," reset ",meter," ",speed)
        get_tree().quit(0 if ok else 2)
        return
    if guided_test:
        frame+=1
        if frame in [30,70,105,140,165,192,216,236,252,280,318,385]:
            var key = {30:KEY_W,70:KEY_A,105:KEY_D,140:KEY_C,165:KEY_C,192:KEY_C,216:KEY_C,236:KEY_P,252:KEY_P,280:KEY_R,318:KEY_TAB,385:KEY_TAB}[frame]
            var e := InputEventKey.new()
            if frame in [105,140,280]:
                e.keycode={105:KEY_A,140:KEY_D,280:KEY_W}[frame]
                e.pressed=false
                Input.parse_input_event(e)
                e=InputEventKey.new()
            e.keycode=key
            e.pressed=true
            Input.parse_input_event(e)
        if frame in [22,65,124,157,187,212,231,246,275,302,371,395]:
            var img:=get_viewport().get_texture().get_image()
            img.save_jpg(out_path+"input%03d.jpg"%frame,.96)
            print("INPUT ",frame," m ",meter," v ",speed," x ",side," camera ",cam_index," demo ",demonstration," paused ",pause_drive)
        if frame==400:
            done=true
            get_tree().quit()
            return
    if not pause_drive:
        scene_time+=delta
        if long_demo:
            demo_time=fmod(demo_time+delta,120)
            Tour.sample(self,demo_time)
            rpm=rpm_for(speed)
        elif demonstration:
            demo_time=fmod(demo_time+delta,30.0)
            film_frame(int(demo_time*FPS))
            rpm=rpm_for(speed)
        else:
            var iter:=ceili(minf(delta,.12)*120)
            for i in iter:drive(minf(delta,.12)/iter)
            view(delta)
        if not long_demo:
            var hour:float=weather.calendar+delta*.15 if cycle else weather.calendar
            var rain:=move_toward(float(weather.rain),target_rain,delta*.4)
            var wet:=move_toward(float(weather.wet),minf(1,rain*1.6),delta*(.23 if rain>.3 else .036))
            weather.apply(hour,rain,wet)
            update_scene(scene_time,delta)
    sound()
    ui.queue_redraw()

func setup_driver():
    var person=load("res://Driver.glb").instantiate()
    vehicle.add_child(person)
    driver_head=person.find_child("DriverHead",true,false)
    driver_body=person.find_child("DriverBody",true,false)
    blink_shape=driver_head.find_blend_shape_by_name("Blink")
    arms=person.find_child("DriverArms",true,false)
    left_hand=arms.find_blend_shape_by_name("SteerLeft")
    right_hand=arms.find_blend_shape_by_name("SteerRight")
    for piece in person.find_children("*","MeshInstance3D",true,false):
        piece.layers=6
        piece.lod_bias=5.0
        for surface in piece.mesh.get_surface_count():
            var base:=piece.get_active_material(surface) as StandardMaterial3D
            if not base:continue
            if base.resource_name=="Sclera" or base.resource_name.ends_with("hazel iris"):
                # The mesh already includes two small catchlights per eye. Prevent
                # clearcoat from mirroring the entire bright sky over the iris.
                var eye:=base.duplicate() as StandardMaterial3D
                eye.clearcoat_enabled=false
                eye.metallic_specular=.19 if base.resource_name=="Sclera" else .16
                eye.roughness=.45 if base.resource_name=="Sclera" else .37
                piece.set_surface_override_material(surface,eye)
                continue
            if base.resource_name.begins_with("Chestnut fibre"):
                var strand:=ShaderMaterial.new()
                strand.shader=preload("res://Flyaways.gdshader")
                strand.set_shader_parameter("pigment",base.albedo_color)
                piece.set_surface_override_material(surface,strand)
                continue
            if not (base.resource_name.begins_with("Porcelain") or base.resource_name=="Apricot"):continue
            var material:=ShaderMaterial.new()
            material.shader=preload("res://Complexion.gdshader")
            material.set_shader_parameter("head",piece==driver_head)
            material.set_shader_parameter("pigment",base.albedo_color)
            if base.albedo_texture:material.set_shader_parameter("skin",base.albedo_texture)
            piece.set_surface_override_material(surface,material)
    # Soft reflected light from the open cabin. Exclude paint and scenery.
    var bounce:=OmniLight3D.new()
    bounce.light_cull_mask=4
    bounce.light_color=Color("ffe2c9")
    bounce.light_specular=.26
    bounce.light_energy=.16
    bounce.omni_range=.96
    bounce.position=Vector3(-.285,1.29,-.116)
    vehicle.add_child(bounce)
    # Cover the old fixed centre 'S' on the physical instrument binnacle.
    var screen:=MeshInstance3D.new()
    var panel:=QuadMesh.new()
    panel.size=Vector2(.070,.039)
    var black:=StandardMaterial3D.new()
    black.albedo_color=Color("06090f")
    panel.material=black
    screen.mesh=panel
    screen.layers=2
    screen.rotation.x=-.226
    screen.position=Vector3(-.395,.851,-.215)+screen.basis.z*.029
    vehicle.add_child(screen)
    dash=Label3D.new()
    dash.pixel_size=.00031
    dash.font_size=75
    dash.outline_size=0
    dash.modulate=Color("c6faff")
    dash.position.z=.0012
    screen.add_child(dash)

func cockpit(on:bool):
    cabin=on
    driver_head.visible=not on
    driver_body.visible=not on

func select_road(index:int):
    if road_id==index:return
    road_id=index
    high=index in [1,2]
    if index==3 and not wukang:
        wukang=preload("res://Wukang.gd").new()
        add_child(wukang)
        wukang.setup(bund,weather.asphalt)
    if wukang:wukang.visible=index==3
    if high and not freeway:
        freeway=preload("res://Expressway.gd").new()
        add_child(freeway)
        freeway.build(weather,bund)
    if high:track=freeway.routes[index-1]
    bund.visible=index==0
    if freeway:freeway.visible=high
    probe.position=point(START,0,8.5)

func update_scene(t:float,dt:=0.0):
    canopy.drive(t,tour or long_demo,weather.rain,weather.wet,dt)
    weather.follow(vehicle,camera,t,speed,high)
    if road_id==3:
        wukang.glow(weather.night,t)
        weather.lamp_root.visible=false
    elif high:freeway.set_night(weather.night)
    else:
        landmarks.set_night(weather.night,t)
        if winter.is_inside_tree():winter.tick(weather.night,t)
    var km:=roundi(absf(speed)*3.6)
    if km!=last_speed:
        dash.text=str(km)
        last_speed=km
    driver_head.rotation.y=clampf(steer*1.55,-.21,.21)+.022*sin(1.61*t)
    driver_head.rotation.x=.009*sin(t*3.07)+.006*sin(t*1.82+.48)
    # Reproducible at any capture rate, including random-access stills.
    if blink_shape>=0 and not cabin:
        var close:=0.0
        var clock:=fposmod(t,32.75)
        for start in BLINKS:
            var elapsed:float=clock-start
            if elapsed>=0 and elapsed<.19:
                close=smoothstep(0,.07,elapsed)*(1-smoothstep(.07,.19,elapsed))
                break
        driver_head.set_blend_shape_value(blink_shape,close)

func record_tour():
    if warmup>0:
        warmup-=1
        return
    await RenderingServer.frame_post_draw
    var img:=get_viewport().get_texture().get_image()
    if img.save_jpg(out_path+"gt%05d.jpg"%frame,.968)!=OK:
        done=true
        get_tree().quit(2)
        return
    trip.store_line("%.8f,%.3f,%d,%.4f"%[frame/float(tour_fps),speed,int(cabin),weather.rain])
    if frame%24==0 or not picks.is_empty():
        print("TOUR ",frame," / ",prev_shot," ",Time.get_ticks_msec())
        trip.flush()
    if not picks.is_empty():
        picks.remove_at(0)
        frame=picks[0] if picks.size()>0 else last_frame
    else:frame+=1
    if frame>=last_frame:
        done=true
        trip.close()
        get_tree().quit()
        return
    Tour.sample(self,frame/float(tour_fps))
