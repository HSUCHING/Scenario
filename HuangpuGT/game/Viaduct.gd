extends Node3D
## Yan'an Elevated Road. Centreline samples and lane counts from yanan.json.
## widths[direction][sample] = positive distances to the left and right parapets.
var asphalt: ShaderMaterial
var widths: Dictionary = {}
var lamps := PackedVector3Array()
var _structure := ShaderMaterial.new()
var _signs := ShaderMaterial.new()
var _lines := {}
var _stations := {}
const UP := Vector3.UP
const DECK := 11.0
const LANE := 3.46
const CHUNK := 48
const STEEL := Color(0.55,0.61,0.65,0.2)
const DARK := Color(0.26,0.30,0.34,0.2)
const CEMENT := Color(0.63,0.61,0.57,0.4)
const WHITE := Color(0.94,0.94,0.91,0.6)
const YELLOW := Color(1.0,0.62,0.08,0.6)
const BLUE := Color(0.026,0.31,1.0,0.8)
const LAMP := Color(1.0,0.91,0.74,1.0)

# Opaque batches. Vertex alpha encodes the surface type, never opacity.
class Batch:
	var coords := PackedVector3Array()
	var normals := PackedVector3Array()
	var uv := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	var tangents := PackedFloat32Array()
	func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,col:Color,u:=Vector2.ZERO,v:=Vector2.ONE):
		var i := coords.size()
		var normal := (d-a).cross(b-a).normalized()
		coords.append(a)
		coords.append(b)
		coords.append(c)
		coords.append(d)
		uv.append(u)
		uv.append(Vector2(u.x,v.y))
		uv.append(v)
		uv.append(Vector2(v.x,u.y))
		for j in 4:
			normals.append(normal)
			colors.append(col)
		indices.append(i)
		indices.append(i+1)
		indices.append(i+2)
		indices.append(i)
		indices.append(i+2)
		indices.append(i+3)
	func box(center:Vector3,x:Vector3,y:Vector3,z:Vector3,col:Color):
		# Right handed half axes
		var a := center-x-y-z
		var b := center-x+y-z
		var c := center+x+y-z
		var d := center+x-y-z
		var t := z*2.0
		quad(d,c,b,a,col)
		quad(a+t,b+t,c+t,d+t,col)
		quad(b,b+t,a+t,a,col)
		quad(c,d,d+t,c+t,col)
		quad(b,c,c+t,b+t,col)
		quad(a,a+t,d+t,d,col)
	func pipe(a:Vector3,b:Vector3,right:Vector3,r0:float,r1:float,col:Color):
		var axis := (b-a).normalized()
		var side := axis.cross(right)
		var p := right
		for j in 6:
			var q := right*cos((j+1)*TAU/6)+side*sin((j+1)*TAU/6)
			quad(a+p*r0,b+p*r1,b+q*r1,a+q*r0,col)
			p=q
	func emit(parent:Node3D,mat:Material,limit:float,shadows:bool=true):
		if coords.is_empty(): return
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX]=coords
		arrays[Mesh.ARRAY_NORMAL]=normals
		arrays[Mesh.ARRAY_TEX_UV]=uv
		arrays[Mesh.ARRAY_COLOR]=colors
		arrays[Mesh.ARRAY_INDEX]=indices
		if not tangents.is_empty(): arrays[Mesh.ARRAY_TANGENT]=tangents
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		mesh.surface_set_material(0,mat)
		var obj := MeshInstance3D.new()
		obj.mesh=mesh
		obj.visibility_range_end=limit
		obj.visibility_range_end_margin=25.0
		if not shadows: obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(obj)

func set_night(n:float):
	_structure.set_shader_parameter("night",n)
	_signs.set_shader_parameter("night",n)

