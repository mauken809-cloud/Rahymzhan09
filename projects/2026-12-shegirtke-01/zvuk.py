"""Черновой звук: голоса Piper (ISSAI KazakhTTS), музыка и эффекты синтезированы. python3 zvuk.py ГОЛОСА_ПАПКА ВЫХОД.wav"""
import sys,wave,json,os,numpy as np
from piper import PiperVoice,SynthesisConfig
g,out=sys.argv[1:3]; R=44100; rng=np.random.default_rng(3)
v=PiperVoice.load(g+"/v.onnx",config_path=g+"/v.onnx.json")
# (кадр, голос, фраза, минимальная длина кадра, пауза до речи)
S=[("1","B","Бауырым, нан бітіпті! Ақша берші.",0,.5),("2","A","Мә, ақша. Тек нан ал! Тек нан!",0,.25),
("3","B","Ойбай! Стрит Кинг! Мына күртешені қара!",0,.6),("4",None,"",3.0,0),("5","A","Нан қайда?!",0,.35),
("6","B","Нан ертең қатып қалады. Ал стиль қалады!",0,.3),("7","A","Тоқта, ей!",2.8,.3),("8","A","Маған да осындай керек!",3.2,.6),("F","B","Стрит Кинг. Стиль осында!",3.6,.5)]
from faster_whisper import WhisperModel; import difflib,re
ASR=WhisperModel("small",compute_type="int8",local_files_only=True,cpu_threads=1)
def norm(x): return re.sub(r"[^а-яәғқңөұүһі]","",x.lower())
def say(t,who):
    best=(-1,None,"")
    for _ in range(6):
        a=say1(t,who); x=np.interp(np.arange(0,len(a),R/16000),np.arange(len(a)),a); x=np.pad(x,8000).astype(np.float32)
        h="".join(z.text for z in ASR.transcribe(x,language="kk",beam_size=1)[0]); q=difflib.SequenceMatcher(None,norm(h),norm(t)).ratio()
        if q>best[0]: best=(q,a,h)
    print(round(best[0],2),t,"→",best[2],flush=True); return best[1]
def say1(t,who):  # высота и подача под характер примера: старший хрипловатый, в гневе срывается на крик
    ang=who=="A" and t.rstrip()[-2:]=="?!" or t.startswith("Тоқта")
    sp,ls,pit,dr=(1,1.75,1.45,1.6) if ang else (1,1.4,1.25,1.2) if who=="A" else (0,1.25,1.15,1.1)
    f=g+"/_t.wav"
    with wave.open(f,"wb") as w: v.synthesize_wav(t,w,syn_config=SynthesisConfig(speaker_id=sp,length_scale=ls))
    w=wave.open(f); a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768; n=int(len(a)/w.getframerate()*R/pit)
    a=np.interp(np.linspace(0,len(a)-1,n),np.arange(len(a)),a)
    i=np.where(abs(a)>.02)[0]; a=a[i[0]:i[-1]+int(.05*R)]; a=a/abs(a).max(); a=np.tanh(a*dr)/np.tanh(dr)
    if who=="A": a=a*(1+.06*np.sin(2*np.pi*(38 if ang else 31)*np.arange(len(a))/R))  # хрипотца
    return a/abs(a).max()*(.85 if ang else .72)
T=[];t=0;L=[]
for k,who,tx,mn,pre in S:
    a=say(tx,who) if who else np.zeros(0); d=max(mn,pre+len(a)/R+.35); d=round(d*24)/24
    T.append(dict(k=k,who=who,text=tx.replace("Стрит Кинг","STREET.KING"),t0=round(t,3),d=round(d,3),v0=round(t+pre,3),v1=round(t+pre+len(a)/R,3))); L.append((t+pre,a)); t+=d
N=int(t*R)+1; vo=np.zeros(N+R); mu=np.zeros(N+R); fx=np.zeros(N+R)
def put(b,at,x,k=1.):
    i=int(at*R); x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*k
