"""Маски каждого 8-го кадра + границы планов. 003_maska.py видео модель.onnx папка"""
import sys,os,subprocess,numpy as np,onnxruntime as ort
from PIL import Image
v,mod,o=sys.argv[1:]; os.makedirs(o,exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-fps_mode','passthrough',o+'/f%04d.png'],check=True)
n=len([f for f in os.listdir(o) if f[0]=='f']); D=lambda i:np.asarray(Image.open(f'{o}/f{i+1:04d}.png').convert('L').resize((180,320))).astype(float)
d=[0]+[np.abs(D(i)-D(i-1)).mean() for i in range(1,n)]; cuts=[i for i in range(1,n) if d[i]>12]
print('кадров',n,'склейки',cuts,flush=True); e=[0]+cuts+[n]; keys=sorted({k for a,b in zip(e,e[1:]) for k in list(range(a,b,8))+[b-1]})
open(o+'/plan.txt','w').write(repr((n,e,keys))); s=ort.InferenceSession(mod)
for k in keys:
    if os.path.exists(f"{o}/m{k:04d}.png"): continue
    im=Image.open(f'{o}/f{k+1:04d}.png').convert('RGB'); x=np.sqrt(np.asarray(im.resize((1024,1024),3))/255.)
    x=(x-[.485,.456,.406])/[.229,.224,.225]; r=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype('float32')})[0].squeeze()
    Image.fromarray((255/(1+np.exp(-r))).astype('uint8')).resize(im.size).save(f'{o}/m{k:04d}.png'); print(k,flush=True)
