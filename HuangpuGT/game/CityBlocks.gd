extends Node3D
## OSM footprints in metres (east, south). All batches share a single facade.
const FACADE = preload("res://CityFacade.gdshader")
const CELL := 192.0
const RANGE := [575.0, 980.0, 1900.0]
const STONE := [Color(0.55,0.50,0.43), Color(0.38,0.32,0.26), Color(0.49,0.46,0.42),
    Color(0.48,0.41,0.32), Color(0.40,0.41,0.42), Color(0.34,0.24,0.19)]
const METAL := [Color(0.26,0.31,0.34), Color(0.17,0.19,0.20), Color(0.42,0.44,0.45),
    Color(0.40,0.36,0.31), Color(0.24,0.30,0.31)]
const ROOF := Color(0.19,0.20,0.205)
const TRIM := Color(0.37,0.39,0.405)

var _previous_night := -1.0
var _surface := ShaderMaterial.new()
var _font := SystemFont.new()
var _signs: Array[Label3D] = []
var _chunks := {}
var _route := {}
var _walls := {}
var _rng := RandomNumberGenerator.new()

class Batch:
    var points := PackedVector3Array()
    var normals := PackedVector3Array()
    var colors := PackedColorArray()
    var uv := PackedVector2Array()
    var uv2 := PackedVector2Array()
    var indices := PackedInt32Array()

    func vertex(pos: Vector3, normal: Vector3, coord: Vector2, meta: Vector2, tint: Color):
        points.append(pos)
        normals.append(normal)
        colors.append(tint)
        uv.append(coord)
        uv2.append(meta)

    func wall(a: Vector2, b: Vector2, bottom: float, top: float, tint: Color,
            kind := -1.0, floors := 1, bays := 1, offset := 0):
        var dir := (b-a).normalized()
        var normal := Vector3(dir.y,0,-dir.x)
        var meta := Vector2(floors,kind)
        var n := points.size()
        vertex(Vector3(a.x,bottom,a.y),normal,Vector2(offset,0),meta,tint)
        vertex(Vector3(b.x,bottom,b.y),normal,Vector2(offset+bays,0),meta,tint)
        vertex(Vector3(b.x,top,b.y),normal,Vector2(offset+bays,floors),meta,tint)
        vertex(Vector3(a.x,top,a.y),normal,Vector2(offset,floors),meta,tint)
        indices.append_array(PackedInt32Array([n,n+1,n+2,n,n+2,n+3]))

    func lid(p: PackedVector2Array, y: float, tris: PackedInt32Array, tint: Color):
        var n := points.size()
        for v in p:
            vertex(Vector3(v.x,y,v.y),Vector3.UP,Vector2.ZERO,Vector2(1,-1),tint)
        for i in tris: indices.append(n+i)

    func box(c: Vector2, x: Vector2, z: Vector2, low: float, high: float, tint: Color, kind := -1.0):
        var p := PackedVector2Array([c-x-z,c+x-z,c+x+z,c-x+z])
        for i in 4: wall(p[i-1],p[i],low,high,tint,kind)
        lid(p,high,PackedInt32Array([0,1,2,0,2,3]),tint)

    func mesh() -> ArrayMesh:
        var arrays := []
        arrays.resize(Mesh.ARRAY_MAX)
        arrays[Mesh.ARRAY_VERTEX] = points
        arrays[Mesh.ARRAY_NORMAL] = normals
        arrays[Mesh.ARRAY_COLOR] = colors
        arrays[Mesh.ARRAY_TEX_UV] = uv
        arrays[Mesh.ARRAY_TEX_UV2] = uv2
        arrays[Mesh.ARRAY_INDEX] = indices
        var out := ArrayMesh.new()
        out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
        return out

