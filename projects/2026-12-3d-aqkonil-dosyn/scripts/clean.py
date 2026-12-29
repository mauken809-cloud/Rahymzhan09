import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/458475721195/scratchpad'; Y0,Y1=90,290
el=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
fr=np.stack([cv2.imread(f'{S}/src/{i:04d}.jpg')[Y0:Y1] for i in range(1,1276,10)])
core=cv2.morphologyEx((fr.astype(int).std(0).mean(-1)<14).astype('uint8')*255,cv2.MORPH_OPEN,np.ones((3,3)))
core[:25]=0; core[165:]=0
wide=cv2.dilate(core,el(61)); let=cv2.dilate(core,el(7))
def ref(f):
    s=cv2.resize(f,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); k=(cv2.resize(wide,(s.shape[1],s.shape[0]))>10).astype('uint8')*255
    return cv2.resize(cv2.inpaint(s,k,5,cv2.INPAINT_TELEA),(720,Y1-Y0),interpolation=cv2.INTER_CUBIC)
num=np.zeros((Y1-Y0,720)); den=num.copy()
for f in fr:
    r=ref(f).astype(float).mean(-1); num+=f.astype(float).mean(-1)*1.; den+=r
g=np.clip(num/den,.25,1); g=cv2.GaussianBlur(g,(0,0),2); g[wide==0]=1
hard=((let>0)|(g<.4)).astype('uint8')*255
cv2.imwrite(f'{S}/f/gain.png',(g*255).astype('uint8'))
def go(i):
    f=cv2.imread(f'{S}/src/{i:04d}.jpg'); p=np.clip(f[Y0:Y1]/g[...,None],0,255).astype('uint8')
    f[Y0:Y1]=cv2.inpaint(p,hard,4,cv2.INPAINT_TELEA); cv2.imwrite(f'{S}/clean/{i:04d}.jpg',f,[1,96])
cv2.setNumThreads(1)
if __name__=='__main__':
    with ThreadPoolExecutor(4) as e: list(e.map(go,range(1,1276)))
    cv2.imwrite(f'{S}/f/cl.jpg',np.hstack([cv2.imread(f'{S}/clean/{i:04d}.jpg')[:420] for i in (60,400,860,1200)]))
