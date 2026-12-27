"""rolik.py board ВЫХОД.jpg | render ВЫХОД.mp4 ЗВУК.wav [ШИРИНА] — чёрный манекен идёт по дорожке, образы меняются под бит."""
import cv2,json,os,subprocess,sys,tempfile
import numpy as np
from PIL import Image,ImageDraw
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+"/../../.claude/skills/street-king-reels/scripts")
from reel import font,fit,logo,GOLD
W,H=1080,1920; p=json.load(open(D+"/plan.json",encoding="utf-8")); SW,SH=1000,1300   # холст фигуры
rd=lambda n:cv2.imread(f"{D}/img/{n}.jpg").astype(np.float32)
def cut(im,cloth):
    g=im.min(2); a=np.clip((248-g)/190,0,1)*1.25
    if cloth:
        m=(cv2.GaussianBlur(g,(0,0),1.2)<243).astype(np.uint8); k,l,s,_=cv2.connectedComponentsWithStats(m); m=np.isin(l,[i for i in range(1,k) if s[i,4]>4000]).astype(np.uint8)
        k,l,s,_=cv2.connectedComponentsWithStats(1-m)
        for i in range(1,k):
            if s[i,4]<400: m[l==i]=1
        a=np.maximum(a,cv2.GaussianBlur(cv2.erode(m,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),.9))
    a=np.clip(a,0,1)[...,None]; return np.dstack([np.clip((im-(1-a)*254)/np.maximum(a,.05),0,255),a])
def over(b,s):
    a=s[...,3:]; o=a+b[...,3:]*(1-a); return np.dstack([(s[...,:3]*a+b[...,:3]*b[...,3:]*(1-a))/np.maximum(o,1e-4),o])
def put(s,sx,sy,dx,dy,rot=0,c=(0,0)):   # точка c исходника → (dx,dy) холста
    r=np.deg2rad(rot); M=np.float32([[sx*np.cos(r),-sy*np.sin(r),0],[sx*np.sin(r),sy*np.cos(r),0]]); M[:,2]=[dx-M[0,0]*c[0]-M[0,1]*c[1],dy-M[1,0]*c[0]-M[1,1]*c[1]]
    q=s.copy(); q[...,:3]*=q[...,3:]; q=cv2.warpAffine(q,M,(SW,SH),flags=cv2.INTER_AREA if sx<.7 else cv2.INTER_CUBIC); q[...,3]=np.clip(q[...,3],0,1); q[...,:3]=np.clip(q[...,:3]/np.maximum(q[...,3:],1e-3),0,255); return q
def poly(im,pts):
    m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(pts)],255); return np.dstack([im,cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))).astype(np.float32)/255,(0,0),1.6)])
def taper(q):   # балақ манжетпен тарылады, как у спортивных штанов
    y,x=np.mgrid[:SH,:SW].astype(np.float32); k=np.clip((y-760)/370,0,1)**1.3; sg=np.sign(x-500); c=500+sg*(100+36*k); z=1-.36*k; pm=q.copy(); pm[...,:3]*=pm[...,3:]
    r=cv2.remap(pm.astype(np.float32),(500+sg*100+(x-c)/z).astype(np.float32),y,cv2.INTER_LINEAR); r[...,:3]/=np.maximum(r[...,3:],1e-3); r[...,3]*=np.clip(sg*(sg*100+(x-c)/z)/3,0,1); return r
