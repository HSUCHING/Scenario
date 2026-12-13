"""Original stereo exhaust, drivetrain, tyre hum, airflow, reflected city and two passes."""
import wave
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]
S=48000;N=S*30;t=np.arange(N)/S
rng=np.random.default_rng(498)
f=np.fft.rfftfreq(N,1/S)
motion=np.loadtxt(D/'film/frames/motion.csv',delimiter=',')
assert motion.shape==(1800,5)
def track(v):return np.interp(t,motion[:,0]/60,v)
speed=track(motion[:,1])
meter=track(motion[:,2])
def env(keys):return np.interp(t,*zip(*keys))
def bump(x,w):return np.exp(-.5*((t-x)/w)**2)
def noise(low,high):
 a=rng.standard_normal(N);a=np.fft.irfft(np.fft.rfft(a)*(1-np.exp(-(f/low)**4))*np.exp(-(f/high)**2))
 return a/(np.std(a)+1e-10)
def tone(phase,coeffs):
 return sum(a*np.sin(phase*i+b) for i,a,b in coeffs)
def echo(a,seconds):
 b=np.zeros_like(a);i=int(seconds*S);b[i:]=a[:-i];return b
rpm=env([(0,1440),(1.45,3470),(2.5,4910),(2.59,4810),(2.77,3075),(3.9,4270),(4.52,4510),(4.7,2950),(6,3090),(7.2,3020),(10.4,2870),(13.9,3200),(14.9,3280),(16,2840),(16.7,2610),(16.9,3520),(17.1,3360),(19,2900),(21.43,2840),(23.7,3020),(26.8,3010),(29.95,4580)])
rpm+=noise(1.2,3.2)*7.4+noise(11,30)*2.3
phase=np.cumsum(rpm/60)*np.pi*2/S
throttle=env([(0,.66),(1,1),(2.46,1),(2.63,.16),(2.84,.94),(4.39,.85),(4.6,.14),(4.8,.54),(6.3,.58),(9,.31),(12.5,.48),(15,.61),(15.5,.1),(16.75,.15),(16.96,.7),(17.4,.07),(18.8,.12),(20,.35),(23,.46),(26.8,.41),(27.4,1),(30,1)])
cabin=env([(0,0),(10.25,0),(10.45,1),(13.25,1),(13.5,0),(19.2,0),(19.43,1),(22.63,1),(22.81,0),(30,0)])
main=tone(phase,[(1,.05,.1),(1.5,.17,.6),(2,.3,1.2),(2.5,.13,0),(3,.17,3),(3.5,.115,.05),(4,.49,.2),(6,.1,2),(8,.17,.45),(12,.09,.2),(16,.044,2),(20,.035,2.5)])
rough=(.5+.25*np.sin(phase*4)+.16*np.sin(phase*1.5))*(.48*noise(58,312)+.22*noise(250,870)+.03*noise(1100,2760))
drive=(main*(1+.065*noise(4,45))+rough)*(.25+.4*throttle)
drive+=.022*np.sin(phase*18)*(1-cabin*.4)*throttle
for j in (2.63,4.57,15.46,16.52,17.24):
 drive+=(.09*np.sin(2*np.pi*79*t)+.055*noise(65,600))*bump(j,.027)
persp=env([(0,.79),(3.12,.73),(3.25,1.1),(5.29,.9),(5.56,.71),(7.6,.66),(8,.86),(10.29,.92),(10.46,.58),(13.3,.56),(13.54,.82),(15.8,.7),(16,1.03),(19.25,1.1),(19.51,.59),(22.69,.57),(22.91,.76),(25.85,.8),(26.24,1.0),(28,.7),(30,.25)])
drive=np.tanh(drive*1.52)*persp
tyre=.077*noise(155,1280)+.025*noise(830,4700)+.057*noise(38,157)
tyre*=speed/21*(1-.23*cabin)
for p in (47,122,238,323):
 for ax in [-1.35,1.35]:tyre+=.028*np.exp(-((meter+ax-p)/1.76)**4)*np.sin(2*np.pi*112*t)
passby=0
for dc,k in [(89,10),(493,12.5)]:
 when=t[np.argmin(abs(meter+k*t-dc))]
 passby+=bump(when,.22)*(.22*noise(80,840)+.074*noise(680,2750)+.093*np.sin(phase*2.1-65*np.log(np.cosh((t-when)*3))))
lr=[]
for i in range(2):
 wind=(.036*noise(46,470)+.012*noise(550,6500))*(speed/15)**1.65*(1-.42*cabin)
 room=.115*echo(drive,.052-.022*i)+.073*echo(drive,.093+.018*i)+.04*echo(drive,.167+.03*i)
 lr.append(drive+room+wind+tyre+passby*(1.12-i*.48)+.007*noise(100,1500))
x=np.stack(lr,axis=1)
x=np.tanh(x*.97)*.87
x*=np.clip(np.minimum(t/.08,(30-t)/.76),0,1)[:,None]
print('peak',abs(x).max(),'rms',np.sqrt(np.mean(x*x)))
with wave.open(str(D/'film/HuangpuGT.wav'),'wb') as w:
 w.setparams((2,2,S,N,'NONE','none'));w.writeframes((x*32767).astype('<i2').tobytes())
