import json,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;DUR=96.0;N=int(DUR*SR)
#  id: (файл, басталуы, темп, тон)
L={"0":("0_a2",.12,1.2,.95),"1":("1_a1",7.2,1.12,1),"2":("2_a1",15.7,1.12,1),"3":("3_a1",24.6,1.12,1),"4":("4_v2",37.6,1.12,.98),"5":("5_a2",45.8,1.1,1),"6":("6_a3",55.0,1.0,1),"7":("7_a1",66.8,1.1,1),"8":("8_a1",76.2,1.08,1)}
def bp(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output="sos"),x,axis=0)
def gaps(x,cap):
    h=480; e=np.sqrt(np.convolve(x**2,np.ones(960)/960,"same"))[::h]; q=e<.05*e.max(); keep=np.ones(len(x),bool); i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            n=(j-i)*h; c=int(cap*SR)
            if n>c and i>0 and j<len(q): a=i*h+c//2; keep[a:a+n-c]=False
            i=j
        else: i+=1
    out=[];d=np.flatnonzero(np.diff(keep.astype(int))); 
    y=x.copy(); 
    for p in d: y[max(0,p-240):p+240]*=.3   # тыныш жерде кесіледі
    return y[keep]
vo=np.zeros(N); info={}
for k,(f,at,tp,pt) in L.items():
    x,sr=sf.read(f"tts2/{f}.wav"); a=np.where(np.abs(x)>.015)[0]; x=gaps(x[max(0,a[0]-960):a[-1]+3000],.12 if k=="0" else .24); sf.write("t1.wav",x,SR)
    subprocess.run(["ffmpeg","-v","error","-y","-i","t1.wav","-af",f"rubberband=tempo={tp}:pitch={pt}:formant=preserved:pitchq=quality","t2.wav"],check=True); x,_=sf.read("t2.wav")
    x=bp(x,75,"high"); x*=.12/np.sqrt((x[np.abs(x)>.02]**2).mean()); env=np.sqrt(bp(x**2,12,"low",1).clip(1e-9)); x*=np.minimum(1,(.12/env.clip(.12)))**.5
    x[:300]*=np.linspace(0,1,300); x[-1500:]*=np.linspace(1,0,1500); i=int(at*SR); vo[i:i+len(x)]+=x[:N-i]; info[k]=(at,round(at+len(x)/SR,2))
json.dump(info,open("vo.json","w")); print(info); sf.write("vo.wav",vo,SR)
vo=vo+bp(vo,3200,"high",1)*.22; rng=np.random.default_rng(1); t=np.arange(int(.5*SR))/SR; ir=np.stack([bp(rng.normal(size=len(t)),[250,5000],"band")*np.exp(-t/.11) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
V=(vo[:,None]+np.stack([fftconvolve(vo,ir[:,c])[:N] for c in(0,1)],1)*.05)*1.5
m,_=sf.read("music.wav"); act=np.clip(bp(np.abs(vo),3,"low",1)/.03,0,1)
lift=np.interp(np.arange(N)/SR,[0,3,3.4,15,15.1,45,54,66,75,75.1,83.9,84,90,96],[.75,.8,2.0,2.0,1.6,1.3,.62,.62,.62,1.7,1.6,.62,.75,1.2])
M=m*lift[:,None]*.62*(1-.5*act)[:,None]
# атмосфера: жел, қала, жаңбыр
A=np.zeros((N,2)); ts=np.arange(N)/SR
def amb(a,b,f,g,mod=.0):
    w=np.clip(np.minimum((ts-a)/.4,(b-ts)/.4),0,1); i=np.flatnonzero(w); s=slice(i[0],i[-1]+1); z=bp(rng.normal(size=(len(i),2)),f,"band"); A[s]+=z*(w[s]*g*(1+mod*np.sin(2*np.pi*.31*ts[s])))[:,None]
amb(3,12.2,[200,900],.05,.5); amb(30.3,33,[1800,8000],.035); amb(51.2,54,[200,900],.045,.5); amb(77.6,80.3,[200,1000],.05,.4)
def whoosh(t0,d=.5,g=.1):
    n=int(d*SR); u=np.arange(n)/n; z=bp(rng.normal(size=(n,2)),[500,5000],"band")*(np.sin(np.pi*u)**2)[:,None]*g; i=int((t0-d*.6)*SR); A[i:i+n]+=z
for t0 in (15,24,36,45,55.5,56.6,57.75,59.25,60.75,61.9,63,64.1,68,70,72): whoosh(t0)
sf.write("mix_raw.wav",np.tanh(M+V+A),SR)
subprocess.run("ffmpeg -v error -y -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav",shell=True,check=True)
r=lambda x,a,b:round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
for k,(a,b) in info.items(): print(k,"дауыс",r(V,a,b),"музыка",r(M,a,b))