func _materials():
	_structure.shader=Shader.new()
	_structure.shader.code="""
shader_type spatial;
render_mode cull_disabled;
uniform float night=0.0;
uniform sampler2D grain : source_color,filter_linear_mipmap,repeat_enable;
varying vec3 pos;
void vertex(){pos=VERTEX;}
void fragment(){
	vec3 base = COLOR.rgb;
	if(!OUTPUT_IS_SRGB){base=pow(base,vec3(2.2));}
	float kind=COLOR.a;
	float shine=0.;
	float rough=0.8;
	if(kind<0.1){
		// Staggered paving with distance-filtered joints and darker utility strips.
		vec2 grid=pos.xz*vec2(.65,1.30);
		vec2 screen_step=max(fwidth(grid),vec2(.001));
		grid.x+=.5*mod(floor(grid.y),2.);
		vec2 edge=.5-abs(fract(grid)-.5);
		vec2 line=1.-smoothstep(vec2(.0),screen_step+.022,edge);
		float joints=max(line.x,line.y)*(1.-smoothstep(.13,.82,max(screen_step.x,screen_step.y)));
		float stain=texture(grain,pos.zx*.055).r;
		float tile=texture(grain,(floor(grid)+.5)*.019).r;
		base*=.69+.36*stain+.34*tile-.29*joints;
		rough=.72;
		shine=night*.14;
	}else if(kind<0.3){
		rough=0.38;
		METALLIC=0.52;
		shine=0.045*night;
	}else if(kind<0.5){
		// Cast concrete, formwork seams and mineral streaks.
		vec2 st = pos.xz*.38+vec2(.0,pos.y*.17);
		float streak=texture(grain,st).r;
		float seam=1.-smoothstep(0.,.013,min(UV.x,1.-UV.x));
		base*=(OUTPUT_IS_SRGB ? .66 : .74)+.25*streak-.18*seam;
		base*=.86+.14*smoothstep(0.,.4,UV.x);
	}else if(kind<0.7){
		rough=0.56;
		float wear=texture(grain,pos.xz*.49).r;
		base*=.77+.3*wear;
		shine=.035+night*.44;
	}else if(kind<0.9){
		shine=OUTPUT_IS_SRGB ? .06+night*1.05 : .10+night*2.15;
	}else{
		shine=0.16+night*7.0;
	}
	ALBEDO=base;
	ROUGHNESS=rough;
	EMISSION=base*shine;
}"""
	_structure.set_shader_parameter("grain",load("res://Bund_asphalt_02_diff.jpg"))
	_signs.shader=Shader.new()
	_signs.shader.code="""
shader_type spatial;
uniform float night=0.0;
uniform sampler2D atlas : source_color,filter_linear_mipmap_anisotropic;
void fragment(){
	vec3 ink=texture(atlas,UV).rgb;
	ALBEDO=ink*0.69;
	ROUGHNESS=.54;
	EMISSION=ink*(.13+.72*night);
}"""
	var path := "res://YananSigns.png"
	if ResourceLoader.exists(path) and FileAccess.file_exists(path+".import"):
		_signs.set_shader_parameter("atlas",load(path))
	else:
		var image := Image.load_from_file(path)
		image.generate_mipmaps()
		_signs.set_shader_parameter("atlas",ImageTexture.create_from_image(image))

func build(data:Dictionary):
	_materials()
	for key in ["west","east"]:
		var line := PackedVector3Array()
		var station := PackedFloat32Array()
		var s := 0.0
		for p in data[key]:
			var point := Vector3(p[0],DECK,p[1])
			if not line.is_empty(): s+=point.distance_to(line[-1])
			line.append(point)
			station.append(s)
		_lines[key]=line
		_stations[key]=station
	for key in ["west","east"]:
		_measure(key,data[key+"_segments"])
		_build_side(key)
	_ground(data.roads)

func _measure(key:String,segments:Array):
	var line:PackedVector3Array=_lines[key]
	var opp:PackedVector3Array=_lines["west" if key=="east" else "east"]
	var width := PackedVector2Array()
	var nominal := PackedFloat32Array()
	nominal.resize(line.size())
	for seg in segments:
		var lanes := int(seg.lanes) if seg.lanes else 3
		for i in range(int(seg.start),int(seg.end)+1):
			nominal[i]=0.5*LANE*lanes+0.72
	# The two tracks run in opposite order with a 9-sample overhang at the Bund.
	# Clip each inner edge against half of the exact point-to-polyline distance.
	var left := PackedFloat32Array()
	var clearance := PackedFloat32Array()
	for i in line.size():
		var gap := INF
		var j := opp.size()-1-i
		for k in range(maxi(0,j-17),mini(j+18,opp.size()-1)):
			var q := Geometry3D.get_closest_point_to_segment(line[i],opp[k],opp[k+1])
			gap=minf(gap,line[i].distance_to(q))
		clearance.append(gap*.5-.12)
		left.append(minf(clearance[i],nominal[i]))
	for i in line.size():
		var total := 0.0
		var inner := 0.0
		var weight := 0.0
		for j in range(-21,22):
			var idx := clampi(i+j,0,line.size()-1)
			var w := 22.0-absf(j)
			total+=nominal[idx]*2.0*w
			inner+=left[idx]*w
			weight+=w
		var l := minf(clearance[i],inner/weight)
		width.append(Vector2(l,total/weight-l))
	widths[key]=width

