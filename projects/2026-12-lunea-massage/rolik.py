"""Lunea Massage. rolik.py board ВЫХОД.jpg | render ВЫХОД.mp4 ЗВУК.wav [ШИРИНА]"""
import cv2,json,os,subprocess,sys,tempfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920; p=json.load(open(D+"/plan.json",encoding="utf-8")); CREAM=(250,240,224); GOLD=(226,190,140)
ft=lambda n,z:ImageFont.truetype(f"{D}/font/Cormorant-{n}.ttf",z)
V={}; DIS=None
def load(n):
    if n not in V:
        c=cv2.VideoCapture(f"{D}/../../Бастапқы/lunea-{n}.mov"); a=[]
        while True:
            ok,f=c.read()
            if not ok: break
            a.append(f)
        V[n]=(a,c.get(cv2.CAP_PROP_FPS))
    return V[n]
def src(n,t):   # кадр в дробный момент: промежуточные достраиваются по движению, поэтому замедление не дёргается
    global DIS
    a,fps=load(n); x=np.clip(t*fps,0,len(a)-1.001); i=int(x); u=float(x-i); A,B=a[i],a[i+1]
    if u<.03: return A.astype(np.float32)
    if DIS is None: DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fl=DIS.calc(cv2.cvtColor(A,6),cv2.cvtColor(B,6),None); h,w=A.shape[:2]; y,z=np.mgrid[:h,:w].astype(np.float32); m=lambda I,k:cv2.remap(I,z-fl[...,0]*k,y-fl[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return m(A,u)*(1-u)+m(B,u-1)*u
def crop(f,z,cx,cy):
    h,w=f.shape[:2]; ch=min(h,w*16/9)/z; cw=ch*9/16; x=np.clip(cx*w-cw/2,0,w-cw); y=np.clip(cy*h-ch/2,0,h-ch); s=W/cw
    return cv2.warpAffine(f,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
yy,xx=np.mgrid[:H,:W].astype(np.float32); VG=(1-.42*np.clip((((xx-540)/760)**2+((yy-900)/1250)**2),0,1.3))[...,None]
def grade(x,n):
    x=np.clip(cv2.bilateralFilter(x.astype(np.float32),5,14,3),0,255); x=x+.55*(x-cv2.GaussianBlur(x,(0,0),2.4)); b,g,r=[np.clip(x[...,i],0,255)/255 for i in range(3)]
    if n=="ogon":   # холодный синий свет → тёплый янтарный, огонь остаётся огнём
        cold=np.clip((b-r*.9)*3.2,0,1); l=.32*b+.5*g+.35*r; k=np.dstack([l*.50,l*.74,l*1.10]); b=np.minimum(b,np.maximum(g*1.05,r*.8)); o=np.dstack([b,g,r]); o=o*(1-cold[...,None])+k*cold[...,None]; o[...,0]*=.86; o=np.clip(o*1.18,0,None)
    else: l=(b+g+r)/3; o=np.dstack([b*.92,g*1.02,r*1.05]); o=l[...,None]+(o-l[...,None])*.92; red=np.clip((r-g*1.55)*4,0,1)[...,None]; o=o*(1-.45*red)+np.dstack([l*.78,l*.98,l*1.28])*.45*red; yel=np.clip((np.minimum(o[...,1],o[...,2])-o[...,0]*1.25)*3,0,1)*np.clip(o[...,1]*2-.7,0,1); o[...,1]*=1-.21*yel; o[...,0]+=.10*yel; cool=np.clip((o[...,0]-o[...,2]*.93)*4,0,1); o[...,2]*=1+.16*cool; o[...,0]*=1-.14*cool; o=o**.88*1.12
    gl=cv2.GaussianBlur(cv2.resize(np.clip(o-.55,0,None).astype(np.float32),(270,480)),(0,0),12); o=o+cv2.resize(gl,(W,H))*.55*np.float32([.7,.9,1.1])
    return np.clip(o,0,1.2)/(1+np.clip(o-.85,0,1)*.6)*VG*255
def shot(s,t):
    u=(t-s["at"])/(s["end"]-s["at"]); e=u; z0,z1=s["zoom"]; c0=s["c"]; c1=s.get("c1",c0); return grade(crop(src(s["src"],s["from"]+(t-s["at"])*s["rate"]),z0+(z1-z0)*e,c0[0]+(c1[0]-c0[0])*e,c0[1]+(c1[1]-c0[1])*e),s["src"])
X=.5
def base(t):
    S=p["shots"]; i=max(k for k,s in enumerate(S) if s["at"]<=t+1e-6 or k==0); s=S[i]
    def one(s,t): return card(t) if s["src"]=="card" else shot(s,t)
    x=one(s,t)
    if i and t<s["at"]+X: u=(t-s["at"])/X; u=u*u*(3-2*u); x=one(S[i-1],t)*(1-u)+x*u
    return x
def card(t):
    q=t-p["shots"][-1]["at"]; f=src("ogon",3.4-.9*abs(((q*.22+.0)%2)-1)); x=grade(crop(f,1.25,.45,.55),"ogon"); x=cv2.resize(cv2.GaussianBlur(cv2.resize(x,(270,480)),(0,0),17),(W,H)); return x*.42+np.float32([14,22,34])
def text(im,t):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); sh=Image.new("L",(W,H),0); any_=False
    for q in p["text"]:
        if not q["at"]<=t<q["end"]: continue
        a=min(1,(t-q["at"])/.45,(q["end"]-t)/.35 if not q.get("hold") else 1) if q["at"]>0 else min(1,(q["end"]-t)/.35); a=max(0,a); a=a*a*(3-2*a); up=(1-a)*18; any_=True
        for l in q["lines"]:
            f=ft(l.get("f","SemiBold"),l["z"]); sp=l.get("sp",0); w=sum(f.getlength(c)+sp for c in l["s"])-sp; T=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(T)
            if sp:
                x=540-w/2
                for c in l["s"]: d.text((x,l["y"]+up),c,font=f,fill=(GOLD if l.get("g") else CREAM)+(int(255*a),),anchor="ls"); x+=f.getlength(c)+sp
            else: d.text((540,l["y"]+up),l["s"],font=f,fill=(GOLD if l.get("g") else CREAM)+(int(255*a),),anchor="ms")
            L=Image.alpha_composite(L,T)
        if q.get("line"): d=ImageDraw.Draw(L); k=int(110*a); d.line((540-k,q["line"],540+k,q["line"]),fill=GOLD+(int(220*a),),width=2)
    if not any_: return im
    A=np.asarray(L).astype(np.float32); al=A[...,3:]/255; s=cv2.GaussianBlur(cv2.resize(al[...,0],(270,480)),(0,0),9); s=np.clip(cv2.resize(s,(W,H))*1.7,0,.7)[...,None]; im=im*(1-s); return im*(1-al)+A[...,2::-1]*al
def frame(t):
    x=text(base(t),t); r=np.random.default_rng(int(t*30)); g=cv2.resize(r.normal(size=(960,540)).astype(np.float32),(W,H))*2.2; x=x+g[...,None]; k=min(1,(p["duration"]-t)/.5); return np.clip(x*k,0,255).astype(np.uint8)
if __name__=="__main__":
    m,out=sys.argv[1:3]
    if m=="board":
        T=p["board"]; r=[cv2.copyMakeBorder(cv2.resize(frame(t),(360,640),interpolation=cv2.INTER_AREA),7,7,7,7,0) for t in T]; cv2.imwrite(out,np.vstack([np.hstack(r[i:i+5]) for i in range(0,len(r),5)]),[1,93])
    if m=="part":
        a,b,w=map(int,sys.argv[3:6]); cv2.setNumThreads(1); h=w*16//9; e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","30","-i","-","-c:v","libx264","-preset","fast","-crf","14","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(a,b): f=frame(i/30); e.stdin.write((f if w==W else cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA)).tobytes())
        e.stdin.close(); sys.exit(e.wait())
    if m=="render":
        w=sys.argv[4] if len(sys.argv)>4 else "1080"; N=int(p["duration"]*30); T=tempfile.mkdtemp(); q=[subprocess.Popen([sys.executable,__file__,"part",f"{T}/{i}.mp4",str(N*i//4),str(N*(i+1)//4),w]) for i in range(4)]
        if any([z.wait() for z in q]): sys.exit("рендер не удался")
        open(T+"/l","w").write("".join(f"file {i}.mp4\n" for i in range(4))); subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",T+"/l","-i",sys.argv[3],"-map","0:v","-map","1:a","-af","loudnorm=I=-15:TP=-1.5","-ar","48000","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("видео ->",out)