def E(d,dec): return np.exp(-np.arange(int(d*R))/R*dec)
def tone(f,d,dec=6): x=np.arange(int(d*R))/R; return (np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x))*E(d,dec)*np.minimum(1,x/.004)
def noise(d,dec,hp=0):
    x=rng.standard_normal(int(d*R)); 
    if hp: x=np.diff(x,prepend=0)
    return x*E(d,dec)
def kick(): x=np.arange(int(.25*R))/R; return np.sin(2*np.pi*(48*x+4*(1-np.exp(-x*28))))*np.exp(-x*13)
for at,a in L: put(vo,at,a)
W={x["k"]:x for x in T}; m=lambda n:440*2**((n-69)/12)
# сверчки и крадущаяся пиццикато до магазина
for at in np.arange(.1,W["3"]["t0"],.62):
    for j in range(3): put(fx,at+j*.045,tone(4300,.03,60),.035)
q=60/112
def pizz(a,b):
    n=[45,52,57,52,44,52,56,52]
    for i,at in enumerate(np.arange(a,b-.1,q/1)): put(mu,at,tone(m(n[i%8]),.4,9),.16)
pizz(0,W["3"]["t0"])
# магазин: «озарение»
a=W["3"]["t0"]; d=W["3"]["d"]; x=np.arange(int(d*R))/R
for n in (60,64,67,72,76): mu[int(a*R):int(a*R)+len(x)]+=np.sin(2*np.pi*m(n)*x*(1+.0006*np.sin(5*x)))*.035*np.minimum(1,x/.5)*np.minimum(1,(d-x)/.3)
for i,n in enumerate((84,88,91,96,100)): put(fx,a+.05+i*.07,tone(m(n),1.2,4),.06)
# бит 120 BPM
def beat(a,b,k=1.):
    q=.5; bass=[33,33,36,31]
    for i,at in enumerate(np.arange(a,b-.05,q/2)):
        if i%4==0 or i%16==14: put(mu,at,kick(),.5*k)
        if i%8==4: put(mu,at,noise(.18,22),.10*k)
        put(mu,at,noise(.04,90,1),.04*k)
        if i%4 in(0,3): put(mu,at,tone(m(bass[(i//8)%4]+12),.35,6),.22*k)
        if i%8 in(2,5,7): put(mu,at,tone(m(bass[(i//8)%4]+36),.25,10),.08*k)
beat(W["4"]["t0"],W["5"]["t0"])
put(fx,W["5"]["t0"],tone(m(38),.9,4),.28)                                   # пауза и «дум»
beat(W["6"]["t0"],W["7"]["t0"],.55)
a=W["7"]["t0"]; b=a+W["7"]["d"]                                              # погоня
for i,at in enumerate(np.arange(a,b-.05,.15)):
    put(mu,at,tone(m([57,60,64,60,56,59,64,59][i%8]),.14,14),.17); put(fx,at,noise(.05,70),.05)
x=np.arange(int(.35*R))/R; put(fx,a,rng.standard_normal(len(x))*np.sin(np.pi*x/.35)**2,.07)
beat(W["8"]["t0"],t-.6,.8)
for n in (57,64,69,73): put(mu,W["F"]["t0"],tone(m(n),2.8,1.3),.09)
duck=np.convolve((abs(vo)>.03).astype(float),np.ones(int(.18*R))/int(.18*R),"same"); mu*=1-.6*np.clip(duck*2,0,1)
y=(vo+mu*.8+fx)[:N]; y=np.tanh(y*1.15); y[-int(.4*R):]*=np.linspace(1,0,int(.4*R)); y=y/abs(y).max()*.89
with wave.open(out,"wb") as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((y*32767).astype(np.int16).tobytes())
json.dump(T,open(os.path.dirname(os.path.abspath(__file__))+"/plan.json","w"),ensure_ascii=False,indent=1)
for z in T: print(z)
