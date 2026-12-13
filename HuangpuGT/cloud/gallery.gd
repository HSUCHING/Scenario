extends SceneTree
## Repeatable street-level and riverfront views. Render through the real game scene.
func _initialize():
    call_deferred("review")

func review():
    var game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    game.set_process(false)
    game.ui.visible=false
    game.meter=179
    game.pose()
    var label:="new"
    if "baseline" in OS.get_cmdline_user_args():label="baseline"
    var folder:=ProjectSettings.globalize_path("res://../review/gallery/")
    DirAccess.make_dir_recursive_absolute(folder)
    var traces:=[]
    for part in game.bund.find_children("*","MeshInstance3D",true,false):
        if "Customs" in part.name or "Hongkong" in part.name:traces.append(part.name)
    print("ARCHIVE ",traces.slice(0,22))
    for item in [
        ["face",Vector3(-.366,1.109,-.022),Vector3(-.39,1.083,.41),47,9.5],
        ["driver3",Vector3(-.138,1.118,-.007),Vector3(-.374,1.07,.43),45,9.5],
        ["side",Vector3(-1.42,1.181,-.16),Vector3(-.372,1.058,.41),22,8.2],
        ["bank",Vector3(147,22,-21),Vector3(-17,36,-21),31.5,9.5],
        ["front",Vector3(8.4,1.81,-2),Vector3(-17,10,1.2),58,9.5],
        ["clock",Vector3(41,48,-32),Vector3(-22,54,-63),38,9.5],
        ["basalt",Vector3(43,12,1),Vector3(-17,20,9),43,9.5],
        ["quay",Vector3(87,13,31),Vector3(-17,29,-21),41,21.0],
        ["driver",Vector3(-1.57,1.26,-.25),Vector3(-.345,1.036,.385),30,9.5],
        ["hands",Vector3(-.395,1.078,.515),Vector3(-.29,.111,-6),66,9.5]
    ]:
        if "portraits" in OS.get_cmdline_user_args() and item[0]=="bank":break
        var driver=item[0] in ["driver","driver3","hands","face","side"]
        game.cockpit(item[0]=="hands")
        game.weather.apply(item[4],0,0)
        game.weather.sun.directional_shadow_max_distance=217 if item[0] in ["face",Vector3(-.366,1.109,-.022),Vector3(-.39,1.083,.41),47,9.5],
        ["driver3",Vector3(-.138,1.118,-.007),Vector3(-.374,1.07,.43),45,9.5],
        ["side",Vector3(-1.42,1.181,-.16),Vector3(-.372,1.058,.41),22,8.2],
        ["bank","quay"] else 76
        var tx:Transform3D=game.vehicle.transform if driver else Transform3D.IDENTITY
        game.camera.position=tx*item[1]
        game.camera.look_at(tx*item[2])
        game.camera.fov=item[3]
        game.update_scene(0)
        for i in (3 if item[0]=="face" else 1):await RenderingServer.frame_post_draw
        var img=root.get_texture().get_image()
        var path=folder+label+"_"+item[0]+".jpg"
        assert(img.save_jpg(path,.977)==OK)
        print("GALLERY ",path)
    quit()
