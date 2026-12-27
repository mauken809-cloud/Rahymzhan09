import numpy as np,wave
from scipy.signal import butter,sosfilt
SR=48000;N=17*SR;rng=np.random.default_rng(7)
def env(n,d): return np.exp(-np.arange(n)/SR/d)
def flt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output="sos"),x)
def add(b,x,t,g=1):
    i=int(t*SR); x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*g
def kick():
    n=int(.35*SR);t=np.arange(n)/SR; return np.sin(2*np.pi*(48*t+ 7*(1-np.exp(-t/.03))))*env(n,.11)
def bass(f,d):
    n=int(d*SR);t=np.arange(n)/SR; x=np.tanh(2.2*np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)); return x*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.04)*np.exp(-t/.7)
def clap():
    n=int(.22*SR); x=flt(rng.normal(size=n),[900,6500],"band"); e=env(n,.055); return x*e
def hat(d=.025): 
    n=int(.12*SR); return flt(rng.normal(size=n),7500,"high")*env(n,d)
def pluck(f):
    n=int(.6*SR);t=np.arange(n)/SR; x=sum(np.sin(2*np.pi*f*k*t)/k*np.exp(-t*k/.35) for k in(1,2,3,4,5)); return x*.5
def impact():
    n=int(1.6*SR);t=np.arange(n)/SR; return np.sin(2*np.pi*(34*t+9*(1-np.exp(-t/.06))))*np.exp(-t/.5)+.35*flt(rng.normal(size=n),1800,"low")*np.exp(-t/.22)
def whoosh(d=.34):
    n=int(d*SR);t=np.arange(n)/n; x=rng.normal(size=n); lo=flt(x,[300,1500],"band");hi=flt(x,[1500,7000],"band"); return (lo*(1-t)+hi*t)*np.sin(np.pi*t**1.8)**2
dr=np.zeros(N);bs=np.zeros(N);me=np.zeros(N);fx=np.zeros(N)
roots=[43.65,43.65,51.91,38.89]  # F F Ab Eb
bt=.5
for b in range(2,26):
    t=b*bt; bar=(b//4)%4; f=roots[bar]
    if b%2==0: add(dr,kick(),t,.95)
    if b%4==3: add(dr,kick(),t+.25,.7)
    if b%2==1: add(dr,clap(),t,.55)
    for k in range(4): add(dr,hat(.05 if k==2 else .02),t+k*.125,.16 if k==2 else .09)
    if b%2==0: add(bs,bass(f,.72),t,.55)
    if b%4==3: add(bs,bass(f*1.5,.22),t+.25,.45)
for t in(14.0,14.5,15.0,15.5): add(dr,kick(),t,.7)
for t in(14.5,15.5): add(dr,clap(),t,.35)
add(bs,bass(51.91,.95),14.0,.5);add(bs,bass(38.89,.95),15.0,.5);add(fx,impact(),16.0,.7);add(bs,bass(43.65,.9),16.0,.45)
mel=[349.2,415.3,523.3,415.3,349.2,311.1,415.3,392.0]
for i in range(68):
    t=i*.25
    if i%8 in(0,3,6): add(me,pluck(mel[(i//2)%8]*(1 if i<52 else .5)),t,.17)
    if i%8 in(0,3,6): add(me,pluck(mel[(i//2)%8]),t+.375,.05)
pt=np.arange(N)/SR
pad=sum(np.sin(2*np.pi*f*pt+.6*np.sin(2*np.pi*.3*pt+p)) for f,p in((174.6,0),(207.65,1),(261.6,2)))*.035; me+=pad
add(fx,whoosh(.9),.1,.5)
for t in(1.0,13.0): add(fx,impact(),t,.6)
add(fx,impact(),5.25,.45)
for t in(2.25,3.25,3.75,4.5,5.25,7.0,9.0,10.25,11.5): add(fx,whoosh(),t-.24,.42)
add(fx,whoosh(1.0),12.0,.6)
for k,f in enumerate((1396.9,1661.2,2093)): add(fx,pluck(f),13.7+k*.07,.10)
# sidechain
sc=np.ones(N)
for b in range(2,26,2):
    i=int(b*bt*SR);n=int(.22*SR); sc[i:i+n]=np.minimum(sc[i:i+n],.35+.65*np.linspace(0,1,n))
mus=dr+(bs+me)*sc
vo=np.zeros(N)
for i,t in enumerate((.08,2.38,5.9,12.1,14.95)):
    w=wave.open(f"q{i}.wav"); add(vo,np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,t)
e=flt(np.abs(vo),6,"low",1); duck=1-.8*np.clip(e/.03,0,1)
fade=np.ones(N); n=int(.6*SR); fade[-n:]=np.linspace(1,0,n)
M=(mus*.42+fx*.42)*duck*fade
L=np.stack([M+vo*1.15+np.roll(me,240)*.05,M+vo*1.15+np.roll(me,480)*-.05],1)
L=np.tanh(L*1.05)*.93
w=wave.open("mix.wav","wb");w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((L*32767).astype(np.int16).tobytes())
