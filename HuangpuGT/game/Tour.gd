extends RefCounted
## Every cut is sampled in seconds, independently of the render rate.
## [start, location, station at cut, velocity, camera start/end, look start/end, fov]
const SHOTS=[
 [0,3,26,6,Vector3(4.05,4.63,16.4),Vector3(3.3,1.41,7.94),Vector3(-11,6.4,-21),Vector3(-4.8,3.23,-3.51),55],
 [5,3,56,7.5,Vector3(-2.32,.87,-2.35),Vector3(-2.49,.72,-.61),Vector3(-.85,.372,-1.405),Vector3(-.87,.364,-1.20),31],
 [9,3,86,9,Vector3(5.5,2.3,3.94),Vector3(5.32,1.04,-1.9),Vector3(0,1.65,-.19),Vector3(0,1.38,-.18),48],
 [14,3,131,10.4,Vector3(3.8,1,-5.78),Vector3(1.04,1.64,-6.42),Vector3(-1.3,1.16,.45),Vector3(-.48,1.07,.8),37],
 [19,3,183,12.2,Vector3(-.395,1.079,.505),Vector3(-.394,1.079,.514),Vector3(-1.64,-.24,-7.8),Vector3(-.36,-.13,-7.4),67],
 [24,3,244,11,Vector3(.42,24,9.4),Vector3(-2.27,5.77,7.47),Vector3(.0,.88,-.13),Vector3(-.15,.94,-1.47),49],
 [30,3,310,10.4,Vector3(-3.7,1.74,5.21),Vector3(-5.42,2.08,1.97),Vector3(0,.87,.24),Vector3(0,.86,.1),32],
 [35,3,362,10.4,Vector3(5.61,1.45,1.28),Vector3(4.18,1.13,-4.88),Vector3(0,.85,.1),Vector3(0,.78,-.08),34],
 [40,1,180,19.2,Vector3(-1.4,4.3,9.3),Vector3(.88,2.13,6.5),Vector3(.0,1.24,-5.0),Vector3(.0,1.23,-2.61),47],
 [46,1,370,21,Vector3(.85,.81,-5.98),Vector3(2.39,1.12,-5.29),Vector3(0,.75,-.54),Vector3(0,.7,-.08),34],
 [51,1,786,22,Vector3(-.395,1.079,.52),Vector3(-.395,1.081,.51),Vector3(-.35,.07,-7.5),Vector3(.36,.07,-7.5),68],
 [56,1,1210,22.5,Vector3(.7,1.27,5.69),Vector3(1.68,1.68,6.32),Vector3(.0,.85,-.4),Vector3(-.32,1.1,-1.6),38],
 [61,1,1570,23,Vector3(.0,1.03,-.47),Vector3(.0,1.04,-.47),Vector3(0,.5,-13),Vector3(0,.55,-12),55],
 [66,1,2080,22,Vector3(-2.19,1.31,-5.47),Vector3(1.45,1.05,-5.52),Vector3(0,.74,-.14),Vector3(0,.7,-.32),33],
 [71,1,2620,24,Vector3(.48,1.15,5.75),Vector3(1.98,2.75,7.46),Vector3(0,.91,-.7),Vector3(0,1.1,-2.25),43],
 [77,1,3660,22,Vector3(-.395,1.08,.51),Vector3(-.395,1.08,.509),Vector3(.56,-.21,-8),Vector3(-.34,-.19,-8),68],
 [83,2,11540,11.2,Vector3(-1.84,1.04,-5.94),Vector3(-4.74,1.59,-2.77),Vector3(0,.83,-.2),Vector3(0,.88,.08),35],
 [88,2,11596,11.2,Vector3(-4.91,1.73,2.19),Vector3(-1.48,2.31,5.97),Vector3(0,.84,.25),Vector3(0,.93,-.29),36],
 [94,0,40,9.85,Vector3(96,21,-64),Vector3(128,37,-124),Vector3(439,97,-128),Vector3(443,112,-110),54],
 [98,0,79.4,9.85,Vector3(2.4,1.06,6.03),Vector3(3.15,1.53,6.61),Vector3(-1.18,1.32,-1.52),Vector3(-1.91,1.68,-1.27),42],
 [102,0,118.8,9.85,Vector3(5.8,27,12),Vector3(.4,17,8),Vector3(-3.5,1,-3),Vector3(-3,1,-1.6),47],
 [106,0,158.2,9.85,Vector3(-.395,1.079,.52),Vector3(-.395,1.079,.52),Vector3(-.65,.37,-7),Vector3(-2.10,.83,-7),68],
 [109,0,187.75,9.85,Vector3(5.7,1.27,3.54),Vector3(5.32,.79,-2.38),Vector3(0,1.36,-.11),Vector3(0,1.3,.06),40],
 [113,0,227.15,9.85,Vector3(3.42,1.06,5.1),Vector3(4.07,.68,6.95),Vector3(-.92,2.65,-.53),Vector3(-1.7,2.41,-.49),58],
 [116,0,256.7,9.85,Vector3(28,32,19),Vector3(95,37,83),Vector3(-11,14,4),Vector3(-16,29,53),51]

]

