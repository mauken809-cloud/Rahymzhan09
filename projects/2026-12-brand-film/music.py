# Оригинал музыка: партитура -> FluidR3 (MIT) сэмплдары + синтез соққылар. 80 BPM, такт = 3 с
import mido,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; DUR=96.0; TPB=480; BEAT=.75
rng=np.random.default_rng(5)
# (бар, аккорд: бас + дауыстар)
C={"Dm":(38,[62,65,69]),"Bb":(34,[62,65,70]),"F":(41,[60,65,69]),"C":(36,[60,64,67]),"Gm":(43,[62,67,70]),"A":(33,[61,64,69]),"Am":(33,[60,64,69]),"D":(38,[62,66,69]),"G":(31,[59,62,67])}
prog=["Dm", "Dm","Bb","F","C", "Dm","Bb","C", "Dm","Gm","Bb","A", "F","C","Bb", "Dm","Bb","C", "Dm","Bb","F","C", "Bb","C","Dm", "Bb","F","C", "F","Bb","F","F"]
def sec(b): return 0 if b<1 else 1 if b<5 else 2 if b<8 else 3 if b<12 else 4 if b<15 else 5 if b<18 else 6 if b<22 else 7 if b<25 else 8 if b<28 else 9
tr={}  # name -> (program, notes)
P={"piano":0,"pad":89,"str":48,"cello":42,"spic":45,"brass":61,"choir":52,"horn":60,"trem":44,"harp":46}
for k in P: tr[k]=[]
def n(t,p,s,d,v): tr[t].append((s,d,p,int(max(1,min(127,v)))))
mel={2:[(2,69,2),(3,72,1)],3:[(0,74,2),(2.5,72,1.5)],4:[(0,67,3)]}
theme=[[(0,69,1.5),(1.5,72,.5),(2,74,2)],[(0,77,1.5),(1.5,76,.5),(2,74,2)],[(0,72,1.5),(1.5,74,.5),(2,77,2)],[(0,76,3),(3,79,1)]]
for b,c in enumerate(prog):
    r,v=C[c]; t=b*4; s=sec(b)
    g={0:.3,1:.5,2:.6,3:.55,4:.7,5:.75,6:1,7:1,8:.6,9:1}[s]
    n("pad",r+12,t,4.1,60*g+10); [n("pad",x,t,4.1,45*g+10) for x in v]
    if s==0:
        for x in(26,38,45): n('brass',x+12,0,1.2,118); n('brass',x+12,2.667,1.3,125); n('cello',x+12,0,1.2,110)
        for i in range(12): n('spic',[62,65,69,74][i%4],i/3,.25,80+i*3)
    if s==1:
        for i in range(8): n('spic',r+24,t+i*.5,.3,44+(i%2==0)*10)
    if s in(1,8):
        for i,x in enumerate([r+12,v[0],v[1],v[2]]): n("piano",x,t+i*1.0,3.5,48+i*3)
        for a,p,d in mel.get(b,[]) : n("piano",p+12 if b else p,t+a,d,62)
        if s==8:
            for a,p,d in theme[b%2]: n("piano",p,t+a,d,66)
            n("trem",v[0],t,4,45+14*(b-25)); n("trem",v[2],t,4,45+14*(b-25))
    if s==2:
        for i in range(8): n("piano",([r+24]+v+[v[1]+12,v[2],v[1],v[0]])[i],t+i*.5,1,50+(i%4==0)*10)
        n("cello",r+12,t,4,62); n("cello",[69,67,65][b-5],t,4,60)
    if s==3:
        n("cello",r+12,t,4,74); n("str",v[0]-12,t,4,46); n("str",v[1]-12,t,4,46)
        if b!=11: n("piano",r+12,t,4,62); n("piano",v[2],t+1.5,2,46); n("piano",v[2]+1 if b in(8,10) else v[1],t+2.5,2,42)
        if b==11: n("trem",61,t,4,60); n("trem",64,t,4,60)
    if s in(4,5):
        for i in range(8): n("piano",([r+24]+v+[v[1]+12,v[2],v[1],v[0]])[i],t+i*.5,1,54+(i%4==0)*10)
        for x in v: n("str",x,t,4.05,52 if s==4 else 60)
        n("cello",r+12,t,4,64)
        for a,p,d in theme[(b-12)%4]: n("harp" if s==4 else "horn",p,t+a,d,66 if s==4 else 62)
        if s==5:
            for i in range(8): n("spic",r+24 if i%4 else r+12,t+i*.5,.3,60+(i%2==0)*12)
    if s in(6,7,9) and b<31:
        for x in v+[v[0]+12]: n("str",x,t,4.05,88)
        for x in(r,r+12): n("cello",x if x>=36 else x+12,t,4,92)
        for x in v: n("choir",x,t,4.05,74)
        n("brass",r+12,t,3.6,78); [n("brass",x-12,t,3.6,64) for x in v]
        for a,p,d in theme[b%4]: n("horn",p-12,t+a,d,94); n("str",p+12,t+a,d,96); n("piano",p+12,t+a,d,82)
        if s!=9:
            for i in range(16): n("spic",[r+24,v[0],v[1],v[2]][i%4],t+i*.25,.22,66+(i%4==0)*26)
        else: [n("piano",x,t+i*.5,2,64) for i,x in enumerate([r+24]+v+[v[0]+12,v[1]+12,v[2]+12])]
    if b==31:
        for x in [41,53,60,65,69]: n("str",x,t,8,62); n("piano",x,t,8,60)
        n("piano",77,t+2,6,56); n("piano",81,t+3,5,50); n("choir",65,t,7,48)
