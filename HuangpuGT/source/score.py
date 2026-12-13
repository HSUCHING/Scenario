"""Archived score only. Two instrumental loops. MIDI numbers; all durations and offsets in quarter notes."""
from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt, oaconvolve

ROOT = Path(__file__).resolve().parents[1]
S = 48000
tau = 2*np.pi
sin, exp = np.sin, np.exp
# Bass, upper chord voicing, melody (offset, pitch, length)
# Day, Fmaj9 / Em7 / Am9; a middle eight travels through Bb and A7.
DAY = [
(41,[57,60,64,67],[(.5,72,.68),(1.25,76,.19),(1.5,79,1.24),(3,76,.38),(3.5,74,.33)]),
(40,[55,59,62,67],[(0,71,.75),(1,67,.37),(1.5,74,.83),(2.5,76,1.24)]),
(45,[55,59,60,64],[(.25,72,.2),(.5,71,.19),(.75,69,.61),(1.5,64,.61),(2.5,67,.33),(3,69,.27),(3.5,72,1.18)]),
(45,[55,60,64,69],[(1.5,71,.38),(2,69,.9)]),
(38,[53,57,60,64],[(0,69,.5),(.75,72,.22),(1,74,.34),(1.5,76,1.22),(3,74,.32),(3.5,72,.38)]),
(43,[53,59,64,69],[(0,71,.69),(1,67,.31),(1.5,69,.65),(2.5,71,.41),(3,74,.38),(3.5,76,1.71)]),
(36,[55,59,62,64],[(1.5,74,.42),(2,72,1.41)]),
(36,[58,60,64,69],[(2.5,67,.31),(3,69,.39),(3.5,70,.35)]),
]
BRIDGE = [
(34,[53,57,60,62],[(0,74,1.35),(1.5,77,.68),(2.5,76,.3),(3,72,.79)]),
(33,[55,58,61,64],[(.5,73,.6),(1.5,76,.83),(2.5,79,1.16)]),
(38,[53,57,60,64],[(0,77,.63),(.75,76,.19),(1,74,.39),(1.5,72,1.58)]),
(36,[53,57,60,64],[(1,69,.73),(2,72,.65),(3,76,.68)]),
(35,[53,57,62,65],[(0,77,1.29),(1.5,74,.89),(2.5,69,1.11)]),
(34,[53,57,60,62],[(.5,70,.62),(1.5,72,.28),(2,74,1.21)]),
(43,[53,58,62,69],[(0,77,.66),(1,74,.37),(1.5,72,1.35),(3,70,.39)]),
(36,[58,62,64,69],[(0,69,.72),(1,67,1.19),(3,64,.31),(3.5,67,.34)]),
]
NIGHT = [
(38,[53,60,64,69],[(.75,69,.53),(1.5,72,.35),(2,76,1.52)]),
(34,[53,57,60,62],[(.5,74,1.34),(2.25,69,.35),(2.75,65,.9)]),
(41,[57,60,64,67],[(.5,67,.23),(.75,69,1.55),(2.75,72,.55),(3.5,76,1.13)]),
(36,[55,60,62,64],[(1,74,.45),(1.75,67,1.31)]),
(43,[53,58,62,69],[(.75,69,.53),(1.5,70,.35),(2,74,1.12),(3.25,77,.52)]),
(34,[53,57,60,62],[(0,76,1.34),(1.5,74,.55),(2.75,72,.78)]),
(45,[55,60,64,71],[(.5,71,.48),(1.25,72,.35),(1.75,76,1.72)]),
(33,[55,61,64,70],[(0,73,.82),(1.5,69,1.52)]),
]
INTERLUDE = [
(34,[53,57,60,62],[(0,65,1.51),(1.75,69,.6),(2.75,72,1.48)]),
(36,[55,59,62,64],[(1,71,.51),(1.75,67,1.39)]),
(33,[55,60,64,67],[(.5,64,1.32),(2,67,.4),(2.75,72,.68)]),
(38,[53,57,60,64],[(0,69,2.68)]),
(31,[53,58,62,69],[(.75,65,.7),(1.75,69,.58),(2.75,70,.68)]),
(34,[53,57,60,62],[(0,74,1.31),(1.5,72,.41),(2.5,69,.96)]),
(33,[55,60,64,71],[(.75,67,.51),(1.5,71,.36),(2,72,1.45)]),
(33,[55,61,64,69],[(.5,73,1.27),(2,76,1.57)]),
]

def noise(rng,n,band):
    x=sosfilt(butter(2,band,'bandpass',fs=S,output='sos'),rng.standard_normal(n))
    return x/(x.std()+1e-7)

