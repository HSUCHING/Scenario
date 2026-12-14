R.seed(161632)
include(src/'anatomy.py')
include(src/'rig.py')
include(src/'costume.py')
include(src/'hair.py')
cast=[]
for w,label in [(True,'岑'),(False,'衡')]:
    col(('74  'if w else '75  ')+label+' · 渡愿')
    rig,body,q,j=characters(w,label)
    tailored(rig,w,label,q[:,2].max())
    coiffure(rig,label,w,q,j)
    act(rig,body,w)
    for f in (-1,360.45):place(rig,f,(1.109 if w else 2.023,35.967 if w else 36.136,10.844),.197 if w else -.331)
    for f in (360.55,722):place(rig,f,(-.652 if w else .566,105.35 if w else 106.096,17.935),pi+(.185 if w else -.104))
    cast.append((rig,body,w,label))
# Reframe the table from the incense to the two adults. A small practical stays out of frame.
def framecamera(prefix,start,n,eye0,eye1,aim0,aim1,lens,focus0,focus1,ap):
    o=obj(prefix);o.data.lens=lens;o.data.shift_y=0;o.data.dof.aperture_fstop=ap
    setcam(prefix,start,n,eye0,eye1,aim0,aim1)
    for f in range(-1,n+2):
        t=f/n;t=t-.54*sin(t*tau)/tau
        o.data.dof.focus_distance=focus0*(1-t)+focus1*t
        o.data.dof.keyframe_insert('focus_distance',frame=start+f)
framecamera('03   一炷香',265,96,(.921,32.608,12.164),(1.725,33.28,12.407),(1.522,35.772,12.183),(1.478,35.88,12.458),58,2.96,2.591,3.2)
framecamera('05   须弥金身',529,192,(-2.94,99.731,18.852),(.284,103.075,19.122),(-.7,211,59.6),(1.21,213,66.73),15.2,5.56,3.176,7.1)
col('76  供前 • 灯芯与天井')
light('纸罩 • 香前',(2.4,34.665,12.914),21,(1,.599,.313),.964,(1.36,35.93,12.307),'AREA')
light('天井 • 冷返',(.013,36.667,13.668),85,(.481,.684,1.),1.66,(1.51,35.95,12.413),'AREA')
light('焰返 • 两颊',(.773,35.221,12.25),3.1,(1,.481,.23),.321)