static func sample(g,t:float):
    var index:=0
    while index+1<SHOTS.size() and t>=SHOTS[index+1][0]:index+=1
    var s=SHOTS[index]
    var end:float=SHOTS[index+1][0] if index+1<SHOTS.size() else 120.0
    var u:float=(t-s[0])/(end-s[0])
    u=lerpf(u,smoothstep(0,1,u),.65)
    var hour:=6.19+2.84*smoothstep(5,13,t)+7.4*smoothstep(10,60,t)+3.2*smoothstep(56,85,t)+3.92*smoothstep(83,120,t)
    var shower:=.073*smoothstep(30.6,34.,t)+.74*smoothstep(37.,47.,t)
    shower=(shower-.59*smoothstep(54.,62.,t)+.35*smoothstep(68.,74.,t))*(1.-smoothstep(75.,81.5,t))
    var wetness:=smoothstep(31.,47.,t)*(1.-smoothstep(82.,135.,t))
    g.select_road(s[1])
    g.weather.apply(hour,shower,wetness)
    g.drive_time=t
    g.cut_age=t-s[0]
    g.prev_shot=index
    g.meter=s[2]+s[3]*(t-s[0])
    g.speed=s[3]
    # Ease into a single overtake. Integrate smoothstep analytically, so
    # wheel rotation, displacement, HUD and engine samples agree at every fps.
    if t>=61. and t<66.:
        var rise:=clampf((t-61.)/2.6,0.,1.)
        var fall:=clampf((t-63.6)/2.4,0.,1.)
        g.speed=22.5+5.0*smoothstep(0.,1.,rise)-5.5*smoothstep(0.,1.,fall)
        g.meter=1570.+22.5*(t-61.)+5.*(2.6*ramp_area(rise)+maxf(0.,t-63.6))-5.5*2.4*ramp_area(fall)
    if t>=77. and t<83.:
        var ease:=clampf((t-77.)/6.,0.,1.)
        g.speed=22.-10.8*smoothstep(0.,1.,ease)
        g.meter=3660.+22.*(t-77.)-64.8*ramp_area(ease)
    g.spin=g.meter/.351
    if g.high:
        g.side=g.track.lane(g.meter,0 if index in [9,11,14] else 1)
    else:
        g.side=2.11+.19*sin(t*.77)
    g.steer=atan(g.wheelbase*g.curve(g.meter))+.004*sin(t*1.91)
    g.yaw=0
    g.brake=index==15 and u>.65
    g.pose()
    var tx:Transform3D=g.vehicle.global_transform
    if index==1:
        var progress:float=(t-5.)/4.
        u=lerpf(progress,smoothstep(0.,1.,progress),.45)
    var offset:Vector3=s[4].lerp(s[5],u)
    if index==1:offset.x-=.18*sin(PI*u)
    if index==18:tx=Transform3D.IDENTITY
    if index==24:
        # Open onto the dome and the clock before the final 1.25 s dissolve.
        u=lerpf(u,1.-pow(1.-u,2.1),.79)
        offset=s[4].lerp(s[5],u)
    g.camera.position=tx*offset
    g.camera.look_at(tx*s[6].lerp(s[7],u))
    g.camera.fov=s[8]+(1.6*(g.speed-22.5) if index==12 else 0.)
    if g.cpu:
        g.weather.sun.directional_shadow_max_distance=221 if index==7 else 41
    g.cockpit(index in [4,10,15,21])
    g.update_scene(t)


static func ramp_area(u:float)->float:
    return u*u*u*(1.-.5*u)