def figures():
    F={}; TX=np.random.default_rng(1).normal(size=(1300,1000)).astype(np.float32); body=put(cut(rd("dene"),0),1,1,500,30,0,(627,12)); body[...,:3]=body[...,:3]*1.5+14; F["dene"]=body
    ob=cut(rd("obraz"),1); y,x=np.mgrid[:1280,:720]; ob[...,3]*=1-((y>1168)&(x>321)&(x<399)); sh=ob[...,:3].max(2); ob[...,:3]=np.where(sh[...,None]<110,ob[...,:3]*1.4+12,ob[...,:3]); F["aq"]=put(ob,1,1,500,25,0,(362,17))
    ki=cut(rd("kiim"),1); g=ki[...,:3].mean(2); top=ki.copy(); pants=ki.copy(); y,x=np.mgrid[:1280,:720]; light=g>95; hem=y<556
    top[...,3]*=hem; pants[...,3]*=(y>520)&((~light)|(y>556))&(x>190)&(x<530)
    for n,ct,cp in(("qara",(37,35,34),(33,31,31)),("kok",(60,43,32),(54,39,29))):
        t=top.copy(); t[...,:3]=np.float32(ct)*(np.clip(g/220,0,1.1)**4.2)[...,None]*1.3+TX[:1280,:720,None]*1.6; q=pants.copy(); q[...,:3]=np.float32(cp)*np.clip(.72+(g-6)/26,.6,1.7)[...,None]
        f=body.copy(); f[...,3]*=1-np.clip((np.mgrid[:SH,:SW][0]-1130)/12,0,1)
        # кроссовки сзади: пятка + подошва
        L=np.zeros((SH,SW,4),np.float32); 
        for cx in(364,636):
            cv2.ellipse(L,(cx,1186),(38,50),0,0,360,(196,196,202,1),-1,cv2.LINE_AA); cv2.ellipse(L,(cx,1212),(42,22),0,0,360,(226,226,230,1),-1,cv2.LINE_AA); cv2.rectangle(L,(cx-9,1150),(cx+9,1204),(196,194,200,1),-1); cv2.ellipse(L,(cx,1200),(40,9),0,0,180,(170,168,176,1),3,cv2.LINE_AA)
        f=over(f,L); f=over(f,taper(put(q,1.1,.835,500,612,0,(363,556)))); f=over(f,put(t,1.05,.95,500,196,0,(364,70)))
        yy,xx=np.mgrid[:SH,:SW]; cuff=np.exp(-((yy-1140)/20.)**2)*(yy<1168); f[...,:3]*=(1-.38*cuff*(.75+.25*np.sin(xx*1.3)))[...,None]
        im=rd("dvoika-"+n); S=300; qd=np.float32([[186,885],[545,822],[570,1192],[262,1224]] if n=="qara" else [[243,916],[600,882],[602,1197],[273,1249]])
        pr=cv2.warpPerspective(im,cv2.getPerspectiveTransform(qd,np.float32([[0,0],[S,0],[S,S],[0,S]])),(S,S)); f=over(f,put(np.dstack([pr,np.ones((S,S),np.float32)]),.70,.72,500,306,0,(S/2,0)))
        if n=="qara": hd=put(poly(im,[(76,572),(130,554),(222,574),(330,545),(410,508),(440,482),(490,477),(520,508),(526,590),(498,690),(440,768),(340,805),(248,824),(150,755),(92,660)]),.56,.50,500,186,11,(300,560))
        else: hd=put(poly(im,[(238,374),(300,347),(372,337),(440,347),(500,382),(545,442),(583,530),(594,612),(618,652),(555,690),(400,712),(255,703),(200,682),(234,630),(232,520)]),.60,.62,502,6,0,(412,337))
        F[n]=over(f,hd)
    return F
def walk(s,t,back):
    ph=2*np.pi*t*1.0; y,x=np.mgrid[:SH,:SW].astype(np.float32); u=x-500; yh=640.; k=np.clip((y-yh)/560,0,1.2); mx=x.copy(); my=y.copy(); shade=np.ones_like(x)
    for q in(-1,1):
        z=np.sin(ph+(0 if q>0 else np.pi)); m=(u*q>0).astype(np.float32); lift=max(0,z)*84+min(0,z)*24
        my+=m*lift*k**1.4; bend=max(0,z)*np.exp(-((y-930)/150)**2)*13; mx+=m*q*(bend*-1+k*(16+8*z)); sc=1-.05*z*k; cx=500+q*125; mx=np.where(m>0,cx+(mx-cx)/sc,mx)
        a=np.clip((u*q-120)/60,0,1)*np.clip((y-300)/320,0,1)*(1-np.clip((y-760)/60,0,1)); my+=a*-z*44; mx+=a*q*z*14; shade*=1-.42*m*max(0,z)*np.clip((y-900)/170,0,1)
    up=1-np.clip((y-520)/260,0,1); mx+=-np.sin(ph)*13*up+np.sin(ph)*9*np.exp(-((y-660)/130)**2); my+=np.cos(2*ph)*9*up+np.sin(ph)*u*.035*np.exp(-((y-290)/120)**2)-np.sin(ph)*u*.03*np.exp(-((y-650)/120)**2)
    pm=s.copy(); pm[...,:3]*=pm[...,3:]; o=cv2.remap(pm.astype(np.float32),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR); o[...,:3]*=shade[...,None]; return o