func _build_side(key:String):
	var line:PackedVector3Array=_lines[key]
	var width:PackedVector2Array=widths[key]
	var stations:PackedFloat32Array=_stations[key]
	var rights := PackedVector3Array()
	for i in line.size():
		rights.append((line[mini(i+1,line.size()-1)]-line[maxi(i-1,0)]).normalized().cross(UP))
	var signs := {56:[7,0],398:[7,1],920:[3,2],1475:[3,4],2180:[5,4],2720:[5,6],3170:[5,6]} if key=="west" else {88:[7,4],518:[7,2],1110:[7,1],1682:[8,0],2230:[8,9],2690:[8,10],3100:[8,7]}
	for start in range(0,line.size()-1,CHUNK):
		var deck := Batch.new()
		var detail := Batch.new()
		var paint := Batch.new()
		var boards := Batch.new()
		for i in range(start,mini(start+CHUNK,line.size()-1)):
			var x := rights[i]
			var y := rights[i+1]
			var f := UP.cross(x)
			var a := line[i]-x*width[i].x
			var b := line[i+1]-y*width[i+1].x
			var c := line[i+1]+y*width[i+1].y
			var d := line[i]+x*width[i].y
			var w0 := width[i].x+width[i].y
			var w1 := width[i+1].x+width[i+1].y
			deck.quad(a,b,c,d,Color.WHITE,Vector2(0,stations[i]/5.35),Vector2(w1,stations[i+1])/5.35)
			deck.uv[-1]=Vector2(w0,stations[i])/5.35
			for axis in [x,y,y,x]:
				deck.tangents.append(axis.x)
				deck.tangents.append(0.0)
				deck.tangents.append(axis.z)
				deck.tangents.append(1.0)
			detail.quad(a-UP*.95,d-UP*.95,c-UP*.95,b-UP*.95,DARK)
			_guard(detail,a,b,-x,-y,i)
			_guard(detail,d,c,x,y,i)
			_stripe(paint,a+x*.68,b+y*.68,x,y,.16,WHITE)
			_stripe(paint,d-x*.68,c-y*.68,x,y,.16,WHITE)
			for j in range(1,5):
				var off := .72+LANE*j
				if minf(w0,w1)<off+1.18: break
				if i%3==0:
					_stripe(paint,a+x*off,b+y*off,x,y,.15,WHITE)
				elif i%3==1:
					_stripe(paint,a+x*off,(a+x*off).lerp(b+y*off,.5),x,(x+y)*.5,.15,WHITE)
			if signs.has(i+5) or signs.has(i+18):
				for j in range(floori((minf(w0,w1)-1.4)/LANE)):
					_arrow(paint,a+x*(.72+LANE*(j+.5)),x,f)
			if i%24==0:
				_stripe(paint,a+x*.34,d-x*.34,f,f,.13,DARK)
			if i%8==4:
				_pier(detail,(a+d)*.5,x,f,w0)
			if i%10==2:
				_light(detail,d-x*.18,x,f)
			if signs.has(i):
				_gantry(detail,boards,a,d,x,f,signs[i])
			if i%192==24:
				var pole := d-x*.17
				detail.pipe(pole,pole+UP*3.4,x,.055,.055,STEEL)
				_panel(detail,boards,pole+UP*2.91-f*.1,x,f,-1)
			var bend := f.dot(rights[mini(i+8,line.size()-1)])
			if absf(bend)>.098 and i%4==0:
				var pole := d-x*.17 if bend>0 else a+x*.17
				detail.pipe(pole,pole+UP*1.93,x,.042,.042,DARK)
				_panel(detail,boards,pole+UP*1.64-f*.09,x,f,-3 if bend>0 else -2)
		deck.emit(self,asphalt,920.0,false)
		detail.emit(self,_structure,820.0)
		paint.emit(self,_structure,440.0,false)
		boards.emit(self,_signs,580.0,false)

func _stripe(batch:Batch,a:Vector3,b:Vector3,x:Vector3,y:Vector3,w:float,color:Color):
	var u := UP*.015
	batch.quad(a+u-x*w*.5,b+u-y*w*.5,b+u+y*w*.5,a+u+x*w*.5,color)