func build(data: Dictionary, widths: Dictionary = {}):
    _surface.shader = FACADE
    _font.font_names = PackedStringArray(["PingFang SC","Microsoft YaHei","Noto Sans CJK SC"])
    _font.font_weight = 700
    for way in ["west","east"]:
        for span in data[way+"_segments"]:
            var lanes := int(span.lanes) if span.lanes > 0 else 3
            # The central divider can displace outer lanes towards the frontage.
            # Use the rendered half-widths if available, then allow for trim
            # and chord error between successive 4 m samples.
            var nominal := 1.73 * (lanes + maxi(0,lanes-3)) + 0.72
            for j in range(int(span.start), int(span.end)+1):
                var radius := nominal + 2.25
                if widths.has(way):
                    var bounds: Vector2 = widths[way][j]
                    radius = maxf(bounds.x,bounds.y) + 2.25
                var pos: Array = data[way][j]
                var key := floori(pos[0]/64.0)
                if not _route.has(key): _route[key] = PackedVector3Array()
                _route[key].append(Vector3(pos[0],pos[1],radius))
    for building in data.buildings:
        _add_block(building)
    _route.clear()
    _walls.clear()
    for key: Vector3i in _chunks:
        var part := MeshInstance3D.new()
        part.mesh = _chunks[key].mesh()
        part.material_override = _surface
        part.visibility_range_end = RANGE[key.z]
        part.visibility_range_end_margin = 30.0
        add_child(part)
    _chunks.clear()
    set_night(0.0)

func set_night(value: float):
    if is_equal_approx(value,_previous_night): return
    _previous_night = value
    _surface.set_shader_parameter("night",value)
    for sign in _signs:
        sign.modulate = Color(0.68,0.18,0.095).lerp(Color(1.8,0.66,0.27),value)

# Also return the nearest road point for street-facing signs and detail levels.
func _road(p: PackedVector2Array, c: Vector2, radius: float) -> Vector2:
    var nearest := Vector2.INF
    var best := INF
    var search := maxf(radius+22.0,145.0)
    for key in range(floori((c.x-search)/64.0),floori((c.x+search)/64.0)+1):
        if not _route.has(key): continue
        for sample in _route[key]:
            var r := Vector2(sample.x,sample.y)
            var d := c.distance_squared_to(r)
            if d < best:
                best = d
                nearest = r
            if d > (radius+sample.z)*(radius+sample.z): continue
            if Geometry2D.is_point_in_polygon(r,p): return Vector2.INF
            for i in p.size():
                var pt := Geometry2D.get_closest_point_to_segment(r,p[i-1],p[i])
                if pt.distance_squared_to(r) < sample.z*sample.z: return Vector2.INF
    return nearest if best < INF else c + Vector2(0,1000)

