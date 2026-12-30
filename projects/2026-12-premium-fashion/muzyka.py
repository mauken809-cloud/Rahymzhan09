"""Музыка и звуки ролика. Своя композиция, 96 BPM. python3 muzyka.py ВЫХОД.wav"""
import mido,subprocess,sys,os,tempfile,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; DUR=25.625; B=.625; N=int(DUR*SR); rng=np.random.default_rng(3); T=tempfile.mkdtemp()
CH=[(26,[53,57,60,64]),(26,[53,57,60,64]),(34,[53,57,62,65]),(31,[53,58,62,65]),(26,[53,57,60,64]),(34,[53,57,62,65]),(31,[55,58,62,65]),(26,[53,57,62,64]),(34,[53,57,62,65]),(26,[53,57,62,64])]
tr={k:[] for k in("piano","pad","str","cello")}; PR=dict(piano=0,pad=89,str=49,cello=42)
def n(k,p,s,d,v): tr[k].append((s,d,p,int(v)))
for b,(r,v) in enumerate(CH):
    t=b*4
    for x in v: n("pad",x,t,4.2,46 if b<7 else 58)
    if b>=3:
        for x in v[1:]: n("str",x,t,4.1,34+4*min(b,8))
    if b in(2,3,4,5,6): n("cello",r+12,t,4,58)
    m=[[(0,69,3)],[(0,69,1.5),(1.5,72,2)],[(0,74,1.5),(2.5,72,1)],[(0,70,1.5),(1.5,69,.5),(2,65,2)],[(0,69,1.5),(1.5,72,.5),(2,76,2)],[(0,77,1.5),(1.5,76,.5),(2,74,2)],[(0,74,1.5),(1.5,70,.5),(2,72,1)],[(1,69,2)],[(0,74,1.5),(2,72,1.5)],[(0,69,1),(1,74,1),(2,81,2)]][b]
    if b<10:
        for a,p,d in m: n("piano",p,t+a,d+1.5,60 if b<7 else 54); 
        n("piano",r+12,t,4,50)
st={}
for k,ns in tr.items():
    m=mido.MidiFile(ticks_per_beat=480); q=mido.MidiTrack(); m.tracks.append(q); q.append(mido.MetaMessage("set_tempo",tempo=int(B*1e6))); q.append(mido.Message("program_change",program=PR[k])); ev=[]
    for s,d,p,v in ns: s+=.012*rng.random(); ev+=[(s,1,p,v),(s+d,0,p,0)]
    ev.sort(key=lambda e:e[:2]); l=0
    for s,on,p,v in ev: x=int(s*480); q.append(mido.Message("note_on" if on else "note_off",note=p,velocity=v,time=x-l)); l=x
    m.save(T+"/a.mid"); subprocess.run(["fluidsynth","-ni","-g","0.5","-r",str(SR),"-R","0","-C","0","-F",T+"/a.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2",T+"/a.mid"],check=True,capture_output=True)
    x,_=sf.read(T+"/a.wav",always_2d=True); y=np.zeros((N,2)); L=min(N,len(x)); y[:L]=x[:L]; st[k]=y
def f(x,c,k,o=2): return sosfilt(butter(o,c,k,fs=SR,output="sos"),x,axis=0)
def tm(d): return np.arange(int(d*SR))/SR
def nz(d): return rng.normal(size=int(d*SR))
def add(b,x,t,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,N-i)]; b[i:i+len(x),0]+=x*g*(1-max(0,pan)); b[i:i+len(x),1]+=x*g*(1+min(0,pan))
kick=lambda:(lambda t:np.sin(2*np.pi*(46*t+5*(1-np.exp(-t/.035))))*np.exp(-t/.17)*np.minimum(1,t/.003))(tm(.6))
def sub(fr,d): t=tm(d); return np.tanh(1.4*np.sin(2*np.pi*fr*t))*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.06)
def hat(d=.03): return f(nz(.12),8500,"high")*np.exp(-tm(.12)/d)
def snap(): t=tm(.25); return f(nz(.25),[1300,5200],"band")*(np.exp(-t/.03)+.35*np.exp(-t/.09))
def swell(d): t=tm(d); return f(nz(d),[500,5000],"band")*(t/d)**3*np.minimum(1,(d-t)/.04)
def air(d=.9): t=tm(d); return f(nz(d),[700,3800],"band")*np.sin(np.pi*t/d)**2
def zipper(d=.75):
    t=tm(d); r=60+190*np.sin(np.pi*t/d)**.7; ph=np.cumsum(r)/SR; return f(nz(d),[2400,9500],"band")*np.exp(-(ph%1)/.16)*np.sin(np.pi*t/d)**.6