def stage():
    y,x=np.mgrid[:H,:W].astype(np.float32); b=np.float32([92,140,176]); im=np.ones((H,W,3),np.float32)*b; rng=np.random.default_rng(3); im*=(1+.05*cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),sigmaX=2,sigmaY=60)*9)[...,None]
    for i in range(0,W,72): im[:,i:i+5]*=.68; im[:,i+5:i+8]*=1.12
    im*=(.42+1.0*np.exp(-(((x-540)/430)**2+((y-900)/640)**2)))[...,None]
    fl=1500; g=np.clip((y-fl)/420,0,1); f=np.float32([30,28,30])*(1.5-g*.7)[...,None]; im=np.where((y>fl)[...,None],f+np.float32([30,60,84])*(np.exp(-((x-540)/360)**2-((y-fl)/170)**2))[...,None],im); im[fl-16:fl]=(40,110,150)
    q=Image.fromarray(np.clip(im,0,255)[...,::-1].astype(np.uint8)); L=Image.new("RGB",(W,H)); d=ImageDraw.Draw(L); d.text((540,385),"STREET.KING",font=fit("STREET.KING","Black",118,880),fill=(255,190,84),anchor="mm")
    gl=cv2.GaussianBlur(np.asarray(L).astype(np.float32),(0,0),30)+cv2.GaussianBlur(np.asarray(L).astype(np.float32),(0,0),9)*.5; q=np.asarray(q).astype(np.float32)+gl*.5; a=np.asarray(L).max(2,keepdims=True)/255.; q=q*(1-a)+np.float32([255,244,214])*a; return q[...,::-1].copy()
def belt(im,t):
    A=lambda v:(v-1470)/340; top,bot=1490,1800; hw=lambda y:215+125*(y-top)/(bot-top)
    pts=np.int32([[540-hw(top)-34,top],[540+hw(top)+34,top],[540+hw(bot)+44,bot],[540-hw(bot)-44,bot]]); cv2.fillPoly(im,[pts],(44,42,42),cv2.LINE_AA); cv2.polylines(im,[pts],True,(60,140,190),3,cv2.LINE_AA)
    cv2.fillPoly(im,[np.int32([[540-hw(top),top],[540+hw(top),top],[540+hw(bot),bot],[540-hw(bot),bot]])],(20,19,20),cv2.LINE_AA)
    for i in range(7):
        v=((i+t*2.2)%7)/7; y=top+(bot-top)*v**1.25; cv2.line(im,(int(540-hw(y)),int(y)),(int(540+hw(y)),int(y)),(46,44,46),2+int(3*v),cv2.LINE_AA)
    cv2.rectangle(im,(540-int(hw(bot))-44,bot),(540+int(hw(bot))+44,bot+38),(30,28,28),-1)
