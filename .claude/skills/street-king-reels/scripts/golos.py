#!/usr/bin/env python3
"""Отделяет речь от музыки/шума. golos.py ВХОД ВЫХОД.wav [ДЛИТЕЛЬНОСТЬ_СЕК]"""
import os,subprocess,sys,tempfile,wave
import numpy as np
URL="https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/UVR-MDX-NET-Voc_FT.onnx"
def deps():
    try: import onnxruntime,scipy
    except ImportError: subprocess.run([sys.executable,"-m","pip","install","-q","--break-system-packages","onnxruntime","scipy"],check=True)
def main(inp,out,dur=None):
    deps(); import onnxruntime as ort
    from scipy.signal.windows import hann
    m=os.path.expanduser("~/.cache/street-king/voc.onnx")
    if not os.path.exists(m):
        os.makedirs(os.path.dirname(m),exist_ok=True); subprocess.run(["curl","-fsSL","--retry","3","-o",m+".part",URL],check=True); os.replace(m+".part",m)
    t=tempfile.mktemp(".wav"); subprocess.run(["ffmpeg","-v","error","-y","-i",inp]+(["-t",str(dur)] if dur else [])+["-vn","-ac","2","-ar","44100",t],check=True)
    w=wave.open(t); x=(np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).T/32768).astype(np.float32); os.remove(t)
    s=ort.InferenceSession(m,providers=["CPUExecutionProvider"]); name=s.get_inputs()[0].name
    nf,hop,df,dt=7680,1024,3072,256; win=hann(nf,sym=False); cs=hop*(dt-1); tr=nf//2; gen=cs-2*tr; L=x.shape[1]
    xp=np.concatenate([np.zeros((2,tr)),x,np.zeros((2,gen+tr))],1); res=[]
    for p in range(0,L,gen):
        c=xp[:,p:p+cs]; c=np.pad(c,((0,0),(0,cs-c.shape[1]))); q=np.pad(c,((0,0),(tr,tr)),mode="reflect")
        Z=np.fft.rfft(np.stack([q[:,k*hop:k*hop+nf]*win for k in range(dt)],1),axis=-1).transpose(0,2,1)
        i=np.stack([Z[0].real,Z[0].imag,Z[1].real,Z[1].imag])[None,:,:df].astype(np.float32); i[:,:,:3]=0
        o=s.run(None,{name:i})[0][0]; Y=np.zeros((2,nf//2+1,dt),complex); Y[0,:df]=o[0]+1j*o[1]; Y[1,:df]=o[2]+1j*o[3]
        y=np.zeros((2,cs+nf)); n=np.zeros(cs+nf); f=np.fft.irfft(Y.transpose(0,2,1),n=nf,axis=-1)*win
        for k in range(dt): y[:,k*hop:k*hop+nf]+=f[:,k]; n[k*hop:k*hop+nf]+=win**2
        res.append((y/np.maximum(n,1e-8))[:,tr:tr+cs][:,tr:tr+gen])
    v=np.concatenate(res,1)[:,:L].mean(0)
    w=wave.open(out,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((np.clip(v,-1,1)*32767).astype(np.int16).tobytes()); w.close(); print("голос ->",out)
if __name__=="__main__": main(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else None)