func _arrow(batch:Batch,p:Vector3,x:Vector3,f:Vector3):
	var a := p+UP*.017
	var b := a+f*3.0
	var c := a+f*5.9
	batch.quad(a-x*.115,b-x*.115,b+x*.115,a+x*.115,WHITE)
	batch.quad(b-x*.115,c-x*.01,c+x*.01,b+x*.115,WHITE)
	batch.quad(b-x*.115,b-x*.485-f*.86,c-x*.01,c-x*.01,WHITE)
	batch.quad(b+x*.115,c+x*.01,c+x*.01,b+x*.485-f*.86,WHITE)

func _guard(batch:Batch,a:Vector3,b:Vector3,x:Vector3,y:Vector3,i:int):
	var aa := a-.35*x
	var bb := b-.35*y
	batch.quad(a-UP*.95,b-UP*.95,b+UP*.66,a+UP*.66,CEMENT)
	batch.quad(a-UP*.64+x*.01,b-UP*.64+y*.01,b-UP*.43+y*.01,a-UP*.43+x*.01,BLUE)
	batch.quad(aa,bb,bb+UP*.16,aa+UP*.16,DARK)
	batch.quad(aa+UP*.16,bb+UP*.16,bb+y*.1+UP*.66,aa+x*.1+UP*.66,CEMENT)
	batch.quad(aa+x*.1+UP*.66,bb+y*.1+UP*.66,b+UP*.66,a+UP*.66,STEEL)
	var axis := (b-a).normalized()
	var right := axis.cross(UP)
	batch.box(a-x*.135+UP*.855,right*.065,UP*.2,-axis*.085,STEEL)
	# Continuous cap with recessed LED strip and alternating raised reflectors.
	var p := a-x*.24+UP*.97
	var q := b-y*.24+UP*.97
	batch.quad(p,q,q+UP*.105,p+UP*.105,STEEL)
	batch.quad(p+UP*.105,q+UP*.105,q+UP*.105+y*.2,p+UP*.105+x*.2,STEEL)
	batch.quad(p+x*.2,q+y*.2,q+y*.2+UP*.105,p+x*.2+UP*.105,DARK)
	batch.quad(p-UP*.065,q-UP*.065,q,p,BLUE)
	if i%2==0:
		batch.box(a-x*.285+UP*.76,right*.053,UP*.078,-axis*.044,YELLOW)

func _pier(batch:Batch,p:Vector3,x:Vector3,f:Vector3,w:float):
	batch.box(p-UP*6.96,x*.95,UP*4.05,-f*.98,CEMENT)
	batch.box(p-UP*1.5,x*(w*.46),UP*.51,-f*1.18,CEMENT)
	for side:float in [-1.0,1.0]:
		var a := p-UP*4.6
		var b := p+side*x*w*.33-UP*1.9
		var axis := (b-a).normalized()
		batch.box((a+b)*.5,axis.cross(-f)*.7,(b-a)*.5,-f*.97,CEMENT)

func _light(batch:Batch,p:Vector3,x:Vector3,f:Vector3):
	var elbow := p+UP*8.15
	var tip := elbow-x*2.8+UP*1.15
	var head := tip-x*.48
	batch.box(p+UP*1.1,x*.14,UP*.46,-f*.135,DARK)
	batch.pipe(p+UP*1.5,elbow,f,.107,.064,STEEL)
	batch.pipe(elbow-UP*.03,elbow-x*.48+UP*.67,f,.068,.058,STEEL)
	batch.pipe(elbow-x*.48+UP*.67,tip,f,.059,.049,STEEL)
	batch.pipe(elbow-UP*.82,tip+x*.86-UP*.22,f,.029,.027,STEEL)
	batch.box(head,x*.52,UP*.086,-f*.215,DARK)
	batch.box(head-UP*.121,x*.44,UP*.052,-f*.18,LAMP)
	lamps.append(head-UP*.17)

func _gantry(batch:Batch,boards:Batch,a:Vector3,d:Vector3,x:Vector3,f:Vector3,ids:Array):
	var mid := (a+d)*.5
	var span := a.distance_to(d)*.5-.17
	var size := minf(3.9,span*.47)
	for side:float in [-1.0,1.0]:
		var p := mid+x*span*side
		batch.pipe(p,p+UP*7.6,x,.154,.135,STEEL)
		batch.box(p+UP*1.06,x*.161,UP*.36,-f*.17,DARK)
		_panel(batch,boards,mid+UP*6.75+x*side*(size+.08)-f*.26,x,f,ids[0 if side<0 else 1],size)
	for h in [6.17,7.26]:
		batch.box(mid+UP*h,x*span,UP*.078,-f*.129,STEEL)
	for j in 14:
		var p := mid+x*span*(j/7.0-1.0)+UP*(7.26 if j%2 else 6.17)
		var axis := x*span/7.0+UP*(-1.09 if j%2 else 1.09)
		batch.box(p+axis*.5,axis*.5,(-f).cross(axis.normalized())*.052,-f*.05,DARK)

