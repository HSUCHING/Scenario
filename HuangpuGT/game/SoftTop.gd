extends RefCounted
## The side view of the three bows lives in (longitudinal z, height y).
## A folding rear light, reverse centre bow and front rail follow their own joints.
const LENGTHS=[.681,.46,.47]
var owners:Array[MeshInstance3D]=[]
var cloth:=ShaderMaterial.new()
var trim:=StandardMaterial3D.new()
var window:=StandardMaterial3D.new()
var q:float=-1.
var rails:Array[Vector2]=[]
var glass_lift:=0.
var initialized:=false

func attach(cars:Array):
    cloth.shader=preload("res://Mohair.gdshader")
    trim.albedo_color=Color("1b1e23")
    trim.metallic=.51
    trim.roughness=.28
    trim.cull_mode=BaseMaterial3D.CULL_DISABLED
    window.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
    window.albedo_color=Color(.115,.165,.185,.39)
    window.cull_mode=BaseMaterial3D.CULL_DISABLED
    window.metallic=.38
    window.roughness=.105
    window.clearcoat_enabled=true
    window.clearcoat=.72
    for car in cars:
        var roof:=MeshInstance3D.new()
        roof.name="Folding canopy"
        roof.layers=2
        roof.visible=false
        car.add_child(roof)
        owners.append(roof)

static func position_at(t:float)->float:
    if t<=30.65 or t>=91.55:return 0.
    if t>=38.95 and t<=83.25:return 1.
    return clampf((t-30.65)/8.3,0.,1.)*(1.-clampf((t-83.25)/8.3,0.,1.))

func drive(t:float,film:bool,rain:float,wet:float,dt:float):
    var level:=position_at(t)
    if not film:
        var target:=1. if rain>.012 else 0.
        level=move_toward(clampf(q,0.,1.),target,dt/8.3)
    cloth.set_shader_parameter("wet",wet)
    if initialized and q==level:return
    initialized=true
    q=level
    glass_lift=smoothstep(.822,.999,q)
    for node in owners:node.visible=q>.0001
    if q<=.0001:return
    var lift:=smoothstep(0.,.64,q)
    var latch:=smoothstep(.48,.867,q)
    var swing:=smoothstep(.18,.79,q)
    rails=[Vector2(1.607-.162*lift,.772+.191*lift)]
    var angles:=[.028+.47*lift+.366*sin(PI*smoothstep(.02,.838,q)),
        3.075-3.01*swing,.029+.31*sin(PI*smoothstep(.08,.78,q))-.159*latch]
    for i in 3:
        var a:float=angles[i]
        rails.append(rails[-1]+Vector2(-cos(a),sin(a))*LENGTHS[i])
    var material_set=[cloth,trim,window]
    var builders:=[]
    for m in material_set:
        var st:=SurfaceTool.new()
        st.begin(Mesh.PRIMITIVE_TRIANGLES)
        st.set_material(m)
        builders.append(st)
    # Curved rear backlight, continuous fabric and turned-down leading edge.
    var strips=[0.,.07,.17,.22,.31,.44,.56,.67,.72,.81,.915,1.]
    var grid=[-1.,-.971,-.927,-.865,-.787,-.74,-.68,-.56,-.42,-.28,-.14,0.,.14,.28,.42,.56,.68,.74,.787,.865,.927,.971,1.]
    for k in 3:
        for i in range(strips.size()-1):
            var a:float=strips[i]
            var b:float=strips[i+1]
            for j in range(grid.size()-1):
                var l:float=grid[j]
                var r:float=grid[j+1]
                var glass:=k==0 and a>=.17 and b<=.72 and l>=-.68 and r<=.68
                var st:SurfaceTool=builders[2 if glass else 0]
                var uv:=Vector2((1.+l)*.5,(k+a)/3.)
                quad(st,point(k,a,l),point(k,a,r),point(k,b,r),point(k,b,l),uv,Vector2((r-l)/2.,(b-a)/3.))
            for side in [-1.,1.]:
                var v1:=point(k,a,side)
                var v2:=point(k,b,side)
                rod(builders[1],v1,v2,.014)
                rod(builders[1],point(k,a,side*.937)+Vector3.UP*.003,point(k,b,side*.937)+Vector3.UP*.003,.0026)
    for k in [0,1,2]:
        for j in range(grid.size()-1):
            var a:=point(k,1.,grid[j])
            var b:=point(k,1.,grid[j+1])
            rod(builders[1],a-Vector3.UP*.012,b-Vector3.UP*.012,.017 if k==2 else .011)
    for side in [-1.,1.]:
        var sill:=Vector3(side*.734,.882,.802)
        var pivot:=sill.lerp(Vector3(side*.739,.895,1.325),1.-smoothstep(.07,.74,q))
        var arm:=point(0,.96,side)
        # The triangular rear quarters spread between the belt rail and first bow.
        for i in range(strips.size()-1):
            var v1:=point(0,strips[i],side)
            var v2:=point(0,strips[i+1],side)
            tri(builders[0],v1,v2,pivot)
        rod(builders[1],arm,pivot,.023)
        rod(builders[1],pivot,point(0,0.,side),.019)
        var elbow:=point(1,.72,side)-Vector3(0,.041,.02)
        var anchor:=Vector3(side*.687,.88,.901)
        rod(builders[1],anchor,arm-Vector3(side*.028,.016,0),.019)
        rod(builders[1],arm-Vector3(side*.028,.011,0),elbow,.012)
        if glass_lift>.001:
            for i in range(14):
                var a:=i/14.
                var b:=(i+1)/14.
                quad(builders[2],glass_point(a,side,0.),glass_point(a,side,glass_lift),glass_point(b,side,glass_lift),glass_point(b,side,0.))
    var out:=ArrayMesh.new()
    for st in builders:
        st.generate_normals()
        st.index()
        st.commit(out)
    for node in owners:node.mesh=out

