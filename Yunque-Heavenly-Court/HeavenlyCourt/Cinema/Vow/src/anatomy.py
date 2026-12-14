import json
A=base/'assets'
armdef=json.loads((A/'default.mhskel').read_text())
weights=json.loads((A/'default_weights.mhw').read_text())['weights']
def load_obj(name,body=False):
    verts=[];uv=[];faces=[];st=[];active=True
    for line in (A/name).read_text().splitlines():
        v=line.split()
        if not v:continue
        if v[0]=='g' and body:active=v[1]=='body'
        if v[0]=='v':verts.append([float(i) for i in v[1:4]])
        if v[0]=='vt':uv.append([float(i) for i in v[1:3]])
        if v[0]=='f' and active:
            a=[tuple(int(c)-1 for c in i.split('/')[:2])for i in v[1:]]
            faces.append([k[0]for k in a]);st.extend([k[1] for k in a])
    return np.array(verts),faces,np.array(uv)[st]
raw,bfaces,buv=load_obj('base.obj',True)
ev,efaces,euv=load_obj('high-poly.obj')
mapping=np.loadtxt(A/'high-poly.mhclo',skiprows=28)
B=max(max(f)for f in bfaces)+1
def target(name):
    f=np.loadtxt(A/(name+'.target'))
    q=np.zeros_like(raw)
    q[f[:,0].astype('i')]=f[:,1:]
    return q
def human(w):
    gender='female' if w else 'male'
    q=raw+.89*target('asian-'+gender+'-young')+.11*target('caucasian-'+gender+'-young')
    for k,t in [('chin-width-decr',.18 if w else -.17),('nose-width2-decr',.22 if w else .052),
                ('mouth-angles-up',.09 if w else .044),('eyebrows-angle-up',.13 if w else .21),('mouth-cupidsbow-incr',.18),
                ('l-eye-scale-incr',.118 if w else .044),('r-eye-scale-incr',.118 if w else .044),
                ('l-eye-corner1-up',.087),('r-eye-corner1-up',.087)]:
        q+=t*target(k)
    factor=(1.684 if w else 1.821)/np.ptp(q[:B,1])
    scale=np.abs([q[5399,0]-q[11998,0],q[791,1]-q[881,1],q[962,2]-q[5320,2]])/[1.6482,2.7213,2.2795]
    e=(q[mapping[:,:3].astype(int)]*mapping[:,3:6,None]).sum(1)+mapping[:,6:9]*scale
    floor=np.array([0,q[:B,1].min(),0])
    def toxyz(v):return (v-floor)[:,[0,2,1]]*[factor,-factor,factor]
    p=toxyz(q)
    joints={j:p[v].mean(0) for j,v in armdef['joints'].items()}
    return p[:B],toxyz(e),joints,factor