def instrument(kind,pitch,d,v,night):
    attack,release={'bass':(.004,.05),'pad':(.29,.64),'keys':(.006,.19),
                    'guitar':(.003,.066),'lead':(.018,.25),'bell':(.006,.42)}[kind]
    t=np.arange(round((d+release*5)*S))/S
    f=440*2**((pitch-69)/12)
    p=tau*t*f
    if kind=='bass':
        p+=tau*f*(.00055*(1-exp(-t*120)))
        edge=(.35 if night else .65)*exp(-t*9)
        x=sin(p+edge*sin(p))+.27*sin(2*p+.13)+(.13+edge*.43)*sin(3*p)+.11*sin(4*p)*exp(-t*6)
        x=np.tanh(x*1.46)*(.75 if night else .87)*exp(-t*.49)
    elif kind=='pad':
        x=np.zeros_like(t)
        for i in range(1,8):
            x+=sin(p*i+.4*sin(2.8*t+i)+i*i)*i**-1.64
        x*=.88+.12*sin(t*4)
    elif kind=='lead':
        p+=.005*f*sin(tau*5.1*t)*(1-exp(-t*3))-.002*f*(1-exp(-t*41))
        x=sin(p+(.28+.54*exp(-t*6))*sin(p*2.001))
        x+=.31*sin(p*2+.18)+.18*sin(p*1.005)+.12*sin(p*.997+.76)
        x*=.75*exp(-t*(.92 if night else .48))
    elif kind=='keys':
        x=sin(p+(.17+.72*v*exp(-t*7))*sin(2.002*p))+.14*sin(p*2.003)
        x+=.21*sin(6.996*p)*exp(-t*11)
        x*=exp(-t*1.23)*(.9+.1*sin(tau*t*3.3))
    elif kind=='guitar':
        x=sum(sin(p*i*(1+.000008*i*i))*(sin(i*.86)/i)*exp(-t*i*1.64) for i in range(1,12))
    else:
        x=(sin(p)+.31*sin(p*3.01)*exp(-t*5)+.19*sin(p*4.01))*exp(-t*3.4)
    return x*(1-exp(-t/attack))*exp(-np.maximum(t-d,0)/release)*v

def percussion(rng,name,night):
    t=np.arange(round(S*dict(kick=.55,snare=.49,hat=.15,open=.49,ride=2.6,shaker=.15,tom=.5)[name]))/S
    def hiss(a,b):return noise(rng,len(t),[a,b])
    if name=='kick':
        x=sin(tau*((49 if night else 56)*t+1.2*(1-exp(-t*54))+.25*(1-exp(-t*330))))
        x=np.tanh(x*1.65)*exp(-t*8.9)+.26*hiss(800,4200)*exp(-t*250)
    elif name=='snare':
        x=.66*sin(tau*(179*t+.43*(1-exp(-t*71))))*exp(-t*23)+.22*sin(tau*t*338)*exp(-t*32)
        x+=.39*hiss(1250,8500)*exp(-t*18)+.26*hiss(620,2010)*exp(-t*13)
        for delay in [.009,.017,.024]:
            x+=.32*hiss(950,3200)*(t>delay)*exp(-np.maximum(0,t-delay)*60)
    elif name=='tom':
        x=sin(tau*(122*t+.9*(1-exp(-t*36))))*exp(-t*10)+.17*hiss(420,3000)*exp(-t*62)
    else:
        x=.68*hiss(6700,13200)+.21*hiss(3500,8700)
        x+=sum(.127*sin(tau*f*t) for f in [4113,5625,8370,8819,10221])
        x*=exp(-t*dict(hat=59,open=13,ride=2.4,shaker=41)[name])
        if name=='shaker':x*=np.minimum(t*70,1)
    return (x*(1-exp(-t*2400))).astype('f')

