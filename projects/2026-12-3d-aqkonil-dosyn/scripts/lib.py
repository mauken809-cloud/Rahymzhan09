import cv2,numpy as np
S='/tmp/claude-0/s/458475721195/scratchpad'; W,H=576,1024
SH=[(1,225),(226,519),(520,919),(920,1157),(1158,1275)]
def rd(i,d='clean'): return cv2.resize(cv2.imread(f'{S}/{d}/{i:04d}.jpg'),(W,H),interpolation=cv2.INTER_AREA)
_d=None
def flow(a,b):  # for each pixel of a: displacement to its match in b
    g=lambda x:cv2.cvtColor(cv2.resize(x,(W//2,H//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(0)
    return cv2.resize(d.calc(g(a),g(b),None),(W,H))*2
G=np.stack(np.meshgrid(np.arange(W),np.arange(H)),-1).astype('f4')
def warp(x,f): return cv2.remap(x,G+f,None,cv2.INTER_CUBIC if x.ndim==3 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def conf(a,b,f):  # photometric + bounds confidence of matching a->b
    e=np.abs(cv2.GaussianBlur(warp(b,f),(0,0),1.5).astype('f4')-cv2.GaussianBlur(a,(0,0),1.5)).mean(-1)
    p=G+f; ok=(p[...,0]>=0)&(p[...,0]<W)&(p[...,1]>=0)&(p[...,1]<H)
    return cv2.GaussianBlur(np.exp(-(e/14)**2)*ok,(0,0),2.5).astype('f4')
def color(o,s,sig=24,ab=.65,l=.45):
    o=cv2.cvtColor(o.astype('f4')/255,cv2.COLOR_BGR2LAB); s=cv2.cvtColor(s.astype('f4')/255,cv2.COLOR_BGR2LAB)
    d=cv2.GaussianBlur(s-o,(0,0),sig)*np.array([l,ab,ab],'f4')
    return (np.clip(cv2.cvtColor(o+d,cv2.COLOR_LAB2BGR),0,1)*255).round().astype('uint8')
import os,json
def klist(a,b,gap=5):
    ks=[k for k in range(a,b,5) if b-k>1]+[b]
    if os.path.exists(f'{S}/extra.json'): ks+=[k for k in json.load(open(f'{S}/extra.json')) if a<k<b]
    return sorted(set(ks))
