extends SceneTree
## The full-quality tour is sampled independently of the display frame rate.
## Invocation, output validation and resumption live in source/master.py.
const SIZE := Vector2i(2560,1440)
const RATE := 60
const WARMUP := 14
const Tour = preload("res://Tour.gd")
var g
var lens := CameraAttributesPractical.new()
var rim := OmniLight3D.new()
var folder: String

func _initialize():
    call_deferred("run")

func fail(message:String):
    push_error(message)
    quit(2)

func configure():
    root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
    root.content_scale_size=SIZE
    root.content_scale_aspect=Window.CONTENT_SCALE_ASPECT_KEEP
    root.scaling_3d_scale=1.0
    root.msaa_3d=Viewport.MSAA_4X
    root.screen_space_aa=Viewport.SCREEN_SPACE_AA_FXAA
    g=load("res://Main.tscn").instantiate()
    root.add_child(g)
    g.set_process(false)
    g.set_physics_process(false)
    g.ui.visible=false
    g.capture=true
    g.tour=true
    g.camera.attributes=lens
    g.probe.intensity=.84
    g.weather.sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
    g.weather.env.ssao_enabled=true
    RenderingServer.directional_shadow_atlas_set_size(4096,true)
    g.weather.env.glow_enabled=true
    # Restrict the broad warm cabin bounce to the driver (layer 3).
    rim.light_cull_mask=4
    rim.light_color=Color("ffdfc9")
    rim.omni_range=1.18
    rim.light_size=.24
    rim.light_specular=.17
    rim.position=Vector3(-.79,1.42,.32)
    g.vehicle.add_child(rim)

func light_and_focus():
    var climate=g.weather
    var night:float=climate.night
    var env:Environment=climate.env
    var shot:int=g.prev_shot
    # The Wukang dash and the acceleration hood shot use continuous HDR
    # sky reflection to avoid a blown dashboard or a mid-shot probe change.
    g.probe.reflection_mask=0 if shot in [4,12] else 2
    var wheel:=shot==1
    var frontage:=shot in [0,2,5,18,20,24]
    # Preserve blue hour without flooding midnight with ambient light.
    env.ambient_light_energy*=lerpf(1.0,.49,night)
    env.tonemap_exposure=lerpf(.93,.83,night)
    env.glow_intensity=lerpf(.11,.28,night)
    env.glow_bloom=lerpf(.018,.034,night)
    climate.fill.light_energy=lerpf(.25,.39,night)
    climate.sun.light_energy*=lerpf(1.0,.44,night)
    climate.sun.directional_shadow_max_distance=245 if frontage else 158
    rim.light_energy=.092*(1.0-night*.6)
    lens.dof_blur_far_enabled=not (g.cabin or frontage or shot in [6,7,12,16,17])
    if not g.high and night>.01:
        env.glow_intensity=lerpf(.11,.46,night)
        env.glow_bloom=.047
        env.tonemap_exposure=lerpf(.93,.92,night)
    if wheel:
        lens.dof_blur_far_distance=2.65
        lens.dof_blur_far_transition=9.
        lens.dof_blur_amount=.055
    else:
        lens.dof_blur_far_distance=12.0 if shot in [0,6,9,13,16] else 68.0
        lens.dof_blur_far_transition=49.0 if shot in [0,6,9,13,16] else 185.0
        lens.dof_blur_amount=.043 if shot in [0,6,9,13,16] else .017

func run():
    var args:=OS.get_cmdline_user_args()
    if RenderingServer.get_current_rendering_method()!="forward_plus" or DisplayServer.get_name()=="headless" or "software" in args:
        fail("Master requires a real Forward+ viewport")
        return
    if args.size()!=4 or args[0]!="check":
        fail("Expected check, output directory, range or stills, and frame list")
        return
    folder=args[1]+"/"
    var stills:=args[2]=="stills"
    var frames:Array[int]=[]
    var numbers:=args[3].split(",")
    if stills:
        for token in numbers:frames.append(int(token))
    elif args[2]=="range" and numbers.size()==2:
        frames.assign(range(int(numbers[0]),int(numbers[1])))
    if frames.is_empty() or DirAccess.make_dir_recursive_absolute(folder)!=OK:
        fail("Invalid output or recording interval")
        return
    configure()
    var trace:=FileAccess.open(folder+"trace.csv",FileAccess.WRITE)
    if trace==null:
        fail("Cannot open trace")
        return
    var previous:=-1
    var last_cut:=-1
    for f in frames:
        if f<0 or f>=120*RATE:
            fail("Invalid frame")
            return
        if stills or previous+1!=f:
            g.weather.old_sky=Vector3.INF
        Tour.sample(g,f/float(RATE))
        light_and_focus()
        if g.prev_shot!=last_cut or previous+1!=f or stills:
            g.probe.position=g.point(g.meter+5,g.side,8.5)
            # The cubemap renders at its own fixed size. Use a smaller viewport
            # during its first faces and restore 1:1 before the settling draws.
            root.scaling_3d_scale=.36
            for step in WARMUP:
                if step==WARMUP-4:root.scaling_3d_scale=1.0
                await RenderingServer.frame_post_draw
        await RenderingServer.frame_post_draw
        var img:=root.get_texture().get_image()
        if img==null or img.get_size()!=SIZE or root.msaa_3d!=Viewport.MSAA_4X or root.screen_space_aa!=Viewport.SCREEN_SPACE_AA_FXAA or root.scaling_3d_scale!=1.0 or not g.probe.visible:
            fail("Output profile mismatch")
            return
        var path:=folder+"gt%05d"%f
        var err:=img.save_png(path+".png") if stills else img.save_jpg(path+".jpg",.987)
        if err!=OK:
            fail("Frame write failed "+path)
            return
        trace.store_line("%d,%.9f,%.4f,%d,%.6f,%d"%[f,f/float(RATE),g.speed,int(g.cabin),g.weather.rain,g.prev_shot])
        if f%RATE==0 or stills or last_cut!=g.prev_shot:
            trace.flush()
            print("MASTER ",f," cut ",g.prev_shot," ",img.get_size()," ",Time.get_ticks_msec())
        previous=f
        last_cut=g.prev_shot
    trace.close()
    # Detach the active camera and probes before shutting down the Vulkan
    # device. Never issue quit() inside a frame_post_draw callback.
    g.queue_free()
    await process_frame
    await process_frame
    await process_frame
    print("MASTER OK forward_plus 2560x1440 60 MSAA4 FXAA ",frames.size())
    quit()