stems={}
for k,ns in tr.items():
    m=mido.MidiFile(ticks_per_beat=TPB); T=mido.MidiTrack(); m.tracks.append(T); T.append(mido.MetaMessage("set_tempo",tempo=int(BEAT*1e6))); T.append(mido.Message("program_change",program=P[k]))
    ev=[]
    for s,d,p,v in ns:
        j=rng.normal(0,.006) if k in("piano","harp","spic") else 0; ev+= [(max(0,s+j),1,p,v),(max(0,s+j)+d,0,p,0)]
    ev.sort(key=lambda e:(e[0],e[1])); last=0
    for s,on,p,v in ev:
        q=int(s*TPB); T.append(mido.Message("note_on" if on else "note_off",note=p,velocity=v,time=q-last)); last=q
    m.save("mus.mid"); subprocess.run(["fluidsynth","-ni","-g","0.5","-r",str(SR),"-R","0","-C","0","-F","mus.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2","mus.mid"],check=True,capture_output=True)
    x,_=sf.read("mus.wav",always_2d=True); y=np.zeros((int(DUR*SR),2)); L=min(len(x),len(y)); y[:L]=x[:L]; stems[k]=y
N=int(DUR*SR)
def bp(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output="sos"),x,axis=0)
fx=np.zeros((N,2))
def add(x,t,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,N-i)]; fx[i:i+len(x),0]+=x*g*(1-max(0,pan)); fx[i:i+len(x),1]+=x*g*(1+min(0,pan))
def tm(d): return np.arange(int(d*SR))/SR
def taiko(f=62,d=.9): t=tm(d); return (np.sin(2*np.pi*(f*t+5*(1-np.exp(-t/.04))))*np.exp(-t/.28)+.25*bp(rng.normal(size=len(t)),[120,900],"band")*np.exp(-t/.07))
def boom(): t=tm(4); return np.sin(2*np.pi*(36*t+8*(1-np.exp(-t/.08))))*np.exp(-t/1.1)+.3*bp(rng.normal(size=len(t)),700,"low")*np.exp(-t/.5)
def riser(d): t=tm(d); z=rng.normal(size=len(t)); e=(t/d)**2.4; return (bp(z,[1500,7000],"band")*.5+np.sin(2*np.pi*(180*t+ (420/d)*t*t/2))*.12)*e*np.minimum(1,(d-t)/.03)
def shimmer(d=3): t=tm(d); return sum(np.sin(2*np.pi*f*t+rng.random()*6)*np.exp(-t/(.5+rng.random())) for f in rng.uniform(2500,7500,18))*.03
for b in range(len(prog)):
    s=sec(b); t=b*3
    if s==3:
        for i in range(4): add(taiko(48,.5),t+i*BEAT,.16); add(taiko(48,.5),t+i*BEAT+.2,.09)
    if s==5:
        add(taiko(),t,.4); add(taiko(74),t+1.5,.25); add(taiko(74),t+2.625,.2)
    if s in(6,7):
        for q,g,f in [(0,.75,56),(.75,.35,72),(1.125,.35,72),(1.5,.6,60),(2.25,.4,72),(2.625,.4,80)]: add(taiko(f),t+q,g*(1 if s==6 else .85),rng.uniform(-.3,.3))
        for i in range(8): h=rng.normal(size=int(.06*SR))*np.exp(-tm(.06)/.018); add(bp(h,8000,"high"),t+i*.375,.05,.3)
    if s==9 and b<31: add(taiko(52),t,.6); add(taiko(64),t+1.5,.35)
for t,g in [(0,1.15),(1.0,.9),(2.0,1.25),(54,.8),(66,.75),(84,1.0),(31.5,.5),(90,.5),(24,.35)]: add(boom(),t,g)
for t,d,g in [(.35,.65,.35),(1.3,.7,.45),(51.5,2.5,.24),(64,2,.2),(80.5,3.5,.32),(22.8,1.2,.1)]: add(riser(d),t,g)
for t in (2.0,54,66,84,91): add(shimmer(),t,1)
for t in (0,1.0,2.0): z=rng.normal(size=int(.35*SR))*np.exp(-tm(.35)/.05); add(bp(z,[600,9000],"band"),t,.3)
G=dict(piano=1.15,pad=.55,str=.85,cello=.7,spic=.75,brass=.42,choir=.55,horn=.7,trem=.5,harp=.8)
mix=sum(stems[k]*G[k] for k in stems)
# зал реверберациясы
t=tm(3.2); ir=np.stack([bp(rng.normal(size=len(t)),[180,6500],"band")*np.exp(-t/.75) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(mix[:,c]*1+fx[:,c]*.35,ir[:,c])[:N] for c in(0,1)],1)
sc=np.abs(mix).max(); out=mix/sc+wet/np.abs(wet).max()*.42+fx*.62
# қиындық сахнасында тыныс: 39 с-тан кейін сирету
e=np.ones(N); ts=np.arange(N)/SR
for a,b0,b1,c0,lev in [(0,0,.01,1,0)]: pass
e*=np.interp(ts,[0,3,3.6,54,83.6,83.95,84,91,93.5,96],[1,1,1,1,1,.4,1,1,.75,0])
out*=e[:,None]; out=np.tanh(out*1.3); out/=np.abs(out).max()/.9
sf.write("music.wav",out,SR)
for i in range(0,96,3): print(i,round(20*np.log10(np.sqrt((out[i*SR:(i+3)*SR]**2).mean())+1e-9),1),end=" | ")
