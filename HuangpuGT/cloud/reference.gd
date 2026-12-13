extends SceneTree
## Run unchanged against the archived and current games. Fail if the camera,
## FOV, car centre or aim drift from the first 1800-frame take.
func _initialize():
    call_deferred("run")

func run():
    var args:=OS.get_cmdline_user_args()
    if args.size()!=4 or args[0]!="check" or RenderingServer.get_current_rendering_method()!="forward_plus" or DisplayServer.get_name()=="headless":
        push_error("Expected Forward+, check, destination, views.csv and frame numbers")
        quit(2)
        return
    var size:=Vector2i(2560,1440)
    root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
    root.content_scale_size=size
    root.msaa_3d=Viewport.MSAA_4X
    root.screen_space_aa=Viewport.SCREEN_SPACE_AA_FXAA
    var g=load("res://Main.tscn").instantiate()
    root.add_child(g)
    g.set_process(false)
    g.set_physics_process(false)
    g.capture=true
    g.ui.visible=false
    var current:=ResourceLoader.exists("res://Tour.gd")
    var rows:=FileAccess.get_file_as_string(args[2]).strip_edges().split("\n")
    if rows.size()!=1800 or DirAccess.make_dir_recursive_absolute(args[1])!=OK:
        push_error("Expected first-edition camera archive and writable directory")
        quit(2)
        return
    for token in args[3].split(","):
        var f:=int(token)
        if f<0 or f>=1800:
            quit(2)
            return
        g.film_frame(f)
        if current:
            g.weather.apply(10,0,0)
            g.update_scene(f/60.0)
        var r:=rows[f].split_floats(",")
        var cp:=Vector3(r[1],r[3],-r[2])
        var aim:=Vector3(r[4],r[6],-r[5])
        var vp:=Vector3(r[8],r[10],-r[9])
        if int(r[0])!=f or cp.distance_to(g.camera.position)>.0001 or aim.distance_to(-g.camera.basis.z)>.00001 or absf(r[7]-g.camera.fov)>.0001 or vp.distance_to(g.vehicle.position)>.0001:
            push_error("Archive mismatch at frame "+token)
            quit(2)
            return
        g.probe.position=g.point(g.meter+5,g.side,8.5)
        root.scaling_3d_scale=.36
        for step in 15:
            if step==10:root.scaling_3d_scale=1.0
            await RenderingServer.frame_post_draw
        var img:=root.get_texture().get_image()
        if img.get_size()!=size or img.save_png(args[1]+"/ref%04d.png"%f)!=OK:
            quit(2)
            return
        print("REFERENCE ",f," current=",current," camera=",cp," fov=",r[7]," car=",vp," ",img.get_size()," ",Time.get_ticks_msec())
    # Detach the active camera and probes before shutting down the Vulkan
    # device. Never issue quit() inside a frame_post_draw callback.
    g.queue_free()
    await process_frame
    await process_frame
    await process_frame
    print("REFERENCE OK")
    quit()
