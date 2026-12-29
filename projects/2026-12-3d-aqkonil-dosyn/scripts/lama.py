import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
import clean as C, onnxruntime as ort, cv2, numpy as np, time
from concurrent.futures import ThreadPoolExecutor
S=C.S; m=np.zeros((1280,720),'uint8'); m[C.Y0:C.Y1]=cv2.dilate(C.core,C.el(37)); cv2.imwrite(f'{S}/mask.png',m)
o=ort.SessionOptions(); o.intra_op_num_threads=2; s=ort.InferenceSession(f'{S}/m/lama/l.onnx',o); n=[x.name for x in s.get_inputs()]
mm=(cv2.resize(m[:720],(512,512))>10).astype('f4')[None,None]
def go(i):
    if __import__('os').path.exists(f'{S}/clean2/{i:04d}.jpg'): return
    f=cv2.imread(f'{S}/src/{i:04d}.jpg'); x=cv2.resize(f[:720],(512,512),interpolation=cv2.INTER_AREA)
    r=s.run(None,{n[0]:(x[...,::-1].transpose(2,0,1)[None]/255).astype('f4'),n[1]:mm})[0][0].transpose(1,2,0)[...,::-1]
    r=cv2.resize(r.clip(0,255).astype('uint8'),(720,720),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(cv2.dilate(m[:720],np.ones((3,3))),(0,0),1.5)[...,None]/255.
    f[:720]=(f[:720]*(1-a)+r*a).astype('uint8'); cv2.imwrite(f'{S}/clean2/{i:04d}.jpg',f,[1,96])
L=[60,400,860,1200] if sys.argv[1]=='t' else [k for a,b in __import__('lib').SH for k in __import__('lib').klist(a,b)]
t=time.time()
with ThreadPoolExecutor(2) as e: list(e.map(go,L))
print(time.time()-t)
if sys.argv[1]=='t': cv2.imwrite(f'{S}/f/cl.jpg',np.hstack([cv2.imread(f'{S}/clean2/{i:04d}.jpg')[:420] for i in L]))
