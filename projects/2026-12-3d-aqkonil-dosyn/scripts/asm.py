import sys,subprocess,os
from lib import *
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1); OW,OH=1080,1920; R=OW/W; HW=int(os.environ.get('W4',4))
GO=np.stack(np.meshgrid(np.arange(OW),np.arange(OH)),-1).astype('f4')
TM=(cv2.resize(cv2.imread(f'{S}/mask.png',0),(W,H))>20)
TMd=cv2.dilate(TM.astype('uint8'),np.ones((9,9)))>0
src=lru_cache(60)(lambda i:rd(i)); 
@lru_cache(12)
def raw(k): return cv2.imread(f'{S}/up/{k:04d}.jpg')
def F(a,b):
    f=flow(src(a),src(b)); w=(~TMd).astype('f4')
    g=np.dstack([cv2.GaussianBlur(f[...,j]*w,(0,0),14) for j in(0,1)])/(cv2.GaussianBlur(w,(0,0),14)[...,None]+1e-4)
    m=cv2.GaussianBlur(TMd.astype('f4'),(0,0),3)[...,None]; f=f*(1-m)+g*m
    c=conf(src(a),src(b),f); c[TMd]=.7
    return f,c
def big(k,f,img): return cv2.remap(img,GO+cv2.resize(f,(OW,OH))*R,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4')
@lru_cache(6)
def key(k):  # temporally smoothed key
    a,b=next(s for s in SH if s[0]<=k<=s[1]); ks=klist(a,b); i=ks.index(k); o=raw(k).astype('f4'); w=np.ones((OH,OW,1),'f4')
    for j in (i-1,i+1):
        if 0<=j<len(ks):
            f,c=F(k,ks[j]); c=(cv2.resize(c,(OW,OH))*.45)[...,None]; o+=big(ks[j],f,raw(ks[j]))*c; w+=c
    return o/w
def base(t):
    a,b=next(s for s in SH if s[0]<=t<=s[1]); ks=klist(a,b)
    if t in ks: return key(t)
    i=np.searchsorted(ks,t); p,n=ks[i-1],ks[i]; u=(t-p)/(n-p); o=0;w=0
    for k,v in ((p,1-u),(n,u)):
        f,c=F(t,k); c=(cv2.resize(c,(OW,OH))*v+.02*v)[...,None]; o=o+big(k,f,key(k))*c; w=w+c
    return o/w
def title():
    f=ImageFont.truetype('/home/user/Rahymzhan09/.claude/skills/montazh-pro/fonts/Montserrat-ExtraBold.ttf',63)
    T=Image.new('L',(OW,OH)); d=ImageDraw.Draw(T); d.text((532,263),'Ақкөніл Досын киім',font=f,fill=255,anchor='ms'); d.text((343,341),'алғанда',font=f,fill=255,anchor='ls')
    e=Image.new('RGBA',(136,128)); ImageDraw.Draw(e).text((0,0),'😂',font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109),embedded_color=True); e=e.crop(e.getbbox()).resize((73,73),3)
    E=Image.new('RGBA',(OW,OH)); E.paste(e,(646,278)); al=np.maximum(np.array(T),np.array(E)[...,3])
    g=np.clip(np.array(Image.fromarray(cv2.dilate(al,np.ones((7,7)))).filter(ImageFilter.GaussianBlur(11))).astype('f4')/255*.85,0,1)
    ea=np.array(E)[...,3:].astype('f4')/255; ta=np.array(T)[...,None].astype('f4')/255; ec=np.array(E)[...,:3][...,::-1].astype('f4')
    def ap(x): 
        x=x*(1-g[...,None]); x=x*(1-ta)+255*ta; return x*(1-ea)+ec*ea
    return ap
ap=title()
r=np.hypot((GO[...,0]-OW/2)/(OW*.75),(GO[...,1]-OH/2)/(OH*.68)); VIG=(1-.16*np.clip(r-.35,0,1)**1.5)[...,None].astype('f4')
def grade(x):
    x=np.clip(x,0,255); s=cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA); l=np.clip(s.mean(-1,keepdims=True)-185,0,70)/70
    b=cv2.resize(cv2.GaussianBlur(s*l,(0,0),9),(OW,OH)); x=255-(255-x)*(1-b*.22/255)           # soft bloom
    y=x/255; y=y+.03*(y*y*(3-2*y)-y)*2                                                              # contrast
    lum=y.mean(-1,keepdims=True); y=lum+(y-lum)*1.06; y=y+(1-lum)*np.array([.022,.014,.008],'f4')+lum*np.array([-.012,.002,.012],'f4')
    return y*255*VIG
CUT=[s[0] for s in SH[1:]]; NF=4
def frame(t):
    x=base(t)
    for c in CUT:   # 8-frame dissolve centred on the cut
        if c-NF<=t<c+NF:
            u=(t-(c-NF)+.5)/(2*NF); u=u*u*(3-2*u)
            x=x*(1-u)+base(c)*u if t<c else base(c-1)*(1-u)+x*u
    return np.clip(ap(grade(x)),0,255).round().astype('uint8')
def enc(ts,out,crf='17'):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf',crf,'-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',out],stdin=subprocess.PIPE)
    for t in ts: p.stdin.write(frame(t).tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; enc(range(a,b+1),o)
