extends RefCounted
## Every cut is sampled in seconds, independently of the render rate.
## [start, location, station at cut, velocity, camera start/end, look start/end, fov]
const SHOTS=[
 [0,0,28,7.2,Vector3(-3.62,1.03,-4.63),Vector3(-1.0,.79,-5.65),Vector3(0,.67,-.32),Vector3(0,.65,-.26),31],
 [5,0,71,7.4,Vector3(-.293,1.113,-.063),Vector3(-.141,1.101,-.036),Vector3(-.397,1.07,.391),Vector3(-.379,1.06,.399),43],
 [9,0,101,9.1,Vector3(-5.83,1.31,4.32),Vector3(-5.85,.95,.04),Vector3(.0,1.88,.08),Vector3(.0,2.04,.08),47],
 [14,0,169,14,Vector3(3.8,1,6.8),Vector3(1.0,2.51,7.25),Vector3(-1.3,2.64,-1.45),Vector3(-.48,1.66,-2.5),57],
 [19,0,251,16,Vector3(-.395,1.079,.505),Vector3(-.394,1.079,.514),Vector3(-1.64,-.24,-7.8),Vector3(-.36,-.13,-7.4),67],
 [24,0,334,15,Vector3(1.52,1.04,5.92),Vector3(-.73,1.96,6.7),Vector3(.0,.82,-.53),Vector3(.0,.94,-1.87),40],
 [30,0,424,14,Vector3(-5.64,1.19,-4.67),Vector3(-5.82,2.37,2.36),Vector3(0,.87,0),Vector3(0,.87,.14),38],
 [35,0,141,17,Vector3(152,12,-3),Vector3(157,18,-32),Vector3(-17,32,-21),Vector3(-17,33,-24),29],
 [40,1,180,19.2,Vector3(-1.4,4.3,9.3),Vector3(.88,2.13,6.5),Vector3(.0,1.24,-5.0),Vector3(.0,1.23,-2.61),47],
 [46,1,370,21,Vector3(.85,.81,-5.98),Vector3(2.39,1.12,-5.29),Vector3(0,.75,-.54),Vector3(0,.7,-.08),34],
 [51,1,786,22,Vector3(-.395,1.079,.52),Vector3(-.395,1.081,.51),Vector3(-.35,.07,-7.5),Vector3(.36,.07,-7.5),68],
 [56,1,1210,22.5,Vector3(.7,1.27,5.69),Vector3(1.68,1.68,6.32),Vector3(.0,.85,-.4),Vector3(-.32,1.1,-1.6),38],
 [61,1,1570,23,Vector3(.0,1.03,-.47),Vector3(.0,1.04,-.47),Vector3(0,.5,-13),Vector3(0,.55,-12),55],
 [66,1,2080,22,Vector3(-2.19,1.31,-5.47),Vector3(1.45,1.05,-5.52),Vector3(0,.74,-.14),Vector3(0,.7,-.32),33],
 [71,1,2620,24,Vector3(.48,1.15,5.75),Vector3(1.98,2.75,7.46),Vector3(0,.91,-.7),Vector3(0,1.1,-2.25),43],
 [77,1,3660,22,Vector3(-.395,1.08,.51),Vector3(-.395,1.08,.509),Vector3(.56,-.21,-8),Vector3(-.34,-.19,-8),68],
 [83,2,11540,21,Vector3(-2.04,1.07,-5.21),Vector3(-.41,.67,-5.64),Vector3(0,.84,-.2),Vector3(0,.66,-.46),34],
 [88,2,12180,22,Vector3(.4,2.09,6.68),Vector3(.02,4.59,10.1),Vector3(0,1.23,-1.82),Vector3(0,1.55,-4.47),45],
 [94,0,66,13,Vector3(-4.15,1.53,4.82),Vector3(-5.01,1.04,2.98),Vector3(.05,1.06,.16),Vector3(0,1.12,.1),37],
 [99,0,101,9.2,Vector3(-5.95,1.16,1.98),Vector3(-5.9,1.36,-1.9),Vector3(0,2.12,0),Vector3(0,2.12,0),49],
 [104,0,204,14,Vector3(2.38,1.13,6.44),Vector3(1.37,1.77,7.13),Vector3(-1.26,2.29,-1.8),Vector3(-.78,1.59,-2.15),53],
 [109,0,283,14,Vector3(-.395,1.079,.52),Vector3(-.395,1.079,.52),Vector3(-.28,-.09,-7),Vector3(-.48,-.09,-7),65],
 [114,0,80,6.6,Vector3(-4.88,1.61,3.75),Vector3(-6.38,2.08,2.15),Vector3(0,1.31,.12),Vector3(0,2.06,-.38),51]
]

static func sample(g,t:float):
    var index:=0
    while index+1<SHOTS.size() and t>=SHOTS[index+1][0]:index+=1
    var s=SHOTS[index]
    var end:float=SHOTS[index+1][0] if index+1<SHOTS.size() else 120.0
    var u:float=(t-s[0])/(end-s[0])
    u=lerpf(u,smoothstep(0,1,u),.65)
    var hour:=6.19+2.84*smoothstep(5,13,t)+7.4*smoothstep(10,60,t)+3.2*smoothstep(56,85,t)+3.92*smoothstep(83,120,t)
    var shower:=smoothstep(37,49,t)*(1-smoothstep(53,65,t))*.82
    shower+=smoothstep(74,83,t)*(1-smoothstep(88,103,t))*.63
    var wetness:=smoothstep(37,51,t)*(1-smoothstep(56,72,t))+.95*smoothstep(73,86,t)*(1-smoothstep(105,128,t))
    g.select_road(s[1])
    g.weather.apply(hour,shower,wetness)
    g.drive_time=t
    g.cut_age=t-s[0]
    g.prev_shot=index
    g.meter=s[2]+s[3]*(t-s[0])
    g.speed=s[3]
    g.spin=g.meter/.351
    if g.high:
        g.side=g.track.lane(g.meter,0 if index in [9,11,14] else 1)
    else:
        g.side=2.11+.19*sin(t*.77)
    g.steer=atan(g.wheelbase*g.curve(g.meter))+.004*sin(t*1.91)
    g.yaw=0
    g.brake=index in [5,14] and u>.55
    g.pose()
    var tx:Transform3D=g.vehicle.global_transform
    var offset:Vector3=s[4].lerp(s[5],u)
    if index==7:tx=Transform3D.IDENTITY
    g.camera.position=tx*offset
    g.camera.look_at(tx*s[6].lerp(s[7],u))
    g.camera.fov=s[8]
    if g.cpu:
        g.weather.sun.directional_shadow_max_distance=221 if index==7 else 41
    g.cockpit(index in [4,10,15,21])
    g.update_scene(t)
