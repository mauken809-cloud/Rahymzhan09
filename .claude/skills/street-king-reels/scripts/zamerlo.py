import cv2,sys,numpy as np
# доля кадров исходника, которые не меняются: сравниваем соседние кадры середины
for f in sys.argv[1:]:
    c=cv2.VideoCapture(f); fps=c.get(5); p=None; d=[]
    while True:
        ok,x=c.read()
        if not ok: break
        g=cv2.resize(x[:int(x.shape[0]*.5)],(180,160),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2)
        if p is not None: d.append(np.abs(g-p).mean())
        p=g
    d=np.array(d); n=int(round(fps/2)); print(f.split("/")[-1],round(fps),"замерших %:",[int(100*(d[i:i+n]<.12).mean()) for i in range(0,len(d),n)])
