#!/usr/bin/env python3
"""Сведение: живая речь + собственный бит (120 BPM). zvuk.py plan.json ГОЛОС.wav|- ВЫХОД.wav  ('-' = без голоса)"""
import json,subprocess,sys,tempfile,wave,os
import numpy as np
from scipy.signal import butter,sosfilt
SR=48000; rng=np.random.default_rng(7)
def tm(d): return np.arange(int(d*SR))/SR
def flt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output="sos"),x)
def kick(): t=tm(.35); return np.sin(2*np.pi*(48*t+7*(1-np.exp(-t/.03))))*np.exp(-t/.11)
def clap(): t=tm(.22); return flt(rng.normal(size=len(t)),[900,6500],"band")*np.exp(-t/.055)
def hat(d): t=tm(.12); return flt(rng.normal(size=len(t)),7500,"high")*np.exp(-t/d)
def impact(): t=tm(1.6); return np.sin(2*np.pi*(34*t+9*(1-np.exp(-t/.06))))*np.exp(-t/.5)+.35*flt(rng.normal(size=len(t)),1800,"low")*np.exp(-t/.22)
def stab(fr,d=.42): t=tm(d); return sum(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*1.002*t)+.12*np.sin(6*np.pi*f*t) for f in fr)*np.exp(-t/.16)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.05)
def bass(f,d): t=tm(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t))*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.03)
PROG=[(43.65,[174.6,207.7,261.6,311.1]),(34.65,[138.6,174.6,207.7,261.6]),(51.91,[155.6,207.7,261.6,311.1]),(38.89,[155.6,196,233.1,293.7])]
def main(plan,voice,out):
    p=json.load(open(plan,encoding="utf-8")); D=p["duration"]; N=int(D*SR)
    def add(b,x,t,g=1):
        i=int(t*SR); x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*g
    if voice=="-": V=np.zeros(1); p["voice"]=[]
    else:
     t=tempfile.mktemp(".wav"); subprocess.run(["ffmpeg","-v","error","-y","-i",voice,"-ac","1","-ar",str(SR),"-af","highpass=f=90",t],check=True)
     w=wave.open(t); V=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768; os.remove(t)
    vo=np.zeros(N)
    for a in p["voice"]:
        x=V[int(a["from"]*SR):int(a["to"]*SR)].copy(); f=int(.025*SR); x[:f]*=np.linspace(0,1,f); x[-2*f:]*=np.linspace(1,0,2*f)
        act=x[np.abs(x)>.02]; g=.16/np.sqrt((act**2).mean()) if len(act) else 1
        if "boost_after" in a:
            k=int(a["boost_after"]*SR); r=np.ones(len(x)); r[k:]=a.get("boost",2.4); r[max(0,k-2400):k]=np.linspace(1,a.get("boost",2.4),k-max(0,k-2400)); x*=r
        add(vo,np.tanh(x*g*1.3)/1.3,a["at"])
    dr,bs,ch,fx=(np.zeros(N) for _ in range(4)); end=int((D-1.5)*2); logo=p.get("logo_at")
    for b in range(end):
        t=b*.5; f,cd=PROG[(b//4)%4]
        add(dr,kick(),t,.8); add(dr,hat(.045),t+.25,.13); add(dr,hat(.015),t+.125,.05); add(dr,hat(.015),t+.375,.05)
        if b%2: add(dr,clap(),t,.3)
        add(bs,bass(f,.2),t+.25,.42)
        if b%4==3: add(bs,bass(f*1.5,.11),t+.375,.36)
        if b%4!=2: add(ch,stab(cd),t+(0 if b%4==0 else .25),.075)
    add(dr,kick(),end*.5,.8); add(bs,bass(43.65,1.2),end*.5,.4); add(ch,stab(PROG[0][1],1.2),end*.5,.12)
    e=ch.copy()
    for k,g in((.375,.4),(.75,.18)): n=int(k*SR); ch[n:]+=e[:-n]*g
    if logo is not None: add(fx,impact(),logo,.4)
    sc=np.ones(N)
    for b in range(end): i=int(b*.5*SR); n=int(.2*SR); s=sc[i:i+n]; s[:]=np.linspace(.3,1,n)[:len(s)]
    duck=1-.6*np.clip(flt(np.abs(vo),5,"low",1)/.035,0,1); fade=np.ones(N); n=int(.8*SR); fade[-n:]=np.linspace(1,0,n)
    fo=np.zeros(N)
    if p.get("foley"):  # живые звуки самой съёмки (лента, коробка) под музыкой
        for c in p["clips"]:
            if c.get("logo") or c.get("rate",1)!=1 or c.get("foley_sec")==0: continue
            r=subprocess.run(["ffmpeg","-v","error","-ss",str(c["from"]),"-t",str(min(c["end"]-c["at"],c.get("foley_sec",99))),"-i",c.get("file",p["source"]),"-ac","1","-ar",str(SR),"-af","highpass=f=250,afftdn=nr=20:nf=-45","-f","f32le","-"],capture_output=True,check=True)
            x=np.frombuffer(r.stdout,np.float32).copy(); n=int(.03*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); add(fo,x,c["at"])
        fo=np.tanh(fo*p["foley"])*.3
    M=((dr*.5+(bs+ch)*sc)*.5*p.get("music",1)+fx*.4)*duck*fade+fo; wd=np.roll(ch*sc,500)*.12*duck*fade
    L=np.tanh(np.stack([M+vo*1.25+wd,M+vo*1.25-wd],1)*1.1)*.9
    w=wave.open(out,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((L*32767).astype(np.int16).tobytes()); w.close(); print("звук ->",out)
if __name__=="__main__": main(*sys.argv[1:4])
