from pathlib import Path
src=Path('production/R2.py').read_text()
def edit(a,b):
    global src
    assert a in src,a
    src=src.replace(a,b)
def block(a,b,c):
    global src
    i=src.index(a);j=src.index(b,i);src=src[:i]+c+src[j:]
# Make a wax lip from smoothly interpolating asymmetrical drips and a melted heel.
block('    heights=[(.11','    for j in range(14):\n        t=u(0,tau);length=',"""    phase=e(0,tau);hollow=e(.012,.028)
    layers=[(.11,1.05,0),(.124,1,0),(.132,1.001,0),(.133+H*.42,1,0),(.067+H,1,.16),(.092+H,1,.65),(.107+H,1,1),(.112+H,.978,1),(.114+H,.92,1),(.111+H,.815,.84),(.099+H,.75,.33),(.094+H,.64,0),(.092+H,.001,0)]
    v=[]
    for i,(h0,r0,weight) in enumerate(layers):
        for j,(c,t) in enumerate(trig(88)):
            ang=tau*j/88
            w=r*r0*(1+.017*sin(3*ang-phase)+.019*sin(5*ang+phase))
            delta=hollow*(.4*sin(ang+phase)+.25*cos(2*ang+phase*2)+.116*sin(4*ang-phase))-.012*max(0,-t)
            v.append((x+w*c,y+w*t,z+h0+weight*delta))
    add(v,strip(88,len(layers),True),'烛蜡')
    ball((x,y,z+.094+H),(r*.623,r*.623,.0021),'熔池',42)
""")
edit("z+.117+H-length*(1-g)","z+.093+H-length*(1-g)")
edit("h=z+.104+H","h=z+.095+H")
edit("(x+.002,y,h+.023),.00195,'炭',10,.0012","(x+.003,y,h+.029),.0025,'炭',12,.0018")
edit("h+.014+v*height","h+.0215+v*height")
edit("tilt=e(-.011,.013);height=e(.038,.062)","tilt=e(-.009,.009);height=e(.035,.059)")
edit("z+.122),(w,w*.87,e(.002,.009)","z+.133),(w,w*.87,e(.003,.013)")
edit("mat('烟垢',","mat('熔池',(.16,.019,.007),.13,scale=.068,bump=.00004)\nmat('烟垢',")
# Expose only a broken talus of supported high ledges.
edit("wire(1.84,nd,1)","wire(1.49,nd,1)")
edit("wire(1.18,mask,1);wire(1.42,mask,2)","wire(1.392,mask,1);wire(1.724,mask,2)")
edit("(.63,.79,.92),.93,0,'rock_face_03',6.7,.52","(.61,.73,.82),.93,0,'rock_face_03',4.6,.38")
edit("cleft=.088*max(0,1-abs(fracture)*5.9)","cleft=.039*max(0,1-abs(fracture)*5.9)")
edit("t+.048*g+.018*q","t+.026*g+.009*q")
edit("w=r*(1+.29*g+.135*q+.11*sin(8*t+phase)+.055*fracture-cleft+.023*sin(t*94+c*3))","w=r*(1+.25*g+.087*q+.09*sin(8*t+phase)+.027*fracture-cleft+.041*sin(t*54+c*1.5))")
edit("    add(v,strip(n,k,True)+[tuple(range(n*(k-1),n*k)),tuple(reversed(range(n)))],'岩层')","""    add(v,strip(n,k,True)+[tuple(range(n*(k-1),n*k)),tuple(reversed(range(n)))],'岩层')
    if y>93 and abs(x)<59:
        E=random.Random(round(1977*x+y*18));r2=E.uniform
        for _ in range(int(k*n*.115)):
            j=E.randrange(3,k-2);i=E.randrange(0,n)
            a=V(v[j*n+i]);b=V(v[j*n+(i+1)%n]);d=V(v[(j+1)*n+i])
            normal=(b-a).cross(d-a).normalized()
            if normal.z<.48 or normal.y>.16:continue
            p=a.lerp(b,.42)
            w=r2(.22,1.08);depth=r2(.21,.82)
            ball(p+normal*.02,(w,depth,w*r2(.12,.32)),'雪',8)
            if r2(0,1)<.65:
                ball(p+V((w*.66,-depth*.43,.072)),(.24*w,.18*w,.15*w),'青石',7)
""")
# Mix water, compressed slush and the remnants of an earlier clearing.
edit("z+=min(.32,.052*(x-.4)**2)*(.9+.4*sin(y+x))","""z+=min(.32,.052*(x-.4)**2)*(.9+.4*sin(y+x))
    near=max(0,1-abs(x-.39-.39*sin(1.67*y))*.8)
    z-=near*.078
    if y>-4:z+=.019*fnoise(x*14,y*9)""")
