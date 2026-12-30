# film.py W out.mp4 [t0 t1]  — монтаж, түс, титр. film.py still t1,t2,... = тексеру кадрлары
import cv2,numpy as np,json,sys,os,glob,subprocess
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FPS=24; DUR=96.0
W=int(sys.argv[1]); H=W*16//9; K=W/1080
# (басы, соңы, клип, клип ішіндегі басталу с, зум0, зум1)
EDL=[(0,1.0,"6d",.2,1.0,1.16),(1.0,2.0,"7d",.2,1.22,1.05),(2.0,3.25,"h1",0,1.0,1.12),
(3.25,5.4,"1a",0,1,1.05),(5.4,7.5,"1b",0,1.05,1),(7.5,9.6,"1c",0,1,1.06),(9.6,12.2,"1b",.6,1.35,1.42),(12.2,15,"1d",0,1.06,1),
(15,17.0,"2b",0,1,1.04),(17.0,19.1,"2a",0,1.03,1.08),(19.1,20.7,"2c",.2,1,1.05),(20.7,22.2,"2d",.1,1,1.05),(22.2,24,"2e",.1,1.0,1.07),
(24,26.2,"3a",0,1,1.05),(26.2,28.2,"3c",0,1.05,1),(28.2,30.3,"3b",0,1,1.06),(30.3,33.5,"3d",0,1,1.07),(33.5,36,"3e",.96,1,1.07),
(36,38.7,"4a",0,1.05,1),(38.7,41.1,"4b",0,1,1.05),(41.1,42.2,"4c",.0,1.04,1),(42.2,43.4,"h1",0,1,1.06),(43.4,45,"4e",0,1,1.05),
(45,47.2,"5a",0,1,1.05),(47.2,49.1,"5b",.1,1.04,1),(49.1,51.2,"5c",0,1,1.05),(51.2,54,"5d",0,1,1.08),
(54,55.5,"6a",1.0,1,1.05),(55.5,56.625,"6b",.2,1,1.05),(56.625,57.75,"6c",.5,1.05,1),(57.75,59.25,"6d",.6,1,1.06),(59.25,60.75,"6e",.2,1,1.04),(60.75,61.875,"6f",0,1.02,1.08),(61.875,63,"2d",1.0,1.15,1.05),(63,64.125,"6g",.3,1,1.06),(64.125,66,"6a",1.0,1.18,1.3),
(66,68.0,"7c",0,1,1.05),(68.0,70.0,"7a",0,1,1.05),(70.0,72.0,"7b",0,1,1.06),(72.0,75,"7d",0,1,1.08),
(75,77.6,"8b",0,1.08,1),(77.6,80.3,"8a",0,1,1.05),(80.3,83.4,"7e",.55,1,1.08),(83.4,96,None,0,1,1)]
LIM={'6f':19,'6g':21,'4c':12}   # клиптің таза бөлігі
HARD=lambda t: t<3.4 or 54<=t<66            # қатты кесу; басқа жерде 6 кадрлық еру
SECT=[15,24,36,45,54,66,75]                  # сахна шекаралары
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
@lru_cache(None)
def files(k): return sorted(glob.glob(f"up/{k}/*.jpg"))
MIX=.24   # Real-ESRGAN үлесі; қалғаны — таза кадр (бет табиғи, көз тірі қалуы үшін)
@lru_cache(3)
def raw(k):
    c=cv2.VideoCapture(f"clip/{k}.mp4"); o=[]
    while True:
        r,f=c.read()
        if not r: return o
        o.append(f)
@lru_cache(8)
def load(f):
    x=cv2.imread(f); k,n=f.split("/")[-2:]; s=(1320,2288) if W<=1080 else (1920,3328)
    if x.shape[1]!=s[0]: x=cv2.resize(x,s,interpolation=cv2.INTER_AREA)
    r=cv2.resize(raw(k)[int(n[:4])],s,interpolation=cv2.INTER_LANCZOS4); r=cv2.addWeighted(r,1.35,cv2.GaussianBlur(r,(0,0),s[0]/600),-.35,0)
    return cv2.addWeighted(x,MIX,r,1-MIX,0)
