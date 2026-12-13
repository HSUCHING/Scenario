extends Node3D
## Both carriageways are open splines. 'side' is measured right of each OSM axis.
var road
var blocks
var routes: Array = []
var direction := 0

class Route:
    var points:=PackedVector3Array()
    var stations:=PackedFloat32Array()
    var widths:=PackedVector2Array()
    var length:=0.0

    func _init(path:Array, limits:PackedVector2Array):
        widths=limits
        for pair in path:
            var p:=Vector3(pair[0],11.0,pair[1])
            if not points.is_empty():length+=points[-1].distance_to(p)
            stations.append(length)
            points.append(p)

    func sample(d:float) -> float:
        var i:=clampi(stations.bsearch(d)-1,0,points.size()-2)
        return i+clampf(inverse_lerp(stations[i],stations[i+1],d),0,1)

    func axis(d:float) -> Vector3:
        var f:=sample(d)
        var i:=mini(int(f),points.size()-2)
        return points[i].lerp(points[i+1],f-i)

    func heading(d:float) -> float:
        var v:=axis(d+5)-axis(d-5)
        return atan2(-v.x,-v.z)

    func curvature(d:float) -> float:
        return wrapf(heading(d+4)-heading(d-4),-PI,PI)/8

    func pos(d:float,x:float,h:float) -> Vector3:
        return axis(d)+Vector3(x,h,0).rotated(Vector3.UP,heading(d))

    func limits(d:float) -> Vector2:
        var f:=sample(d)
        var i:=mini(int(f),points.size()-2)
        return widths[i].lerp(widths[i+1],f-i)

    func lane(d:float,n:float) -> float:
        var edge:=limits(d)
        return minf(2.45+3.46*n-edge.x,edge.y-2.45)

func build(climate,city):
    var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://yanan.json"))
    road=load("res://Viaduct.gd").new()
    add_child(road)
    road.asphalt=climate.asphalt
    road.build(data)
    for name in ["west","east"]:
        routes.append(Route.new(data[name],road.widths[name]))
    blocks=load("res://CityBlocks.gd").new()
    add_child(blocks)
    blocks.build(data,road.widths)
    plant_trees(city)
    climate.elevated_points=road.lamps
    climate.add_glow(climate.bridge_root,road.lamps,Vector3(1.0,.84,.58),5.8)

func set_night(amount:float):
    road.set_night(amount)
    blocks.set_night(amount)

func plant_trees(city:Node3D):
    var cells:Dictionary={}
    var plants:Array=JSON.parse_string(FileAccess.get_file_as_string("res://avenues.json"))
    road.beds(plants)
    for tree in plants:
        var cell:=Vector2i(floori(tree[0]/96.0),floori(tree[1]/96.0))
        if not cells.has(cell):cells[cell]=[]
        var basis:=Basis(Vector3.UP,tree[3]).scaled(Vector3.ONE*tree[2])
        cells[cell].append(Transform3D(basis,Vector3(tree[0],0,tree[1])))
    for part in ["lane3bark","lane3leaf"]:
        var model:=city.find_child(part,true,false) as MeshInstance3D
        var shade:=model.get_active_material(0).duplicate() as StandardMaterial3D
        shade.albedo_color=Color("8da078") if part.ends_with("leaf") else Color("a5917a")
        for cell in cells:
            var batch:=MultiMesh.new()
            batch.mesh=model.mesh
            batch.transform_format=MultiMesh.TRANSFORM_3D
            batch.instance_count=cells[cell].size()
            for j in batch.instance_count:batch.set_instance_transform(j,cells[cell][j])
            var grove:=MultiMeshInstance3D.new()
            grove.multimesh=batch
            grove.material_override=shade
            grove.visibility_range_end=199
            grove.visibility_range_end_margin=15
            grove.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
            add_child(grove)
