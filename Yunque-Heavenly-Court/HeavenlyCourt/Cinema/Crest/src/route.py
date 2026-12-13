"""Re-cut the two entrances along clear corridors. Keep individual glide and wing tracks."""
def lead_in(ob):
    curves={(fc.data_path,fc.array_index):fc for layer in ob.animation_data.action.layers
            for strip0 in layer.strips for bag in strip0.channelbags for fc in bag.fcurves}
    west=ob.name.startswith('掠壁')
    j=int(ob.name[-1])-1
    if not west and j!=4:return
    f0,f1,stop=(361,462,528) if west else (529,597,720)
    def p(t):return V([curves['location',i].evaluate(t) for i in range(3)])
    if west:
        start=V([(-38.65,104.8,27),(-39.1,107.7,32.2),(-36.1,104.4,39),
                 (-38.85,106.7,45.7),(-37.6,107.8,52.3)][j])
        v0=V([(7,6,1.5),(5.9,7,-.2),(4.4,2.9,-2.8),(3.15,5.9,-5.9),(3.4,2.3,-7.9)][j])/24
        v1=(p(f1+2)-p(f1-2))*.25
        end=p(f1)
    def route(f):
        if f>=f1:return p(f)
        t=(f-f0)/(f1-f0)
        h=t*t*(3-2*t)
        if not west:return p(f)+V((0,0,10.8*(1-h)))
        return (1-h)*start+h*end+(f1-f0)*t*(1-t)*((1-t)*v0-t*v1)
    points=[]
    for f in range(f0,stop+1):
        a=[curves['rotation_euler',i].evaluate(f) for i in range(3)]
        if f<f1:
            v=route(f+2)-route(max(f0,f-2))
            t=min(1,(f1-f)/13)
            w=t*t*(3-2*t)
            yaw=math.atan2(v.y,v.x)
            a[1]+=w*(-math.atan2(v.z,math.hypot(v.x,v.y))-a[1])
            a[2]+=w*((yaw-a[2]+math.pi)%(2*math.pi)-math.pi)
        points.append([f,*route(f),*a])
    for i in range(6):
        fc=curves['location' if i<3 else 'rotation_euler',i%3]
        fc.keyframe_points.clear()
        fc.keyframe_points.add(len(points))
        fc.keyframe_points.foreach_set('co',np.asarray(points,'f')[:,[0,i+1]].flatten())
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
for bird in env['flock'].objects:lead_in(bird)
