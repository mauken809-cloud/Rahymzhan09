# keys -> signs restored -> x4 upscale -> 1080x1920
import torch,torch.nn as nn,torch.nn.functional as F,os,sys,time
from lib import *
q=720/270*W/720
A={ # frame:(x0,y0,x1,y1) in 270x480 units
's1':{105:(0,122,20,170),120:(25,140,66,165),130:(30,138,70,165),140:(30,135,82,165),150:(20,125,82,160),160:(0,130,66,160),170:(0,130,28,165),180:(0,130,10,165)},
's2':{260:(0,20,8,60),292:(0,25,20,62),325:(0,22,24,60),358:(0,22,28,60),391:(0,20,18,60),424:(0,20,20,60),457:(0,20,44,60),490:(0,25,52,60),519:(0,20,45,60)},
's2f':{226:(0,318,10,340),325:(0,312,22,340),358:(0,312,48,342),391:(0,310,40,340),424:(0,308,40,338),457:(0,308,48,348),490:(0,302,52,350),519:(0,305,48,350)},
's4':{920:(222,0,270,24),1157:(222,0,270,24)},'s4f':{920:(240,285,270,350),1157:(225,282,270,350)},
'bag':{520:(158,82,226,148),919:(158,82,226,148)}}
SMAX={'s1':185}
def box(a,k):
    f=sorted(a); 
    if k<f[0] or k>f[-1]+6: return None
    return [int(np.interp(k,f,[a[x][j] for x in f])*q) for j in range(4)]
def signs(o,s,k):
    lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype('f4'); lo=cv2.GaussianBlur(lab,(0,0),18); d=lab-lo; M=np.zeros((H,W),'f4')
    for n,a in A.items():
        b=box(a,k)
        if b is None: continue
        r=np.zeros((H,W),'uint8'); r[b[1]:b[3],b[0]:b[2]]=1
        if n=='bag': m=((np.abs(lab[...,1]-128)<8)&(lab[...,2]>124)&(lo[...,0]>120))
        else: m=(d[...,2]>5)&(lab[...,2]>133)&(lab[...,1]<142)
        m=cv2.morphologyEx((m&(r>0)).astype('uint8'),cv2.MORPH_OPEN,np.ones((2,2)))
        M=np.maximum(M,cv2.dilate(m,np.ones((9,9)))*r)
    if k>=1158:   # blurred sky: remove invented doodles
        sk=((cv2.GaussianBlur(lab,(0,0),2)[...,2]<121)&(cv2.GaussianBlur(lab,(0,0),2)[...,0]>112)).astype('uint8'); sk[560:]=0
        sk=cv2.erode(cv2.morphologyEx(sk,cv2.MORPH_CLOSE,np.ones((15,15))),np.ones((9,9)))
        sk=cv2.GaussianBlur(sk.astype('f4'),(0,0),5)[...,None]; o=(o*(1-sk)+cv2.GaussianBlur(s,(0,0),3)*sk).astype('uint8')
        r=np.zeros((H,W),'uint8'); r[455:595,0:135]=1
        m=((s.min(-1)>175)&(r>0)).astype('uint8'); M=np.maximum(M,cv2.dilate(m,np.ones((5,5))))
    M=cv2.GaussianBlur(M,(0,0),2)[...,None]
    return (o*(1-M)+color(s,o,10,.8,.8)*M).astype('uint8')
class N(nn.Module):
    def __init__(s):
        super().__init__(); b=[nn.Conv2d(3,64,3,1,1),nn.PReLU(64)]
        for _ in range(32): b+=[nn.Conv2d(64,64,3,1,1),nn.PReLU(64)]
        s.body=nn.ModuleList(b+[nn.Conv2d(64,48,3,1,1)])
    def forward(s,x):
        y=x
        for l in s.body: y=l(y)
        return F.pixel_shuffle(y,4)+F.interpolate(x,scale_factor=4,mode='nearest')
def main(ks,out):
    os.makedirs(f'{S}/{out}',exist_ok=True)
    n=N(); n.load_state_dict(torch.load(f'{S}/m/sr/g.pth',weights_only=True,map_location='cpu')['params']); n.eval().to(torch.bfloat16)
    for k in ks:
        if os.path.exists(f'{S}/{out}/{k:04d}.jpg'): continue
        t=time.time(); o=signs(cv2.imread(f'{S}/keys/{k:04d}.png'),rd(k,'clean2'),k)
        with torch.inference_mode(): r=n(torch.from_numpy(o[...,::-1].copy()).permute(2,0,1)[None].to(torch.bfloat16)/255)
        r=(r[0].float().clamp(0,1).permute(1,2,0).numpy()[...,::-1]*255).astype('uint8')
        cv2.imwrite(f'{S}/{out}/{k:04d}.jpg',cv2.resize(r,(1080,1920),interpolation=cv2.INTER_AREA),[1,97]); print(k,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    ks=[k for a,b in SH for k in klist(a,b)]
    main([int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else ks, sys.argv[1])
