"""Render the two-minute drive at 48 kHz. Run after exporting review/trip.csv."""
from pathlib import Path
import argparse
import subprocess
import wave
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.ndimage import gaussian_filter1d

ROOT=Path(__file__).resolve().parents[1]
S=48000
SECONDS=120
TAU=2*np.pi

def smooth(x):
    u=np.clip(x,0,1)
    return u*u*(3-2*u)

def decode(name):
    data=subprocess.check_output(['ffmpeg','-v','error','-i',str(ROOT/'game'/(name+'.ogg')),
                                  '-f','f32le','-ac','2','-ar',str(S),'-'])
    return np.frombuffer(data,'<f4').reshape(-1,2)

def controls(path):
    rows=np.loadtxt(path,delimiter=',',ndmin=2)
    if rows.shape[1]!=4 or len(rows)<2 or not np.all(np.isfinite(rows)) or np.any(np.diff(rows[:,0])<0):
        raise ValueError('Expected chronological CSV rows: seconds,speed_mps,cockpit,rain')
    t=np.arange(SECONDS*100+1)/100
    speed,cabin,rain=[gaussian_filter1d(np.interp(t,rows[:,0],v),sigma)
                      for v,sigma in zip(rows.T[1:],[7,5,10])]
    speed=np.clip(abs(speed),0,80)
    a=np.gradient(speed,.01)
    load=np.clip(.16+.014*speed+.12*a,0,1)
    # Automatic gearbox with hysteresis, lift while shifting.
    ratios=[461,308,229,181,151,129,112,97]
    gear=0
    rpm=np.zeros_like(speed)
    lock=0
    for i,s in enumerate(speed):
        revs=s*ratios[gear]
        if i>=lock:
            if revs>5030+1030*load[i] and gear<len(ratios)-1:
                gear+=1
            elif revs<2390 and gear>0:
                gear-=1
            else:
                rpm[i]=revs
                continue
            load[i:i+15]*=.14
            lock=i+60
        rpm[i]=s*ratios[gear]
    rpm=gaussian_filter1d(np.clip(rpm,880+490*load,7050),5)
    return t,speed,np.clip(cabin,0,1),np.clip(rain,0,1),rpm,gaussian_filter1d(load,4)

def render(path,out):
    ctrl=controls(path)
    day,night=map(decode,['Day','Night'])
    rng=np.random.default_rng(37189)
    phase=0.
    peak=energy=music_energy=road_energy=0.
    states={}
    def noise(tag,lo,hi):
        sos=butter(2,[lo,hi],btype='bandpass',fs=S,output='sos')
        y,states[tag]=sosfilt(sos,rng.standard_normal(len(t)),zi=states.get(tag,np.zeros((len(sos),2))))
        return y/y.std()
    out.parent.mkdir(exist_ok=True,parents=True)
    with wave.open(str(out),'wb') as w:
        w.setparams((2,2,S,SECONDS*S,'NONE','none'))
        for start in range(0,SECONDS,5):
            ix=np.arange(start*S,(start+5)*S)
            t=ix/S
            speed,cabin,rain,rpm,load=[np.interp(t,ctrl[0],a) for a in ctrl[1:]]
            p=phase+np.cumsum(rpm+noise('rpm',2,6)*10+noise('flutter',17,28)*4)*(TAU/(60*S))
            phase=p[-1]%(2*TAU)
            growl=sum(amp*np.sin(order*p+angle) for order,amp,angle in
                      [(1,.056,.1),(1.5,.105,.4),(2,.31,1.3),(2.5,.083,0),(3,.19,3),
                       (3.5,.094,.05),(4,.48,.2),(6,.124,2),(8,.161,.45),(12,.08,.2),(16,.038,2)])
            growl+= (.5+.26*np.sin(p*4)+.19*np.sin(p*1.5))*(.38*noise('exhaust',66,309)+.13*noise('intake',230,840))
            engine=np.tanh(growl*(.57+load*.71))*.175*(1-.24*cabin)
            v=np.minimum(speed/26,1.5)
            tyres=(.014*noise('road',59,195)+.012*noise('tyre',183,1230))*v*(1-.23*cabin)
            road=np.empty((len(t),2))
            for side in range(2):
                air=(.011*noise(('air',side),70,570)+.0034*noise(('wind',side),650,6200))*v**1.55
                water=rain*(.005+.009*v)*noise(('water',side),1030,8700)
                city=.0028*noise(('city',side),170,1520)
                refl=0
                for delay,gain in [(41+side*9,.122),(95-side*18,.075),(157+side*17,.043)]:
                    k=side,delay
                    samples=delay*S//1000
                    ext=np.r_[states.get(k,np.zeros(samples)),engine]
                    refl+=gain*ext[:-samples]
                    states[k]=ext[-samples:]
                road[:,side]=engine+tyres+(air+water+city+refl)*(1-.42*cabin)
            # Let the last day turnaround dissolve into the night downbeat.
            x=day[ix%len(day)]*(1-smooth((t-67)/5.8))[:,None]
            x+=night[(ix-68*S)%len(night)]*np.sin(np.pi*.5*np.clip((t-68)/8.8,0,1))[:,None]
            x*=.84
            music_energy+=np.sum(x*x)
            road_energy+=np.sum(road*road)
            y=.925*np.tanh((x+road)*1.22)
            y*= (smooth(t/1.05)*smooth((SECONDS-t)/2.25))[:,None]
            energy+=np.sum(y*y)
            peak=max(peak,abs(y).max())
            w.writeframes((y*32767).round().astype('<i2').tobytes())
    print(out,'peak %.2f dBFS'% (20*np.log10(peak)))
    print('RMS dBFS, music and road before mastering, final mix',
          np.round(10*np.log10(np.array([music_energy,road_energy,energy])/(SECONDS*S*2)),2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv',type=Path,default=ROOT/'review/trip.csv')
    parser.add_argument('--out',type=Path,default=ROOT/'review/drive120.wav')
    args=parser.parse_args()
    render(args.csv,args.out)