func _add_block(b: Dictionary):
    if b.type in ["roof","static_caravan","hut"]: return
    var p := PackedVector2Array()
    var c := Vector2.ZERO
    for pair in b.p:
        var v := Vector2(pair[0],pair[1])
        p.append(v)
        c += v
    if p.size() < 3: return
    c /= p.size()
    if Geometry2D.is_polygon_clockwise(p): p.reverse()
    var radius := 0.0
    var area := 0.0
    var axis := Vector2.ZERO
    var fit := INF
    for i in p.size():
        var a := p[i-1]
        var edge := p[i]-a
        if edge.length_squared() > axis.length_squared(): axis = edge
        radius = maxf(radius,c.distance_to(a))
        area += (a-c).cross(edge)*0.5
        fit = minf(fit,c.distance_to(Geometry2D.get_closest_point_to_segment(c,a,p[i])))
    if absf(area) < 12.0: return
    area = absf(area)
    var road := _road(p,c,radius)
    if road == Vector2.INF: return
    var distance := road.distance_to(c)
    var tris := Geometry2D.triangulate_polygon(p)
    if tris.is_empty(): return
    _rng.seed = int(b.id)
    var title := String(b.name)
    var commercial: bool = b.type in ["commercial","hotel","office","retail","tower"] or \
        "大厦" in title or "广场" in title or "酒店" in title or "中心" in title
    var floors := int(b.levels)
    var h := float(b.h)
    if floors < 1 and h <= 0:
        # Estimate absent levels. Small lane houses and large, sprawling
        # institutions are typically lower than compact business towers.
        if b.type in ["house","garage","terrace"] or area < 155.0:
            floors = _rng.randi_range(2,3)
        elif commercial and area > 480.0 and area < 5600.0 and b.type != "retail":
            floors = _rng.randi_range(14,36)
        elif b.type in ["university","school","hospital","kindergarten"] or area > 5600.0:
            floors = _rng.randi_range(3,8)
        elif area > 510.0 and _rng.randf() < (0.35 if c.x > -9100 else 0.19):
            floors = _rng.randi_range(10,29)
        else:
            floors = _rng.randi_range(4,8) if area > 310 else _rng.randi_range(2,5)
    var office: bool = commercial or ((floors > 9 or h > 40) and b.type == "yes" and _rng.randf() < 0.54)
    var pitch := 3.92 if office else 3.12
    if h <= 0: h = floors*pitch
    if floors < 1: floors = maxi(1,roundi(h/pitch))
    var family := _rng.randi_range(3,5) if office else _rng.randi_range(0,2)
    var kind := family+snappedf(_rng.randf_range(0.01,0.99),1.0/1024.0)
    var tint: Color = METAL[_rng.randi()%METAL.size()] if office else STONE[_rng.randi()%STONE.size()]
    var width := _rng.randf_range(1.85,2.74) if office else _rng.randf_range(2.93,3.91)
    var tier := 2 if h >= 68 else (1 if h >= 26 else 0)
    var key := Vector3i(floori(c.x/CELL),floori(c.y/CELL),tier)
    if not _chunks.has(key): _chunks[key] = Batch.new()
    var mesh: Batch = _chunks[key]
    var offset := 0
    var best := 0.0
    var face := 0
    var close := distance-radius < 165.0
    var crown := title == "外滩中心"
    if crown: h -= 18.0
    mesh.lid(p,h,tris,ROOF)
    for i in p.size():
        var a := p[i-1]
        var edge := p[i]-a
        var size := edge.length()
        if size < 0.015: continue
        var bays := maxi(1,roundi(size/width))
        # A tower and its mapped podium occasionally share a street wall.
        # Only extrude the portion above the previously drawn wall.
        var side := Vector4(a.x,a.y,p[i].x,p[i].y)
        var base: float = _walls.get(side,-0.15)
        if h <= base: continue
        _walls[side] = h
        var levels := maxi(1,roundi(floors*(h-base)/h))
        mesh.wall(a,p[i],base,h,tint,kind if size>1.0 else -1.0,levels,bays,offset)
        offset += bays
        var out := Vector2(edge.y,-edge.x)/size
        var midpoint := a + edge*0.5
        var facing := out.dot((road-midpoint).normalized())
        var score := size * facing
        if score > best:
            best = score
            face = i
        if not close or size < 4.0: continue
        # Narrow projecting roof copings and entrance canopies.
        mesh.box(midpoint,edge*0.5,-out*0.21,h-0.31,h+0.18,TRIM)
        if facing > 0.15 and size >= 10.0 and h > 12.0 and base < 0.0:
            var y := h*2.0/floors if office else 3.45
            mesh.box(midpoint+out*0.32,edge*0.49,-out*0.43,y-0.43,y,tint.darkened(0.32))
            if distance-radius < 83.0 and size < 130.0:
                _detail(mesh,a,edge,out,h,floors,bays,family,tint)
    if crown:
        _lotus(mesh,c,fit,h)
    elif fit > 3.5 and (close or h > 38.0) and Geometry2D.is_point_in_polygon(c,p):
        var x := axis.normalized()*fit
        var z := Vector2(-x.y,x.x)
        var rise := minf(6.0,fit*0.42)
        mesh.box(c,x*0.73,z*0.51,h,h+rise,ROOF,-2.0)
        mesh.box(c,x*0.74,z*0.52,h+rise,h+rise+0.24,TRIM)
        if h > 52.0:
            mesh.box(c,x*0.37,z*0.30,h+rise+0.24,h+rise*1.54,TRIM)
    if office and title.length() in range(3,15) and best > 12.0 and distance < 240 and h > 22:
        _sign(p[face-1],p[face],title,h)