F=ST=None; PH={}
def frame(t):
    global F,ST
    if F is None: F=figures(); ST=stage()
    c=next((c for c in p["clips"] if c["at"]<=t+1e-6<c["end"]),None)
    if c is None: return np.asarray(logo(t-p["logo_at"],p["logo_lines"]).convert("RGB"))[...,::-1]
    q=t-c["at"]; u=q/(c["end"]-c["at"]); pop=np.exp(-q/.09)
    if "photo" in c:
        im=rd(c["photo"]); z=1+.07*u; im=cv2.warpAffine(im,np.float32([[z,0,1080*(1-z)*.62],[0,z,1920*(1-z)*.5]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*1.12
    elif "trio" in c:
        im=ST.copy()
        for i,n in enumerate(c["trio"]):
            k=np.clip((q-i*.15)/.3,0,1); k=1-(1-k)**3; z=.70; cx=(205,540,875)[i]; sp=cv2.warpAffine(walk(F[n],t+i*.0,0),np.float32([[z,0,cx-500*z],[0,z,1600-1240*z+(1-k)*160]]),(W,H),flags=cv2.INTER_AREA)*k
            cv2.ellipse(im,(cx,1600),(150,20),0,0,360,(12,12,14),-1,cv2.LINE_AA); im=im*(1-sp[...,3:])+sp[...,:3]
    else:
        im=ST.copy(); belt(im,t); fy=1690; M=np.float32([[1,0,40],[0,1,fy-1240]]); sp=cv2.warpAffine(walk(F[c["look"]],t,0),M,(W,H)); ln=None
        if "prev" in c and q<.45:   # золотая линия сверху вниз «переодевает» манекен
            ln=430+(q/.45)*1290; pv=cv2.warpAffine(walk(F[c["prev"]],t,0),M,(W,H)); m=np.clip((ln-np.arange(H,dtype=np.float32))/14+.5,0,1)[:,None,None]; sp=sp*m+pv*(1-m)
        sd=cv2.GaussianBlur(np.clip(cv2.warpAffine(sp[...,3],np.float32([[1,0,0],[0,.10,fy-8-.10*fy]]),(W,H)),0,1),(0,0),14); im*=(1-.65*sd)[...,None]
        a=sp[...,3:]; rim=np.clip(cv2.GaussianBlur(1-sp[...,3],(0,0),5),0,1)[...,None]*a; im=im*(1-a)+sp[...,:3]+rim*np.float32([50,110,150])*.62
        if ln is not None: v=np.arange(H,dtype=np.float32)-ln; X=np.exp(-((np.arange(W)-540)/330.)**4); im+=((np.exp(-(v/5)**2)*1.1+np.exp(-(v/46)**2)*.4)[:,None]*X[None])[...,None]*np.float32([90,190,255]); pop=0
        z=1.0+.05*u+.04*pop; im=cv2.warpAffine(im,np.float32([[z,0,540-540*z],[0,z,1050-1050*z]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    im=im+pop*np.float32([90,150,190])*(.45 if c["at"] and "look" not in c else 0); im=Image.fromarray(np.clip(im,0,255)[...,::-1].astype(np.uint8))
    if "text" in c:
        d=ImageDraw.Draw(im); k=min(1,q/.2); k=1-(1-k)**3; dy=int((1-k)*40)
        if "num" in c: d.ellipse((58,168+dy,170,280+dy),fill=GOLD); d.text((114,223+dy),str(c["num"]),font=font("Black",76),fill=(20,14,8),anchor="mm"); d.text((200,224+dy),c["text"][0],font=fit(c["text"][0],"Black",98,810),fill="white",anchor="lm",stroke_width=5,stroke_fill=(20,14,8))
        if "trio" in c:
            for i,x in enumerate((205,540,875)): d.ellipse((x-52,1668,x+52,1772),fill=GOLD); d.text((x,1719),str(i+1),font=font("Black",72),fill=(20,14,8),anchor="mm")
        for i,l in enumerate(c["text"] if "num" not in c else []): d.text((540,150+i*92+dy),l,font=fit(l,"Black",92,900),fill="white" if i==0 else GOLD,anchor="mm",stroke_width=5,stroke_fill=(20,14,8))
    return np.asarray(im)[...,::-1]
if __name__=="__main__":
    m,out=sys.argv[1:3]
    if m=="board":
        T=[.25,1.75,2.72,3.25,5.72,6.25,9.0,10.25,13.0,14.8]; cv2.imwrite(out,cv2.copyMakeBorder(np.vstack([np.hstack([cv2.copyMakeBorder(cv2.resize(frame(t),(360,640),interpolation=cv2.INTER_AREA),0,14,0,14,0) for t in r]) for r in(T[:5],T[5:10])]),14,0,14,0,cv2.BORDER_CONSTANT),[1,92])
    if m=="part":
        a,b,w=map(int,sys.argv[3:6]); cv2.setNumThreads(1); h=w*16//9; e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","30","-i","-","-c:v","libx264","-preset","fast","-crf","15","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(a,b): f=frame(i/30); e.stdin.write((f if w==W else cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA)).astype(np.uint8).tobytes())
        e.stdin.close(); sys.exit(e.wait())
    if m=="render":
        w=sys.argv[4] if len(sys.argv)>4 else "1080"; N=int(p["duration"]*30); T=tempfile.mkdtemp(); q=[subprocess.Popen([sys.executable,__file__,"part",f"{T}/{i}.mp4",str(N*i//4),str(N*(i+1)//4),w]) for i in range(4)]
        if any([z.wait() for z in q]): sys.exit("рендер не удался")
        open(T+"/l","w").write("".join(f"file {i}.mp4\n" for i in range(4))); subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",T+"/l","-i",sys.argv[3],"-map","0:v","-map","1:a","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("видео ->",out)
