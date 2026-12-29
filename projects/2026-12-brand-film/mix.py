import json,subprocess,numpy as np,soundfile as sf,sys,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;DUR=117.0;N=int(DUR*SR)
AT={"01":1.8,"02":6.9,"03":10.6,"04":18.8,"05":22.6,"06":30.6,"07":37.0,"08":45.6,"09":53.3,"10":60.6,"11":67.4,"12":73.0,"13":85.0,"14":90.6,"15":96.6,"16":102.9,"17":108.6}
PICK=json.load(open("pick.json")) if os.path.exists("pick.json") else {}
def bp(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output="sos"),x,axis=0)
vo=np.zeros(N); info={}
for k,at in AT.items():
    x,sr=sf.read(f"tts/{k}_{PICK.get(k,0)}.wav"); assert sr==SR
    a=np.where(np.abs(x)>.012)[0]; x=x[max(0,a[0]-1500):a[-1]+4000]; x=bp(x,75,"high")
    x*=.12/np.sqrt((x[np.abs(x)>.02]**2).mean()); env=np.sqrt(bp(x**2,12,"low",1).clip(1e-9)); x*=np.minimum(1,(.13/env.clip(.13)))**.45
    f=400; x[:f]*=np.linspace(0,1,f); x[-2400:]*=np.linspace(1,0,2400)
    i=int(at*SR); vo[i:i+len(x)]+=x[:N-i]; info[k]=(at,round(at+len(x)/SR,2))
json.dump(info,open("vo.json","w")); print(info)
vo=vo+bp(vo,3200,"high",1)*.25
rng=np.random.default_rng(1); t=np.arange(int(.9*SR))/SR; ir=np.stack([bp(rng.normal(size=len(t)),[250,5000],"band")*np.exp(-t/.2) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
V=vo[:,None]+np.stack([fftconvolve(vo,ir[:,c])[:N] for c in(0,1)],1)*.07
m,_=sf.read("music.wav"); m=m[:N]
act=np.clip(bp(np.abs(vo),3,"low",1)/.03,0,1)
lift=np.interp(np.arange(N)/SR,[0,17,18,59,60,71,72,96,97,101.9,102,111],[1.9,1.9,1.5,1.3,1.1,1.1,.62,.62,1.6,1.4,.62,.8])
M=m*lift[:,None]*.62*(1-.52*act)[:,None]
out=np.tanh((M+V*1.5)*1.0); sf.write("mix_raw.wav",out,SR)
subprocess.run("ffmpeg -v error -y -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=13 -ar 48000 mix.wav",shell=True,check=True)
def r(x,a,b): return round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
for k,(a,b) in info.items(): print(k,"голос",r(V*1.5,a,b),"муз",r(M,a,b))
