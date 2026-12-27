"""ИИ-голос «Дауыс 1» (piper kk_KZ issai, speaker 0, 1.05) → golos.wav, тайминг слов в scene.js, rot.json (рот)."""
import json,os,re,sys,wave,tempfile
import numpy as np
P=os.path.dirname(os.path.abspath(__file__));R=os.path.abspath(P+'/../..');os.chdir(R);sys.path.insert(0,R+'/.claude/skills/matin-video/scripts')
import matin
s=open(P+'/scene.js').read();V=re.findall(r"'((?:[^'])*)'",s[s.index('const V=['):s.index('];\nconst DUR')]);assert len(V)==19,len(V)
SR=22050;A=[];t=0;TL=[];sil=lambda d:np.zeros(int(d*SR),np.float32)
def put(x):
    global t;A.append(x);t+=len(x)/SR
tmp=tempfile.mktemp('.wav')
for v in V:
    a=t;put(sil(.12));W=[]
    for z in re.split(r'(?<=[.!?])\s+|(?<=[.!?]»)\s+',v):
        if not z.strip():continue
        say=re.sub(r'[*«»]','',z).replace('STREET.KING','Стрит Кинг').replace('30','отыз')
        matin.tts_piper(say,tmp,0,1.05);w=wave.open(tmp);assert w.getframerate()==SR;x=np.frombuffer(w.readframes(10**9),np.int16).astype(np.float32)/32768
        q=np.flatnonzero(np.abs(x)>.015);x=x[max(0,q[0]-600):q[-1]+1500].copy();x*=.14/np.sqrt((x[np.abs(x)>.02]**2).mean())
        ws=[y for y in z.split() if y!='—'];L=[len(re.sub(r'[^\w]','',y).replace('30','отыз'))+1.2+(3 if y[-1] in ',:' else 0) for y in ws];c=np.cumsum([0]+L)/sum(L)*(len(x)/SR-.05)
        W+=[round(t+k,3) for k in c[:-1]];put(x);put(sil(.2))
    put(sil(.12));TL.append([round(a,3),W,round(t,3)])
x=np.clip(np.concatenate(A),-1,1);w=wave.open(P+'/golos.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32000).astype(np.int16).tobytes());w.close()
n=int(t*30);r=np.array([np.sqrt((x[int(i/30*SR):int((i+1.5)/30*SR)]**2).mean()) for i in range(n)]);r=np.clip(r/np.percentile(r,92),0,1);r=(r+np.roll(r,1))/2
json.dump([round(float(k),2) for k in r],open(P+'/rot.json','w'))
open(P+'/scene.js','w').write(re.sub(r'/\*TL\*/.*?/\*TL\*/',lambda m:'/*TL*/const TL='+json.dumps(TL)+';/*TL*/',s,flags=re.S));print('голос',round(t,1),'с',[k[0] for k in TL])