def low(): t=tm(2.6); return np.sin(2*np.pi*(33*t+4*(1-np.exp(-t/.12))))*np.exp(-t/.8)*np.minimum(1,t/.012)
def bell(): t=tm(3); return sum(a*np.sin(2*np.pi*q*t)*np.exp(-t/e) for a,q,e in((1,1760,.9),(.5,2637,.6),(.25,4699,.3)))*np.minimum(1,t/.004)
dr=np.zeros((N,2)); bs=dr.copy(); fx=dr.copy(); sc=np.ones(N)
for b in range(4,29):          # пульс от 2,5 до 18,1 с
    t=b*B; h=b%4
    if h in(0,2) or b>=18: add(dr,kick(),t,.62 if h==0 else .5); i=int(t*SR); w=int(.28*SR); sc[i:i+w]=np.minimum(sc[i:i+w],np.linspace(.45,1,w))
    if b>=10 and h in(1,3): add(dr,snap(),t,.15,.1)
    if b>=6: add(dr,hat(),t+B/2,.075,.25); add(dr,hat(.014),t+B/4,.035,-.3); add(dr,hat(.014),t+3*B/4,.04,-.3)
F=lambda m:440*2**((m-69)/12)
for b,(r,_) in enumerate(CH[:7]):
    if b: add(bs,sub(F(r+12),B*1.4),b*4*B,.3); add(bs,sub(F(r+12),B*.4),b*4*B+1.75*B,.24); add(bs,sub(F(r+12),B*1.3),b*4*B+2.5*B,.27)
add(bs,sub(F(26),2.4),0,.12)
for t,g in((0,.35),(2.5,.42),(10,.3),(18.125,.55),(22.5,.3)): add(fx,low(),t,g)
for t,d,g in((1.1,1.4,.09),(8.6,1.4,.08),(15.9,2.2,.16)): add(fx,swell(d),t,g)
for t in(3.35,5.85,7.1,10.85,12.75,15.2): add(fx,air(),t,.05,rng.uniform(-.4,.4))
add(fx,zipper(),2.75,.13,.1); add(fx,bell(),10,.035); add(fx,bell(),18.3,.04); add(fx,bell(),22.6,.03,.2)
for t in(4.06,4.69,5.31,5.94,10.3,10.95): s=f(nz(.2),[90,900],"band")*np.exp(-tm(.2)/.035); add(fx,s,t,.14)   # шаги
G=dict(piano=1.25,pad=.75,str=.6,cello=.75); mus=sum(st[k]*G[k] for k in st); mus/=np.abs(mus).max(); mus[:,0]=mus[:,0]*sc; mus[:,1]*=sc
mus=f(mus,35,"high"); e=np.interp(np.arange(N)/SR,[0,2.5,18,18.125,25.625],[.6,.75,1,.9,.9])[:,None]
t=tm(2.8); ir=np.stack([f(nz(2.8),[200,6000],"band")*np.exp(-t/.6) for _ in"ab"],1); ir/=np.sqrt((ir**2).sum(0))
dry=mus*e*.55+dr*.62+bs*sc[:,None]*.8+fx; send=mus*e*.55+fx*.5+dr*.05
wet=np.stack([fftconvolve(send[:,c],ir[:,c])[:N] for c in(0,1)],1); out=dry+wet*.32
out*=np.interp(np.arange(N)/SR,[0,.15,23.6,DUR],[0,1,1,0])[:,None]; out=np.tanh(out*1.15); out*=.89/np.abs(out).max()
sf.write(sys.argv[1],out,SR)
print([round(20*np.log10(np.sqrt((out[int(i*1.25*SR):int((i+1)*1.25*SR)]**2).mean())+1e-9),1) for i in range(20)])
