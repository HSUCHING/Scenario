extends SceneTree
## Run after --import. Deliberately keep the game in interactive mode for input tests.
var game
var failures:=0

func _initialize():
    call_deferred("check")

func expect(ok:bool,description:String):
    if not ok:
        printerr("FAIL ",description)
        failures+=1

func key(code:int):
    var e:=InputEventKey.new()
    e.pressed=true
    e.keycode=code
    game._input(e)

func check():
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    game.set_process(false)
    expect(game.arms.get_blend_shape_count()==2 and game.left_hand>=0 and game.right_hand>=0,"driver hand rig")
    game.update_scene(6.73)
    expect(game.blink_shape>=0 and game.driver_head.get_blend_shape_value(game.blink_shape)>.99,"blink")
    game.update_scene(6.88)
    expect(game.driver_head.get_blend_shape_value(game.blink_shape)<.001,"open eyes")
    expect(game.landmarks.replaced==26 and game.landmarks.shaders.size()>=30,"bund restorations")
    key(KEY_C)
    expect(not game.driver_head.visible and not game.driver_body.visible and game.arms.visible,"clear cockpit")
    game.steer=.10
    game.pose()
    expect(game.arms.get_blend_shape_value(game.left_hand)>.99,"left lock")
    game.steer=-.04
    game.pose()
    expect(is_equal_approx(game.arms.get_blend_shape_value(game.right_hand),.48),"right steering")
    key(KEY_C)
    expect(game.driver_head.visible,"driver visible")
    key(KEY_T)
    key(KEY_T)
    expect(game.weather.night>.99,"night lighting")
    expect(game.find_children("*","AudioStreamPlayer",true,false).size()==1,"only drive audio")
    var audio:=preload("res://DriveSound.gd").new()
    var rolling:=audio.block(4800,3300,22,true,false,.75,.95,true,Vector2(.14,.02))
    var stereo:=0.0
    var peak:=0.0
    for sample in rolling:
        stereo+=absf(sample.x-sample.y)
        peak=maxf(peak,maxf(absf(sample.x),absf(sample.y)))
    expect(stereo>5 and peak>.05 and peak<1.0,"stereo motor and rain")
    key(KEY_M)
    expect(game.motor.volume_db< -70,"master mute")
    key(KEY_M)
    expect(game.motor.volume_db==0,"master unmute")
    key(KEY_G)
    key(KEY_G)
    for j in 68:game._process(.10)
    expect(game.weather.rain>.99 and game.weather.wet>.99 and game.weather.drops.visible,"rain and retention")
    expect(game.weather.beams[0].visible and game.weather.lamps[0].visible,"headlights and street lights")
    key(KEY_P)
    var seconds:float=game.scene_time
    game._process(.10)
    expect(is_equal_approx(seconds,game.scene_time) and game.motor.stream_paused,"pause audio and weather")
    key(KEY_P)
    key(KEY_G)
    for j in 30:game._process(.10)
    expect(game.weather.rain<.01 and game.weather.wet>.55,"rain dries gradually")
    key(KEY_Y)
    var before:float=game.weather.calendar
    game._process(.05)
    expect(game.weather.calendar>before,"automatic clock")
    key(KEY_Y)
    print("PASS cabin, steering, audio, clock, lamps and precipitation checks, failures ",failures)
    for i in [1,2]:
        key(KEY_V)
        expect(game.high and game.road_id==i and not game.bund.visible,"road selection")
        var path=game.track
        var target:float=13580.59 if i==1 else 13613.78
        expect(absf(target-path.length)<.1,"route length")
        var safe:=true
        for j in path.points.size():
            var d:float=path.stations[j]
            var e:Vector2=path.limits(d)
            var side:float=path.lane(d,1)
            safe=safe and e.x+side>1.26 and e.y-side>1.26 and absf(path.curvature(d))<.035
            safe=safe and path.pos(d,side,.006).is_finite() and is_finite(path.heading(d))
        expect(safe,"lane clearance")
        # Traverse the entire direction via the normal physics integrator.
        game.testing=true
        var steps:=0
        while steps<50000 and not game.finished:
            game.drive(1.0/60)
            steps+=1
        game.testing=false
        expect(game.finished and game.speed==0 and game.laps==0,"open road finish")
        print("ROAD ",i," length ",path.length," steps ",steps," finish ",game.meter," safe ",safe)
        key(KEY_R)
        expect(game.meter==28 and not game.finished,"highway reset")
    key(KEY_V)
    expect(game.road_id==0 and game.bund.visible and not game.freeway.visible,"return to Bund")
    key(KEY_K)
    expect(game.road_id==3 and game.wukang.visible and not game.bund.visible,"Wukang start")
    expect(game.wukang.plants.size()>90 and game.wukang.decorations.visible,"winter avenue")
    key(KEY_K)
    expect(game.road_id==0 and game.bund.visible and not game.wukang.visible,"leave Wukang")
    key(KEY_F8)
    var shots:={}
    var trace:=FileAccess.open(ProjectSettings.globalize_path("res://../review/tour60.csv"),FileAccess.WRITE)
    var was_fast:=false
    var rushes:=0
    var peak_speed:=0.0
    var steady:=true
    var trace_ok:=true
    var high_shots:={}
    var last_q:=0.
    var canopy_ok:=true
    var route_ok:=true
    for f in 7200:
        game.demo_time=f/60.0
        # F8 adds delta to demo_time. Sample at exactly f/60 like master.gd.
        game._process(0.0)
        var q:float=game.canopy.q
        route_ok=route_ok and game.road_id==(3 if f<2400 else (1 if f<4980 else (2 if f<5640 else 0)))
        canopy_ok=canopy_ok and absf(q-last_q)<.00202 and (q>=last_q if f<4980 else q<=last_q)
        canopy_ok=canopy_ok and (game.weather.rain<=.16 or is_equal_approx(q,1.0)) and (f<5520 or is_zero_approx(q))
        if q>0.:
            for j in 3:
                var span:float=game.canopy.rails[j].distance_to(game.canopy.rails[j+1])
                canopy_ok=canopy_ok and absf(span-game.canopy.LENGTHS[j])<.0001
        if q==1.:
            var seal:Vector3=game.canopy.point(2,1.,0.)
            canopy_ok=canopy_ok and seal.distance_to(Vector3(0,1.256,-.078))<.008 and game.canopy.glass_lift==1.
        if not canopy_ok:
            print("ROOF ",f," ",last_q," ",q," ",game.weather.rain," ",game.canopy.glass_lift," ",game.canopy.rails)
            break
        last_q=q
        shots[game.prev_shot]=true
        steady=steady and game.speed>0.
        if game.speed>24.05 and not was_fast:rushes+=1
        was_fast=game.speed>24.05
        peak_speed=maxf(peak_speed,game.speed)
        if f>=94*60:
            trace_ok=trace_ok and game.road_id==0 and absf(game.meter-40.-9.85*(f/60.-94.))<.001
        if game.camera.position.y-game.vehicle.position.y>20.:
            high_shots[game.prev_shot]=true
        trace.store_line("%.9f,%.4f,%d,%.6f"%[f/60.0,game.speed,int(game.cabin),game.weather.rain])
        if not game.camera.position.is_finite() or not game.vehicle.position.is_finite():
            expect(false,"tour transforms")
            break
    trace.close()
    expect(route_ok,"Wukang, expressway, Bund order")
    expect(canopy_ok,"rigid bows, continuous motion, closed in rain, open after")
    expect(steady and rushes==1 and absf(peak_speed-27.5)<.01,"moving throughout with one speed run")
    expect(trace_ok,"no repeat or backwards step on final Bund pass")
    expect(high_shots.size()>=4,"aerial cameras")
    expect(game.winter.east.size()>=24 and game.winter.decorations.visible,"winter lights and skyline")
    expect(shots.size()==25 and game.weather.calendar>23.4,"complete tour")
    key(KEY_F8)
    expect(not game.long_demo and not game.high and game.speed==0,"exit tour")
    # The headless run simulates two minutes within a single main-loop tick.
    # Release the audio bus before exiting so the mixer can drain its streams.
    game.motor.stop()
    game.exhaust=null
    game.queue_free()
    await process_frame
    await create_timer(.18).timeout
    print("TOUR TEST shots ",shots.size()," failures ",failures)
    quit(1 if failures else 0)