def flowmix(a,b,al):
    al=float(al)
    if al<.04: return a
    if al>.96: return b
    s=(270,480); g=[cv2.cvtColor(cv2.resize(x,s,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(a,b)]
    d=cv2.DISOpticalFlow_create(1); f=d.calc(g[0],g[1],None); bk=d.calc(g[1],g[0],None); h,w=a.shape[:2]
    if np.abs(f).max()>45: return a if al<.5 else b
    f=cv2.resize(f,(w,h))*np.float32([w/s[0],h/s[1]]); bk=cv2.resize(bk,(w,h))*np.float32([w/s[0],h/s[1]])
    X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    A=cv2.remap(a,X-f[...,0]*al,Y-f[...,1]*al,1,borderMode=1); B=cv2.remap(b,X-bk[...,0]*(1-al),Y-bk[...,1]*(1-al),1,borderMode=1)
    return cv2.addWeighted(A,1-al,B,al,0)
def shot(i,t):
    a,b,k,o,z0,z1=EDL[i]
    if k is None: return np.zeros((H,W,3),np.uint8)
    F=files(k)
    if not F:
        im=cv2.imread(f"img/{k}.png"); 
        if im is None: im=np.full((1024,576,3),40,np.uint8)
    else:
        n=min(len(F),LIM.get(k,999)); pad=.3; L=(n-1)/FPS-o; need=(b-a)+pad; sp=min(1.0,L/need); p=np.clip((o+(t-a+pad/2)*sp)*FPS,0,n-1.001); j=int(p)
        im=flowmix(load(F[j]),load(F[j+1]),p-j)
    u=np.clip((t-a)/(b-a),-.1,1.1); z=z0+(z1-z0)*u; h,w=im.shape[:2]; cw=min(w,h*9/16)/z; ch=cw*16/9
    M=np.float32([[W/cw,0,-(w-cw)/2*W/cw],[0,H/ch,-(h-ch)/2*H/ch]]); return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.33*np.clip(((xx/W-.5)**2*2.0+(yy/H-.5)**2*1.7)*1.5,0,1))[...,None]
SCR=(np.exp(-((yy/H-.705)/.105)**2)*.5)[...,None]
LUT=np.zeros((256,3),np.float32); g=(np.arange(256)/255.)**.84; c=g+.13*np.sin(2*np.pi*(g-.5))*.5*(g>0); c=np.clip(c-.012,0,1)
LUT[:,0]=c-.035*g*(1-g)*4*g+.012*(1-g)**4*g*8; LUT[:,1]=c; LUT[:,2]=c+.03*g*(1-g)*4*g-.01*(1-g)**3*g*4
def grade(im):
    f=np.stack([LUT[:,i][im[...,i]] for i in range(3)],-1); l=f.mean(-1,keepdims=True); return (l+(f-l)*.92)*VG
FN={"P":("fonts/PlayfairDisplay.ttf",b"SemiBold"),"PB":("fonts/PlayfairDisplay.ttf",b"Bold"),"M":("fonts/Montserrat.ttf",b"Black"),"L":("fonts/Montserrat.ttf",b"SemiBold")}
def font(n,s):
    f=ImageFont.truetype(FN[n][0],int(s*K)); f.set_variation_by_name(FN[n][1]); return f
def mask(lines,fn,size,track=0,lh=1.24):
    while max(font(fn,size).getlength(x)+track*K*len(x) for x in lines)>W*.9: size-=2
    f=font(fn,size); asc=int(size*K*1.05)
    def wid(s): return sum(f.getlength(c)+track*K for c in s)-track*K if track else f.getlength(s)
    hh=int(len(lines)*size*lh*K+size*.5*K); im=Image.new("L",(W,hh)); d=ImageDraw.Draw(im); bx=[]
    for i,s in enumerate(lines):
        w=wid(s); x=(W-w)/2; y=i*size*lh*K+asc
        if track:
            for c in s: d.text((x,y),c,font=f,fill=255,anchor="ls"); x+=f.getlength(c)+track*K
        else: d.text((x,y),s,font=f,fill=255,anchor="ls")
    return np.asarray(im,np.float32)/255
GOLD=np.float32([[.42,.70,.96],[.62,.88,1.0],[.24,.53,.84],[.46,.74,.98]])  # BGR
@lru_cache(None)
def layer(lines,gold,fn,size,track):
    m=mask(lines,fn,size,track); h=m.shape[0]; col=np.ones((h,W,3),np.float32)*np.float32([.93,.97,1.0]); LH=size*1.24*K
    for i in range(len(lines)):
        if gold=="all" or i in gold:
            a=int(i*LH+size*.25*K); b=int((i+1)*LH+size*.25*K); u=np.linspace(0,3,max(1,min(b,h)-a)); col[a:min(b,h)]=np.stack([np.interp(u,range(4),GOLD[:,c]) for c in range(3)],-1)[:,None]
    gl=cv2.GaussianBlur(m,(0,0),14*K); sh=cv2.GaussianBlur(m,(0,0),7*K); return m,col,gl,sh
# (басы, соңы, жолдар, алтын жолдар, шрифт, өлшем, трекинг, y ортасы, стиль)
T=[tuple(x) for x in json.load(open("titles.json"))]
def text(f,t):
    for a,b,lines,gold,fn,size,tr,yc,st in T:
        if not a<=t<b: continue
        m,col,gl,sh=layer(tuple(lines),"all" if gold=="all" else tuple(gold),fn,size,tr); h=m.shape[0]; LH=size*1.24*K; y0=int(yc*H-len(lines)*LH/2)
        if st=="slam":
            u=(t-a)/.17; z=1+1.1*(1-ss(u))**2 if u<1 else 1+.05*(t-a); al=ss(u*1.6); 
            fl=np.exp(-max(0,t-a-.1)/.12)
        else:
            z=1+.012*(t-a); al=1; fl=0
        out=ss((b-t)/(.22 if st!="slam" else .06))
        if z!=1:
            Mx=np.float32([[z,0,W/2*(1-z)],[0,z,h/2*(1-z)]]); pad=int(h*.6*(z-1))
            if pad: 
                P=((pad,pad),(0,0)); m,gl,sh=[np.pad(x,P) for x in(m,gl,sh)]; col=np.pad(col,P+((0,0),),mode="edge"); y0-=pad; h=m.shape[0]; Mx[1,2]=h/2*(1-z)
            m=cv2.warpAffine(m,Mx,(W,h)); gl=cv2.warpAffine(gl,Mx,(W,h)); sh=cv2.warpAffine(sh,Mx,(W,h))
        A=np.full(h,al*out,np.float32)[:,None]
        if st=="rise":   # жарық сәулесі солдан оңға ашады, жол-жолмен
            yl=np.clip((np.arange(h)-size*.25*K)//LH,0,len(lines)-1); prog=(t-a-yl*.16)/.55
            xr=np.arange(W)/W; A=ss((prog[:,None]*1.5-xr[None])/.35).astype(np.float32)*out
        ys,ye=max(0,y0),min(H,y0+h); q=slice(ys-y0,ye-y0); R=f[ys:ye]; A=A[q][...,None]
        R*=1-np.clip(sh[q][...,None]*1.1,0,.6)*A; M=m[q][...,None]*A; R*=1-M; R+=col[q]*M*(1+fl*.8)+gl[q][...,None]*np.float32([.25,.5,.8])*(.22+fl)*A
        if "all"==gold or gold:   # алтынға жылтыр сәуле
            s=((t-a)*.55-.15); band=np.exp(-((xx[ys:ye]/W+ (yy[ys:ye]-ys)/H*.8-s)/.05)**2)[...,None]; R+=M*band*.45
# алтын тозаң
rg=np.random.default_rng(3); PN=150; PP=rg.random((PN,6))
def dust(f,t,amt):
    L=np.zeros((H//4,W//4),np.float32); w,h=W/4,H/4
    for x,y,s,v,p,q in PP[:int(PN*min(1,amt))]:
        X=(x+.03*np.sin(t*.5+p*9)+t*.006*(q-.5))%1; Y=(y-t*(.012+.035*v))%1; r=(.35+s*s*1.5)*K; cv2.circle(L,(int(X*w*16),int(Y*h*16)),max(1,int(r*16)),float(.35+.65*abs(np.sin(t*1.1+p*20))),-1,cv2.LINE_AA,4)
    L=cv2.resize(cv2.GaussianBlur(L,(0,0),1.1*K),(W,H)); f+=L[...,None]*np.float32([.28,.6,.95])*min(1,amt)*.8
LG=cv2.imread("logo.png").astype(np.float32)/255
def logo(f,t,t0,yc,sc,quick=False):
    h,w=LG.shape[:2]; z=sc*(1+(.02 if quick else .006)*(t-t0))*W/w; M=np.float32([[z,0,W/2-w/2*z],[0,z,yc*H-h/2*z]]); L=cv2.warpAffine(LG,M,(W,H),flags=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC)
    u=(t-t0)/(.18 if quick else 1.5); xr=xx/W*.35+np.abs(yy/H-yc)*1.4; A=ss((u*1.2-xr)/.3)[...,None]
    s=((t-t0)*(1.6 if quick else .42))%2.2-.3; band=np.exp(-((xx/W+yy/H*.6-s-.3)/.07)**2)[...,None]; l=L.max(-1,keepdims=True)
    if quick: f*=1-A*np.clip(l*3,0,1)
    f+=L*A*(1+band*1.3+1.4*np.exp(-max(0,t-t0-.1)/.35))
def frame(t):
    i=max(j for j,e in enumerate(EDL) if e[0]<=t+1e-6); f=grade(shot(i,t)); a,b=EDL[i][:2]; fd=.13
    if i and not HARD(a) and t-a<fd and EDL[i][2]: f=f*(.5+.5*(t-a)/fd)+grade(shot(i-1,t))*(.5-.5*(t-a)/fd)
    if i+1<len(EDL) and not HARD(b) and b-t<fd and EDL[i+1][2]: f=f*(.5+.5*(b-t)/fd)+grade(shot(i+1,t))*(.5-.5*(b-t)/fd)
    for s in SECT:                       # сахна ауысуы: алтын жарық өтуі
        d=t-s
        if -.35<d<.6: 
            e=np.exp(-(d/.16)**2) ; leak=np.exp(-(((xx/W)+.25*(yy/H)-(.2+d*1.6))/.32)**2)[...,None]; f+=leak*e*np.float32([.12,.42,.85])*.75
    if 74.2<t<75: f*=ss((75-t)/.5)
    if 75<=t<75.6: f*=ss((t-75)/.5)
    if 82.9<t<83.4: f*=ss((83.4-t)/.45)
    if 3.25<=t<3.5: f*=.35+.65*ss((t-3.25)/.25)
    for s,g in ((.1,.5),(1.0,1.0),(2.0,1.2),(54,.7),(66,.5),(84,.55)):   # соққы жарқылы
        if 0<=t-s<.3: f+=np.float32([.45,.75,1.0])*g*np.exp(-(t-s)/.055)*.7
    if t<3 and t>=1: x=(t%1); f=cv2.warpAffine(f,np.float32([[1,0,rg.normal(0,9*K)*np.exp(-x/.1)],[0,1,rg.normal(0,9*K)*np.exp(-x/.1)]]),(W,H),borderMode=1)
    if any(a<=t<b and .55<yc<.85 and st!="slam" for a,b,_,_,_,_,_,yc,st in T): f*=1-SCR*(1.5 if 66<=t<75 else 1.12)
    elif 68<=t<72: f*=1-SCR*1.1
    if t<1: f*=.62*ss(.4+t/.1); logo(f,t,.02,.36,.72,True)
    if 1<=t<2: f*=.5
    if t>=84: 
        r=np.exp(-(((xx/W-.5)/.55)**2+((yy/H-.36)/.33)**2))[...,None]; f+=r*np.float32([.02,.07,.12])*ss((t-84)/2); logo(f,t,84.0,.345,.80)
    dust(f,t,  .16 if t<66 else .3 if t<83.4 else 1.0)
    text(f,t)
    if t>91.7: f*=ss((92.5-t)/.75)
    n=np.random.default_rng(int(t*FPS)).normal(0,.015,(int(1920/1.3),int(1080/1.3),1)).astype(np.float32); f+=cv2.resize(n,(W,H))[...,None]
    return (np.clip(f,0,1)*255+.5).astype(np.uint8)
if __name__=="__main__":
    if sys.argv[2]=="still":
        for t in sys.argv[3].split(","): cv2.imwrite(f"still/{float(t):06.2f}.jpg",frame(float(t)),[1,90])
    else:
        a,b=int(round(float(sys.argv[3])*FPS)),int(round(float(sys.argv[4])*FPS)); cv2.setNumThreads(1)
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","12","-pix_fmt","yuv420p","-threads","1",sys.argv[2]],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0