func _detail(mesh: Batch, a: Vector2, edge: Vector2, out: Vector2, h: float,
        floors: int, bays: int, family: int, tint: Color):
    var bay := edge / bays
    var level := h / floors
    var axis := edge.normalized()
    if family == 2:
        # Projecting balcony slabs and side returns along the lower floors.
        for col in range(1,bays-1,3):
            var mid := a + bay*(col+1)
            for floor_index in range(1,mini(floors,9)):
                var y := level*floor_index
                mesh.box(mid+out*0.37,bay*0.95,-out*0.45,y-0.16,y+0.06,tint)
                mesh.box(mid+out*0.74,bay*0.95,-out*0.085,y,y+0.88,tint.darkened(0.28))
    elif family == 0:
        for col in range(1,bays,2):
            for floor_index in range(1,mini(floors,8)):
                if _rng.randf() < 0.36: continue
                var y := level*(floor_index+0.2)
                mesh.box(a+bay*col+out*0.17,axis*0.43,-out*0.21,y,y+0.62,TRIM,-2.0)
    elif family >= 3:
        # Columns around shopfronts, and taller stone fins on fluted towers.
        var top := h-3.5 if family == 5 else level*2.0
        for col in range(1,bays,2):
            mesh.box(a+bay*col+out*0.11,axis*0.21,-out*0.25,0.0,top,tint)
        if h > 19.0:
            mesh.wall(a+out*0.77+edge*0.01,a+out*0.77+edge*0.99,level*2.0-0.28,
                    level*2.0-0.14,Color(0.49,0.29,0.13),-3.0)

func _sign(a: Vector2,b: Vector2,title: String,h: float):
    var sign := Label3D.new()
    var out := (b-a).normalized()
    out = Vector2(out.y,-out.x)
    var center := (a+b)*0.5 + out*0.32
    sign.font = _font
    sign.text = title
    sign.font_size = 64
    sign.pixel_size = minf(2.2,a.distance_to(b)*0.74/title.length())/64
    sign.position = Vector3(center.x,h-2.15,center.y)
    sign.rotation.y = atan2(out.x,out.y)
    sign.outline_size = 5
    sign.outline_modulate = Color(0.065,0.049,0.043)
    sign.visibility_range_end = 395.0
    sign.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(sign)
    _signs.append(sign)

# Bund Center's crown above the eastern portal.
func _lotus(mesh: Batch,c: Vector2,r: float,h: float):
    for i in 16:
        var u := Vector2.from_angle(TAU*i/16)
        var v := Vector2(-u.y,u.x)
        var a := c+u*r*0.68
        var mid := c+u*r*0.88
        var tip := c+u*r*0.97
        var w := v*r*0.17
        var n := Vector3(u.x,0,u.y)
        var start := mesh.points.size()
        var meta := Vector2(1,-3)
        var gold := Color(0.77,0.49,0.165)
        for p in [Vector3(a.x,h,a.y), Vector3(mid.x+w.x,h+8,mid.y+w.y),
                Vector3(tip.x,h+18,tip.y), Vector3(mid.x-w.x,h+8,mid.y-w.y)]:
            mesh.vertex(p,n,Vector2.ZERO,meta,gold)
        mesh.indices.append_array(PackedInt32Array([start,start+1,start+2,start,start+2,start+3,
            start,start+2,start+1,start,start+3,start+2]))
