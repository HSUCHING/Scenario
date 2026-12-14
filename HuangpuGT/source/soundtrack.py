"""Engine, tyres and streets only. Stereo, 48 kHz, 120 seconds."""
from pathlib import Path
import argparse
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

def controls(path):
    rows=np.loadtxt(path,delimiter=',',ndmin=2)
    if rows.shape[1]!=4 or len(rows)<2 or not np.all(np.isfinite(rows)) or np.any(np.diff(rows[:,0])<0):
        raise ValueError('Expected chronological CSV rows: seconds,speed_mps,cockpit,rain')
    t=np.arange(SECONDS*100+1)/100
    speed,cabin,rain=[gaussian_filter1d(np.interp(t,rows[:,0],v),sigma)
                      for v,sigma in zip(rows.T[1:],[38,5,10])]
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
            if revs>2230+2160*load[i] and gear<len(ratios)-1:
                gear+=1
            elif revs<1190+490*load[i] and gear>0:
                gear-=1
            else:
                rpm[i]=revs
                continue
            load[i:i+15]*=.14
            lock=i+72
        rpm[i]=s*ratios[gear]
    # A gentle change in slip under load keeps a steady-speed take from
    # sounding like a single sustained oscillator. Keep the shift transients.
    slip=gaussian_filter1d(load,32)-gaussian_filter1d(load,135)
    rpm=gaussian_filter1d(np.clip(rpm+365*slip,880+490*load,7050),9)
    return t,speed,np.clip(cabin,0,1),np.clip(rain,0,1),rpm,gaussian_filter1d(load,4)

def render(path,out):
    ctrl=controls(path)
    rng=np.random.default_rng(37189)
    phase=0.
    peak=energy=0.
    # Road joints pass under each axle separately. Integrate distance across edits.
    distance=np.cumsum(ctrl[1])*.01
    wet=smooth((ctrl[0]-31.)/16.)*(1.-smooth((ctrl[0]-82.)/53.))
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
            highway=smooth((t-39.8)/.4)*smooth((94.2-t)/.4)
            pavement=np.interp(t,ctrl[0],wet)
            metres=np.interp(t,ctrl[0],distance)
            # Small changes in throttle during constant-speed tracking shots.
            load=np.clip(load+.043*noise('throttle',.26,1.15),0,1)
            p=phase+np.cumsum(rpm+noise('slip',.33,1.24)*23+noise('rpm',2,6)*14+noise('flutter',17,28)*4)*(TAU/(60*S))
            phase=p[-1]%(2*TAU)
            growl=sum(amp*np.sin(order*p+angle) for order,amp,angle in
                      [(1,.056,.1),(1.5,.105,.4),(2,.31,1.3),(2.5,.083,0),(3,.19,3),
                       (3.5,.094,.05),(4,.48,.2),(6,.124,2),(8,.161,.45),(12,.08,.2),(16,.038,2)])
            growl+= (.5+.26*np.sin(p*4)+.19*np.sin(p*1.5))*(.49*noise('exhaust',52,243)+.21*noise('intake',230,840))
            engine=np.tanh(growl*(.71+load*.88))*.214*(1-.21*cabin)
            induction=.016*load*noise('manifold',470,1900)*(.77+.23*np.sin(p*4.))
            # Softer exhaust on lift-off, with induction still audible in the cabin.
            engine+=induction*(1+.28*cabin)
            # The wide shot across the quay hears the car at a distance.
            near=1.-.86*smooth((t-93.92)/.25)*smooth((98.09-t)/.34)
            closed=smooth((t-37.2)/1.7)*smooth((85.-t)/1.7)
            motor=smooth((t-30.65)/.31)*smooth((38.95-t)/.34)+smooth((t-83.25)/.34)*smooth((91.55-t)/.31)
            latch=sum(np.exp(-np.abs(t-sec)*52.) for sec in [30.72,37.85,84.35,91.43])
            engine*=near*(1.-.17*closed*cabin)
            engine+=.009*motor*noise('fold',285,445)+.058*latch*noise('clasp',97,1160)
            v=np.minimum(speed/26,1.5)
            tyres=(.014*noise('road',59,195)+.012*noise('tyre',183,1230))*v*(1-.23*cabin)
            tyres*=near
            joints=sum(np.exp(-np.mod(metres-offset,31.4)/.46) for offset in (0,2.705))
            tyres+=.047*joints*highway*(noise('joints',55,132)+.29*noise('impact',580,1800))
            road=np.empty((len(t),2))
            for side in range(2):
                air=(.011*noise(('air',side),70,570)+.0034*noise(('wind',side),650,6200))*v**1.55
                water=(rain*.009+pavement*.019*v)*noise(('water',side),1030,8700)
                droplets=(rng.random(len(t))<.003)*rng.uniform(-1,1,len(t))
                sos=butter(2,[1850,6300],btype='bandpass',fs=S,output='sos')
                k='drops',side
                taps,states[k]=sosfilt(sos,droplets,zi=states.get(k,np.zeros((len(sos),2))))
                water+=rain*(.27+.11*cabin)*taps
                city=.005*noise(('city',side),170,1520)+.004*noise(('distant',side),63,154)
                # Off-camera traffic on adjacent lanes, with varying distance and pan.
                traffic=noise(('traffic',side),110,445)+.47*noise(('hiss',side),930,3800)
                for at,direction,width in [(3.1,0,.65),(16.7,1,.58),(26.8,0,.57),
                        (33.6,1,.48),(43.8,0,1.55),(58.3,1,.91),(69.6,0,.95),
                        (80.5,1,1.25),(92.7,0,.87),(96.4,1,.68),(107.2,0,.58),(116.6,1,.73)]:
                    if start-4<at<start+9:
                        x=(t-at)/width
                        city+=traffic*(.042 if side==direction else .018)*np.exp(-.7*x*x)
                air*=near*(1.+.29*highway)*(1.-.59*closed*cabin)
                city+=(1.-near)*.027*noise(('quay',side),155,1140)
                refl=0
                for delay,gain in [(41+side*9,.122),(95-side*18,.075),(157+side*17,.043)]:
                    k=side,delay
                    samples=delay*S//1000
                    ext=np.r_[states.get(k,np.zeros(samples)),engine]
                    refl+=gain*ext[:-samples]
                    states[k]=ext[-samples:]
                road[:,side]=engine+tyres+(air+water+city+refl*(1.-.46*highway))*(1-.42*cabin)
            y=.918*np.tanh(road*1.64)
            y*= (smooth(t/1.05)*smooth((SECONDS-t)/2.25))[:,None]
            energy+=np.sum(y*y)
            peak=max(peak,abs(y).max())
            w.writeframes((y*32767).round().astype('<i2').tobytes())
    print(out,'peak %.2f dBFS'% (20*np.log10(peak)))
    print('Drive ambience only, RMS %.2f dBFS'% (10*np.log10(energy/(SECONDS*S*2))))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv',type=Path,default=ROOT/'review/tour60.csv')
    parser.add_argument('--out',type=Path,default=ROOT/'review/drive-sound.wav')
    args=parser.parse_args()
    render(args.csv,args.out)