def render(night):
    rng=np.random.default_rng(267+night)
    beat=60/(84 if night else 108)
    bars=NIGHT+INTERLUDE+NIGHT if night else DAY*2+BRIDGE+DAY
    n=round(S*beat*len(bars)*4)
    bus=np.zeros((n,2),'f')
    wet=np.zeros_like(bus)
    duck=np.ones(n,'f')
    kit={k:[percussion(rng,k,night) for _ in range(5)] for k in ('kick','snare','hat','open','ride','tom','shaker')}
    def add(x,b,pan,send):
        i=round((b*beat+rng.normal(0,.004))*S)%n
        y=x[:,None]*np.sqrt([1-pan,1+pan])
        l=min(n-i,len(x))
        bus[i:i+l]+=y[:l]
        if send:wet[i:i+l]+=send*y[:l]
        if l<len(x):
            bus[:len(x)-l]+=y[l:]
            wet[:len(x)-l]+=send*y[l:]
    def play(k,b,p,length,v,pan=0):
        a=instrument(k,p,length*beat,v*rng.uniform(.91,1.08),night)
        add(a,base+b,pan,dict(bass=0,keys=.27,guitar=.24,pad=.24,lead=.51,bell=.61)[k])
        if k in ('lead','bell'):
            for r in (1,2,3):
                add(a*(.33 if night else .244)**r,base+b+.75*r,.62*(-1)**r,.23)
    def drum(k,b,v,pan=0):
        add(kit[k][rng.integers(5)]*v*rng.uniform(.93,1.05),base+b,pan,
            dict(kick=0,snare=.31,tom=.33,hat=.09,shaker=.1,open=.16,ride=.24)[k])
    for j,(root,chord,melody) in enumerate(bars):
        base=j*4
        section,m=divmod(j,8)
        bridge=section==(1 if night else 2)
        sparse=bridge and m<4
        for i,p in enumerate(chord):
            for side in (-1,1):
                play('pad',0,p+.058*side,3.64,.044 if night or bridge else .024,.78*side)
        if night:
            comp=[(0,1.85),(2.75,.64)] if m%2==0 else [(.02,2.85)]
        else:
            comp=[(0,1.14),(1.5,.47),(2.75,.67)] if m%2==0 else [(0,.83),(1.5,1.39),(3.5,.27)]
        for pos,d in comp:
            for i,p in enumerate(chord):
                play('keys',pos+i*.013,p,d,.094 if pos<1 else .068,(i-2)*.21)
        if not night and not sparse:
            for pos in ([.51,2.51,3.51] if m%2==0 else [.51,1.76,2.51]):
                for i,p in enumerate(chord[:3]):
                    play('guitar',pos+i*.018,p+12,.14,.072,.47)
        if night:
            pattern=[(0,root,1.35),(1.75,root+12,.38),(2.75,root+7,.95)]
            if m%2:pattern=[(0,root,2.33),(2.75,root,.38),(3.5,root+12,.34)]
        else:
            pattern=[(0,root,.66),(.76,root+12,.17),(1.51,root,.63),(2.51,root+7,.34),(3,root+12,.34)]
            if m%2:pattern=[(0,root,1.19),(1.51,root+7,.32),(2,root,.67),(2.76,root+12,.16),(3.51,bars[(j+1)%len(bars)][0]-1,.37)]
        if sparse:pattern=[(0,root,2.8)]
        for b,p,d in pattern:play('bass',b,p,d,.31 if d>.5 else .256)
        for idx,(b,p,d) in enumerate(melody):
            if not night and section==1 and m in (2,3,6,7):continue
            if j==len(bars)-1 and b>=2.5:continue
            play('lead',b,p,d,.211 if d>.4 else .164,.06)
            if section>=2 and idx%2==0:play('bell',b,p+12,d,.056,-.39)
        if (night and section!=0) or (not night and section==1) or m in (3,7):
            for idx,slot in enumerate([0,2,3,1,2]):
                play('bell',[.5,1.25,2.5,3,3.5][idx],chord[slot]+12,.42,.09 if section==1 else .056,-.45)
        if m==0 and section:drum('ride',0,.078,.39)
        if sparse and m in (0,2):continue
        kicks=([0,1.75,2.75] if m%2==0 else [0,2.5]) if night else ([0,1.5,2.5] if m%2==0 else [0,.75,2,3.5])
        if sparse:kicks=[0]
        for pos in kicks:
            if m==7 and pos>=3:continue
            drum('kick',pos,.53 if pos%1==0 else .446)
            i=round((base+pos)*beat*S)
            t=np.arange(min(int(S*.32),n-i))/S
            duck[i:i+len(t)]-= (.26 if night else .15)*(1-exp(-t*185))*exp(-t*14)
        for pos in ([2.021] if night or sparse else [1.02,3.02]):
            drum('snare',pos,.32 if night else .36,-.052)
        if m%4==3:
            drum('snare',3.76,.135,-.09)
            if m==7:
                drum('tom',3.27,.21,.29)
                drum('tom',3.5,.156,-.39)
        for i in range(8):
            if i==7 and m%2==0:drum('open',3.51,.067,-.31)
            else:drum('hat',i*.5+.014*(i%2),(.048 if i%2==0 else .086)*(.73 if night else 1),-.33)
            if (section or m>=4) and not sparse:
                drum('shaker',i*.5+.28,.05 if i%2 else .072,.48)
    # Wrap room reflections and compressor envelope around the loop boundary.
    for side in (0,1):
        t=np.arange(S*2)/S
        ir=noise(rng,len(t),[240,6300])*exp(-t*(3.3 if night else 4.6))*(t>.027)
        ir*=.69/np.linalg.norm(ir)
        y=oaconvolve(wet[:,side]*.77+wet[:,1-side]*.23,ir.astype('f'))
        bus[:,side]+=y[:n]
        bus[:len(y)-n,side]+=y[n:]
    bus*=duck[:,None]
    power=bus[:,0]**2+bus[:,1]**2
    smooth=sosfilt(butter(1,2.2,fs=S,output='sos'),np.r_[power[-S:],power])[S:]
    bus*=np.clip((.16/(smooth+.0001))**.23,.66,1.38)[:,None]
    bus=np.tanh(bus*(.168/bus.std()))*.939
    name='Night' if night else 'Day'
    print(name,n/S,'RMS',bus.std(),'peak',abs(bus).max(),flush=True)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(S),'-ac','2',
                    '-i','-','-c:a','libvorbis','-q:a','7',str(ROOT/'art/archive'/(name+'.ogg'))],
                   input=bus.astype('<f4',copy=False).tobytes(),check=True)

if __name__=='__main__':
    render(False)
    render(True)