func point(k:int,u:float,v:float)->Vector3:
    var pos:=rails[k].lerp(rails[k+1],u)
    var width:=lerpf([.735,.685,.675][k],[.685,.675,.66][k],u)
    var roundness:=lerpf([.059,.089,.073][k],[.089,.073,.052][k],u)
    var curve:=pow(absf(v),3.6)
    var sag:=sin(PI*u)*(.021 if k==0 else .008)
    var edge:=.116*v*v*smoothstep(1.7,3.,k+u)
    return Vector3(width*v,pos.y+float(sag)-curve*roundness,pos.x+edge)
func glass_point(u:float,s:float,t:float)->Vector3:
    var bottom:=Vector3(s*.745,.798+.061*u,lerpf(-.52,.801,u))
    var top:=point(2,1.-2.*u,s) if u<.5 else point(1,(1.-u)*2.,s)
    return bottom.lerp(top,t)
func quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,uv:=Vector2.ZERO,s:=Vector2.ONE):
    for i in [0,1,2,0,2,3]:
        st.set_uv(uv+[Vector2.ZERO,Vector2(s.x,0.),s,Vector2(0.,s.y)][i])
        st.add_vertex([a,b,c,d][i])
func tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3):
    st.set_uv(Vector2.ZERO)
    st.add_vertex(a)
    st.set_uv(Vector2.RIGHT)
    st.add_vertex(b)
    st.set_uv(Vector2.DOWN)
    st.add_vertex(c)
func rod(st:SurfaceTool,a:Vector3,b:Vector3,r:float):
    var v:=(a-b).normalized()
    var u:=v.cross(Vector3.UP).normalized()*r
    var w:=v.cross(u)
    for i in 5:
        var l:=u*cos(i*TAU/5.)+w*sin(i*TAU/5.)
        var n:=u*cos((i+1)*TAU/5.)+w*sin((i+1)*TAU/5.)
        quad(st,a+l,b+l,b+n,a+n)
