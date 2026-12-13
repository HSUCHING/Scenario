"""Stereo location-style ambience. Original synthesis only."""
import numpy as np,wave
R=np.random.default_rng(5493)
rate=48000
n=30*rate
t=np.arange(n)/rate
mix=np.zeros((n,2))
def band(count,low,high,steep=3):
    x=R.normal(0,1,count);f=np.fft.rfftfreq(count,1/rate);f[0]=.0001
    a=np.fft.irfft(np.fft.rfft(x)/np.sqrt((1+(low/f)**(steep*2))*(1+(f/high)**(steep*2))),n=count)
    return a/max(a.std(),1e-8)
def pan(a,b,p):
    a=int(a*rate)
    c=min(n-a,len(b))
    if c>0:mix[a:a+c]+=b[:c,None]*np.sqrt(np.array([[1-p,1+p]]))
env=np.interp(t,[0,2,4.7,6.9,8.4,11,14,14.98,15.4,17,20.75,21.8,23.5,25.1,28,30],[0,.79,.91,.64,1,.61,.84,.55,.14,.23,.1,.22,.61,1,.6,.1])
for j in range(3):
    for lo,hi,v in [(51,118,.042),(117,395,.03),(470,750,.0082),(1830,5700,.0034),(329,341,.003)]:
        gust=np.interp(t,np.arange(0,32,.29),R.uniform(.18,1.33,len(np.arange(0,32,.29))))
        pan(0,band(n,lo,hi,6)*env*v*gust,[0,-.95,.95][j])
def bell(t0,f0,vol,side,decay):
    tt=t[:int(rate*min(20,decay*4))]
    wave=np.zeros_like(tt)
    for i,(mult,amp) in enumerate([(1,.92),(1.003,.43),(2.018,.9),(2.347,.32),(3.14,.29),(4.18,.35),(5.38,.089),(6.86,.063),(8.99,.045),(13.31,.032)]):
        wave+=amp*np.cos(2*np.pi*f0*mult*tt+R.random()*3)*np.exp(-tt*(1+i**1.46*.3)/decay)
    wave+=band(len(tt),110,1600)*.21*np.exp(-tt*24)
    wave*=vol*(1-np.exp(-tt*125))
    pan(t0,wave,side)
    for j in range(55):
        delay=R.uniform(.069,1.47)
        pan(t0+delay,wave*(.111*np.exp(-delay*1.3)),R.uniform(-1,1))
bell(.84,87.2,.057,-.18,5.1)
bell(7.58,785.8,.008,.62,1.65)
bell(8.14,782.18,.005,.57,1.17)
bell(13.64,523,.008,-.62,1.46)
bell(21.83,65.64,.079,.21,5.15)
bell(25.57,392.4,.007,-.76,1.28)
for j in range(95):
    sec=R.uniform(15.2,20.92);tt=t[:2400]
    pan(sec,band(len(tt),760,3300)*np.exp(-tt*R.uniform(75,680))*R.uniform(.0006,.006),R.uniform(-.75,.75))
mix*=np.minimum(np.minimum(t*1.4,1),np.clip((30-t)/2.15,0,1))[:,None]
mix*=.68/np.max(np.abs(mix))
with wave.open('production/山风与钟声.wav','wb')as f:
    f.setparams((2,2,rate,n,'NONE','not compressed'))
    f.writeframes((mix*32767).astype('<i2').tobytes())