func _panel(batch:Batch,boards:Batch,p:Vector3,x:Vector3,f:Vector3,id:int,size:=.43):
	var uv := Vector2((id%2)*1024,floori(id*.5)*240) if id>=0 else Vector2((-id-1)*128,1920)
	var rect := Vector2(1024,240) if id>=0 else Vector2(128,128)
	var top := UP*size*rect.y/rect.x*(1.23 if id>=0 else 1.0)
	var side := x*size
	batch.box(p+f*.043,side,top,-f*.034,DARK)
	boards.quad(p-side-top,p-side+top,p+side+top,p+side-top,Color.WHITE,(uv+Vector2(1,rect.y-1))/2048.0,(uv+Vector2(rect.x-1,1))/2048.0)

func _ground(roads:Array):
	var blocks := {}
	for road in roads:
		if road.tunnel: continue
		var pts:Array=road.p
		var lanes := int(road.lanes) if road.lanes else (1 if road.type.ends_with("_link") else 2)
		var radius := lanes*1.65+.36
		for j in range(1,pts.size()):
			var a := Vector3(pts[j-1][0],.058,pts[j-1][1])
			var b := Vector3(pts[j][0],.058,pts[j][1])
			var key := Vector2i(floori(a.x/360),floori(a.z/360))
			if not blocks.has(key): blocks[key]=Batch.new()
			var batch:Batch=blocks[key]
			var f := (b-a).normalized()
			var x := f.cross(UP)
			a-=f*.32
			b+=f*.32
			batch.quad(a-x*radius,b-x*radius,b+x*radius,a+x*radius,Color(.28,.29,.30,.4))
			for side in [-1,1]:
				var lip:Vector3=x*side*(radius+.3)
				# Lay stone strips lower than the roadway so junctions remain clear.
				var kerb:=lip-UP*.028
				batch.quad(a+kerb-x*.34,b+kerb-x*.34,b+kerb+x*.34,a+kerb+x*.34,Color(.59,.57,.53,.4))
				var edge:Vector3=x*side*(radius-.22)
				_stripe(batch,a+edge,b+edge,x,x,.11,Color(.76,.77,.75,.4))
			if lanes>=2:
				_stripe(batch,a,b,x,x,.12,Color(.81,.67,.38,.4))
			var length:=a.distance_to(b)
			for k in range(1,lanes):
				if k*2==lanes:continue
				var base:=a+x*3.3*(k-lanes*.5)
				for d in range(1,int(length),8):
					_stripe(batch,base+f*d,base+f*minf(d+3.4,length),x,x,.115,Color(.76,.77,.75,.4))
	for batch in blocks.values(): batch.emit(self,_structure,790,false)
	var terrain := Batch.new()
	terrain.quad(Vector3(-24000,0,13000),Vector3(-24000,0,-13000),Vector3(12000,0,-13000),Vector3(12000,0,13000),Color(.43,.43,.409,.05))
	terrain.emit(self,_structure,0,false)


# Use the same obstacle-tested planting coordinates as Expressway.plant_trees.
# Each bed has a stone lip, recessed soil and low foliage around the trunk.
func beds(plants:Array):
	var chunks:={}
	for row in plants:
		var p:=Vector3(row[0],0,row[1])
		var key:=Vector2i(floori(p.x/128),floori(p.z/128))
		if not chunks.has(key):chunks[key]=Batch.new()
		var batch:Batch=chunks[key]
		var span:float=.50+row[2]*.88
		var x:=Vector3.RIGHT*span
		var z:=Vector3.BACK*span
		batch.box(p+UP*.125,x,UP*.14,z,Color(.54,.51,.465,.4))
		batch.box(p+UP*.259,x*.89,UP*.014,z*.89,Color(.16,.132,.105,.4))
		for side in [-1,1]:
			batch.box(p+UP*.34+x*.62*side,x*.21,UP*.12,z*.84,Color(.21,.325,.145,.4))
		if row[3]<1.35:
			var lamp:=p+z*.75
			batch.box(lamp+UP*.52,x*.074,UP*.28,z*.074,DARK)
			batch.box(lamp+UP*.86,x*.077,UP*.066,z*.077,LAMP)
	for batch in chunks.values():batch.emit(self,_structure,200)
