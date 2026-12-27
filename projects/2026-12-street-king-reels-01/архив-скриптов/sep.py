import numpy as np,onnxruntime as ort,wave
from scipy.signal.windows import hann
s=ort.InferenceSession("voc.onnx",providers=["CPUExecutionProvider"]); i=s.get_inputs()[0]; print(i.shape)
w=wave.open("src44.wav");x=(np.frombuffer(w.readframes(10**9),np.int16).reshape(-1,2).T/32768).astype(np.float32)
nf,hop,df,dt=7680,1024,3072,256; win=hann(nf,sym=False); cs=hop*(dt-1); tr=nf//2; gen=cs-2*tr
L=x.shape[1]; xp=np.concatenate([np.zeros((2,tr)),x,np.zeros((2,gen+tr))],1); out=[]
for p in range(0,L,gen):
    c=xp[:,p:p+cs]; c=np.pad(c,((0,0),(0,cs-c.shape[1]))); q=np.pad(c,((0,0),(nf//2,nf//2)),mode="reflect")
    fr=np.stack([q[:,k*hop:k*hop+nf]*win for k in range(dt)],1); S=np.fft.rfft(fr,axis=-1).transpose(0,2,1)
    inp=np.stack([S[0].real,S[0].imag,S[1].real,S[1].imag])[None,:,:df].astype(np.float32); inp[:,:,:3]=0
    o=s.run(None,{i.name:inp})[0][0]; Z=np.zeros((2,nf//2+1,dt),complex); Z[0,:df]=o[0]+1j*o[1]; Z[1,:df]=o[2]+1j*o[3]
    y=np.zeros((2,cs+nf));n=np.zeros(cs+nf); fo=np.fft.irfft(Z.transpose(0,2,1),n=nf,axis=-1)*win
    for k in range(dt): y[:,k*hop:k*hop+nf]+=fo[:,k]; n[k*hop:k*hop+nf]+=win**2
    y=(y/np.maximum(n,1e-8))[:,nf//2:nf//2+cs]; out.append(y[:,tr:tr+gen])
v=np.concatenate(out,1)[:,:L]*1.02
for nme,a in(("voc",v),("rest",x-v)):
    w=wave.open(nme+".wav","wb");w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes((np.clip(a,-1,1).T*32767).astype(np.int16).tobytes())
def db(a): return round(20*np.log10(np.sqrt((a**2).mean())+1e-9),1)
for t in range(0,35): print(t,db(v[:,t*44100:(t+1)*44100]),db((x-v)[:,t*44100:(t+1)*44100]),end=" | ")
