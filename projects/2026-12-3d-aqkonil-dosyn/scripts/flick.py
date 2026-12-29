from lib import *
import sys
def g(p):
    c=cv2.VideoCapture(p); L=[]
    while 1:
        k,f=c.read()
        if not k: break
        L.append(cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA))
    return L
a,b=g(sys.argv[1]),g(f'{S}/out.mp4'); d=cv2.DISOpticalFlow_create(1); G2=np.stack(np.meshgrid(np.arange(360),np.arange(640)),-1).astype('f4'); r=[]
for i in range(2,1270,4):
    if any(abs(i-c)<8 for c in(225,519,919,1157)): continue
    f=d.calc(*[cv2.cvtColor(x,6) for x in(a[i],a[i-1])],None); e=[np.abs(cv2.remap(x[i-1],G2+f,None,1).astype('f4')-x[i])[140:].mean() for x in(a,b)]; r.append((i,*e))
r=np.array(r); print('warp err src/out',r[:,1:].mean(0),'worst',r[np.argsort(-(r[:,2]-r[:,1]))[:8]].round(1).tolist())