edit("z+=-.054*exp(-d**2)+.011*exp(-((d-1.41)**2)*2)","z+=-.081*exp(-d**2)+.025*exp(-((d-1.41)**2)*2)")
edit("box((0,-32,-.09)","""box((0,-2,-.129),(4.6,4.48,.135),'石板')
A=random.Random(935).uniform
for j in range(165):
    x,y=A(-1.44,1.41),A(-4,-.15)
    x+=.45*sin(y*1.14)+.41;h=snowbase(x,y)
    w=A(.02,.141)
    ball((x,y,h-.028),(w,A(.022,.089),A(.021,.052)),['夯雪','雪','霜','夯雪','青石'][j%5],8)
for x,y,t in tracks:
    if y>-.16:continue
    h=snowbase(x,y+.04)
    ball((x,y+.04,max(-.064,h+.006)),(.063,.092,.012),'夯雪',14)
    ball((x,y-.093,max(-.065,snowbase(x,y-.093)+.004)),(.047,.044,.011),'夯雪',14)
flush('雪泥 · 门前的压实雪与碎冰',True)
box((0,-32,-.09)""")
block("            trail=abs(x-.36*sin(y*.51)-.42)","            v.append((x,y-.211", """            trail=abs(x-.63*sin(y*.72)-.21-.21*cos(y*.29))
            thresh=1.21+.46*cos(y*1.8)+.24*sin(i*.71+x*.5)+g*1.19
            shoulder=min(1,max(0,(trail-thresh)*.91))
            footprint=exp(-((x-.59*sin(y*1.12)-.19-(-1)**i*.14)/.12)**2)
            z=h-.009+.076*g+.108*shoulder+.024*fnoise(x*5.1,y*3.7)-.042*footprint
            z+=.035*max(0,sin(y*.81+x*1.52+.56*sin(2.7*y)))
            if j==0:z-=.035+.058*(1-shoulder)
""")
edit("flush('踏步上的浅水洼')","""flush('踏步上的浅水洼')
for i in range(50):
    y=.4*i+.164;h=(i+1)*.18
    for j in range(6):
        x=wet(-2.76,2.68)+.41*sin(y*1.13)
        sy=y+wet(-.08,.08);r=wet(.031,.18)
        ball((x,sy,h+.002),(r,wet(.03,.134),wet(.01,.038)),'雪' if j%3 else '夯雪',8)
    for side in [-1,1]:
        if wet(0,1)>.57:continue
        x=side*wet(1.32,3.12)
        for k in range(10):
            ball((x+wet(-.33,.33),y+wet(-.1,.1),h+.024),(wet(.05,.275),wet(.048,.138),wet(.03,.131)),'雪',8)
flush('残雪和扫雪残堆',True)
""")
edit("(.28,.692,1.22,1)","(.53,.878,1.27,1)")
edit("wire(.89,bg,1)","wire(1.13,bg,1)")
edit("sc.view_settings.exposure=.32","sc.view_settings.exposure=.51")
edit("(-55,-12,67),1.69,(.71,.82,1.),.091","(-55,-12,67),1.7,(.83,.88,1.),.112")
edit("sc.view_settings.exposure=.51","""sc.view_settings.exposure=.51
light('雪地反射补光',(-2,-3,13),1375,(.68,.83,1),15,(0,2,1),'AREA')""")
edit('vs=[];fs=[];mi=[];ma=[]','vs=[];fs=[];mi=[];ma=[];shading=[]')
edit('    a=len(vs);vs.extend(v)','''    a=len(vs);vs.extend(v)
    if m=='灯笼':
        zmin=min(p[2]for p in v);zmax=max(p[2]for p in v)
        atten=.86+.37*math.sin(7*v[0][0]+v[0][1])
        for i,p in enumerate(v):
            z=(p[2]-zmin)/(zmax-zmin)
            shading.append((a+i,atten*(.093+1.36*sin(pi*z)**1.64)*(.92+.08*sin(i*1.4))))
''')
edit('ge.update()','''if shading:
        attr=ge.attributes.new('Light through paper','FLOAT','POINT')
        for idx,val in shading:attr.data[idx].value=val
        shading.clear()
    ge.update()''')
edit("    if m=='伞纸':wire",'''    if m in ('灯笼','窗纸'):
        ink=node('ShaderNodeTexNoise',-341,-816)
        wire(geo.outputs['Position'],ink);wire(21. if m=='灯笼' else 2.75,ink,'Scale');wire(5.,ink,'Detail')
        pigment=node('ShaderNodeValToRGB',-60,-778)
        ramp(pigment,[(.21,(.22,.029,.003)),(.54,(.81,.198,.044)),(.83,(1.,.54,.191))])
        wire(ink.outputs[0],pigment)
        wire(pigment.outputs[0],bs,'Emission Color')
        if m=='灯笼':
            fl=node('ShaderNodeAttribute',-35,-1010,attribute_name='Light through paper')
            intensity=node('ShaderNodeMath',242,-870,operation='MULTIPLY')
            wire(fl.outputs['Fac'],intensity);wire(3.57,intensity,1)
            wire(intensity.outputs[0],bs,'Emission Strength')
            lp=node('ShaderNodeLightPath',574,830)
            tx=node('ShaderNodeBsdfTransparent',884,538);wire((.87,.64,.37,1),tx,0)
            comb=node('ShaderNodeMixShader',1193,381)
            wire(lp.outputs['Is Shadow Ray'],comb);wire(bs.outputs[0],comb,1);wire(tx.outputs[0],comb,2)
            out.location=(1411,242);wire(comb.outputs[0],out)
    if m=='伞纸':wire''')
edit("profile([(1.28,.245),(1.84,.27)],'灯笼' if lit else '窗影')","""profile([(1.28+.56*i/16,.245+.025*i/16)for i in range(17)],'灯笼' if lit else '窗影')""")
edit("17*s*s,radius=.39*s","73*s*s,(1,.381,.106),radius=.138*s")
edit("42*s*s,radius=.41*s","63*s*s,(1,.389,.126),radius=.21*s")
edit("for c,t in trig(6):tube((x+.29","""for a in [1.318,1.75,1.796]:profile([(a,.275),(a+.023,.275)],'古铜')
    for c,t in trig(6):tube((x+.29""")
edit("for a,b in trig(10):\n        path","""for th in [-.79,-.835,-.48,-.44]:
        lathe(p,[(th*s,.348*s),((th+.012)*s,.348*s)],'朱绸',16)
    for a,b in trig(10):
        path""")
edit("(.15,","(.15,") if "(.15," in src else None
Path('production/build.py').write_text(src)
