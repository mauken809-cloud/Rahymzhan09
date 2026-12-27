"""zvuk.py ПАПКА_ГОЛОСА ВЫХОД.wav — спокойная музыка (синтез, без чужих прав) + голос; пишет voice в plan.json. zvuk.py - ВЫХОД.wav: только музыка."""
import json,os,sys,wave,subprocess
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
D=os.path.dirname(os.path.abspath(__file__)); p=json.load(open(D+"/plan.json",encoding="utf-8")); SR=48000; T=p["duration"]; N=int(T*SR); r=np.random.default_rng(5); t=np.arange(N)/SR
f=lambda x,k,m,o=2:sosfilt(butter(o,k,m,fs=SR,output="sos"),x)
CH=[[146.8,220,277.2,329.6],[123.5,185,246.9,293.7],[98,196,246.9,370],[110,220,277.2,329.6]]   # Dmaj7 · Bm7 · Gmaj7 · A
L=np.zeros(N);R=np.zeros(N);k=0;bar=4.0
while k*bar<T:
    c=CH[k%4]; a=int(k*bar*SR); n=min(N-a,int(6*SR)); u=np.arange(n)/SR; e=np.clip(u/1.6,0,1)*np.clip((6-u)/2.2,0,1); e=e*e*(3-2*e)
    for i,q in enumerate(c):
        for d,g in((-.7,0),(.6,1)):
            s=(np.sin(2*np.pi*(q+d)*u+i)+.28*np.sin(4*np.pi*(q+d)*u)+.08*np.sin(6*np.pi*q*u))*e*.055*(1+.15*np.sin(2*np.pi*.17*u+i)); (R if g else L)[a:a+n]+=s; (L if g else R)[a:a+n]+=s*.45
    b=np.sin(2*np.pi*c[0]/2*u)*e*.12; L[a:a+n]+=b; R[a:a+n]+=b
    for j,(w,h) in enumerate(((0,2),(1,3),(1.5,1),(2.5,2),(3,3))):   # мягкие ноты фортепиано
        s0=max(0,a+int((w+r.normal()*.012)*SR)); m=min(N-s0,int(3*SR)); 
        if m<=0: continue
        v=np.arange(m)/SR; q=c[h]*2; g=(.05+.012*r.random())*(np.sin(2*np.pi*q*v)+.35*np.sin(4*np.pi*q*v)*np.exp(-v*3)+.12*np.sin(6*np.pi*q*v)*np.exp(-v*6))*np.exp(-v*1.5)*np.clip(v/.006,0,1); pan=.35+.3*(j%2); L[s0:s0+m]+=g*(1-pan)*1.5; R[s0:s0+m]+=g*pan*1.5
    k+=1
ir=r.normal(size=(int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.3)[:,None]; ir=np.stack([f(ir[:,i],3200,"low") for i in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
M=np.stack([x*.75+fftconvolve(x,ir[:,i])[:N]*.55 for i,x in enumerate((L,R))],1); air=f(r.normal(size=N),[300,1400],"band")*.004*(1+.5*np.sin(2*np.pi*.11*t)); M+=air[:,None]
vo=np.zeros(N)
if sys.argv[1]!="-":
    for i,at in enumerate(p["voice_at"]):
        raw=subprocess.run(["ffmpeg","-v","error","-i",f"{sys.argv[1]}/{i}.wav","-af","highpass=f=80,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=6500:t=q:w=1.2:g=-2,acompressor=threshold=-22dB:ratio=2.5:attack=12:release=180","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout; x=np.frombuffer(raw,np.float32).copy()
        h=np.abs(x)>.012; q=np.flatnonzero(h); x=x[max(0,q[0]-2400):q[-1]+7200]; x[:480]*=np.linspace(0,1,480); x[-4800:]*=np.linspace(1,0,4800); x*=.13/np.sqrt((x[np.abs(x)>.02]**2).mean()); a=int(at*SR); x=x[:N-a]; vo[a:a+len(x)]+=x; print(i,"голос",at,"→",round(at+len(x)/SR,2))
duck=1-.55*np.clip(f(np.abs(vo),3,"low",1)/.035,0,1); wet=fftconvolve(vo,ir[:,0]*np.exp(-np.arange(len(ir))/SR*3))[:N]
fd=np.clip(t/.5,0,1)*np.clip((T-t)/1.6,0,1); O=M*duck[:,None]*1.15+vo[:,None]*1.2+wet[:,None]*.09; O=np.tanh(O*fd[:,None])
w=wave.open(sys.argv[2],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((O*32000).astype(np.int16).tobytes()); w.close(); print("звук ->",sys.argv[2],"пик",round(float(np.abs(O).max()),2))
