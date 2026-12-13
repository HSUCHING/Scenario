# Cast votive trees and lantern furnaces of different sizes along the procession.
col('28  长明供 · 莲盏与千灯树')
def flame(P,k):
    x,y,z=P
    lathe(P,[(a*k,b*k)for a,b in [(0,.081),(.033,.114),(.047,.118),(.076,.052),(.119,.08),(.154,.141),(.171,.15),(.182,.11),(.171,.026)]],'泥金',12)
    tube((x,y,z+.154*k),(x,y,z+.207*k),.013*k,'炭',7)
    w=u(-.067,.056);height=u(.146,.229)
    v=[(x+k*(r*c+w*t*t),y+k*s*r,z+k*(.193+height*t)) for t,r in [(0,.004),(.16,.031),(.38,.04),(.67,.024),(1,.001)]for c,s in trig(8)]
    add(v,strip(8,5,True),'珠光')
def tree(P,k,n,real=False):
    x,y,z=P
    def pos(a,r,h):return V((x+k*r*cos(a),y+k*r*sin(a),z+k*h))
    lathe(P,[(k*h,k*r) for h,r in [(0,.411),(.03,.459),(.122,.452),(.179,.352),(.229,.334),(.263,.351),(.294,.23),(.53,.169),(.62,.27),(.69,.25),(.77,.133),(1.1,.109),(1.21,.173),(1.29,.13),(1.44,.082),(2.12,.072),(2.23,.15),(2.35,.11),(2.58,.062)]],'泥金',20)
    for m in range(2):
        for i in range(n-m*2):
            a=i*tau/(n-2*m)+.42*m;R0=1.-.39*m;h=1.91+m*.47+u(-.11,.105)
            p=[pos(a,0,1.3+m*.55),pos(a,R0*.32,1.274+m*.55),pos(a,R0*.71,h-.46),pos(a,R0*.92,h-.22),pos(a,R0*.95,h)]
            cord(curved(p,4),k*.031,'泥金',6)
            cord(curved([p[1],pos(a,R0*.64,h-.35),pos(a,R0*.52,h-.216),pos(a,R0*.445,h-.335)],4),k*.018,'缂金',6)
            flame(p[-1],k*.94)
    flame(pos(0,0,2.57),k)
    if real:light('树灯 · 反射',pos(0,0,2.17),k*k*54,(1,.47,.149),.54*k)
def basin(P,k,count):
    x,y,z=P
    for a,b in trig(4):
        z0=z+.62*k
        tube((x+.72*a*k,y+.72*b*k,z),(x+.53*a*k,y+.53*b*k,z0),.106*k,'古铜',10,.078*k)
    lathe(P,[(k*h,k*r)for h,r in [(.36,0),(.41,.51),(.46,.671),(.58,.82),(.85,1.13),(.87,1.156),(.93,1.12),(.946,.918),(.897,.914),(.868,0)]],'泥金',32)
    ring((x,y,z+.859*k),1.13*k,.022*k,'缂金',44)
    for i in range(count):
        a=tau*i/count
        flame((x+.887*k*cos(a),y+.887*k*sin(a),z+.918*k),k*.676)
    for c,s in trig(9):flame((x+.51*k*c,y+.51*k*s,z+.9*k),k*.87)
    if count>14:light('灯海 · 近水光',(x,y,z+1.236*k),36*k*k,(1,.493,.162),.76*k)
for s in [-1,1]:
    for i in range(8):
        yy=111.71+i*5.53+u(-.57,.57);xx=s*u(6.14,6.49)
        tree((xx,yy,17.946),u(.72,1.26),pick([5,6,7]),True)
        basin((s*u(8.26,8.78),yy+1.09,17.946),u(1.11,1.42),16)
        if i%2:flush('灯阵 '+str(s)+' · '+str(i),True)
    for i in range(5):
        x=s*(12.4+i*2.68);y=118.81+i*6.11+u(-.7,.83)
        tree((x,y,17.945),u(1.52,2.73),8,i==0)
        for j in range(2):basin((x+s*(3.26+j*2.32),y-2.04+j*3.27,17.94),u(.87,1.36),13)
    for i in range(8):tree((s*7.63,159+i*3.72,17.96),u(.63,.88),5)
    flush('长明灯树 · 外阵 '+str(s),True)
tree((-24.38,113.68,17.946),2.18,7,True)
tree((-10.26,117.5,17.946),2.05,8,True)
basin((-20.44,116.64,17.945),1.61,18)
basin((13.41,106.67,17.946),1.5,18)
flush('香道 · 大供器',True)
for i,(x,y,h,rad) in enumerate([(-30.76,126.82,6.83,4.45),(29.,133.,9.42,5.1),(-24.76,150.5,4.8,3.79),(20.52,147.68,5.9,4.)]):
    for s,c in trig(6):
        pos=V((x+rad*.61*s,y+rad*.61*c,17.94))
        tube(pos,pos+V((0,0,h)),.172,'古铜',12,.16)
        tube(pos,pos+V((0,0,.57)),.23,'泥金',12,.2)
    lathe((x,y,17.94),[(h*.23,0),(h*.3,rad*.45),(h*.43,rad*.63),(h*.59,rad*.5),(h*.62,rad*.54),(h*.64,0)],'古铜',32)
    ring((x,y,17.94+h*.55),rad*.58,.064,'缂金',40)
    cornice(x,y,17.94+h,rad,rad,2.71,'孔雀釉',False,True,True)
    for c,s in trig(13):flame((x+c*rad*.43,y+s*rad*.43,17.94+h*.65),1.11)
    flush('宝盖香亭 '+str(i+1))
log('offerings')
