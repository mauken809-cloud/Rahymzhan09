"""v2: как в примере клиента — комната, дорожка, статичная камера, смена образов на бит. Команды те же, что у rolik.py."""
import json,sys
import rolik as R
from rolik import *
p=R.p=json.load(open(D+"/plan2.json",encoding="utf-8")); rng=np.random.default_rng(4)
def stage():
    y,x=np.mgrid[:H,:W].astype(np.float32); g=cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),sigmaX=1.6,sigmaY=70)*11; g+=cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),sigmaX=9,sigmaY=160)*22
    im=np.float32([134,170,194])*(1+.045*g)[...,None]
    for i in range(-40,W,190): im[:,max(0,i):i+3]*=.80; im[:,max(0,i+3):i+5]*=1.05
    im*=(.80+.30*np.exp(-(((x-620)/620)**2+((y-700)/800)**2)))[...,None]
    fl=1600; v=np.clip((y-fl)/(H-fl),0,1); zz=1/(.30+v); X=(x-540)*zz/95; Z=zz*13; a=np.abs((X%2)-1)+np.abs((Z%2)-1); pat=np.select([np.abs(a-1)<.12,a<.30,(a>1.55)],[2,1,3],0); C=np.float32([[44,22,112],[96,150,196],[28,14,58],[60,40,150]])[pat]
    c=C*(1+.16*rng.normal(size=(H,W,1)))*(.62+.45*v[...,None]); c=cv2.GaussianBlur(c.astype(np.float32),(0,0),1.1); im=np.where((y>fl)[...,None],c,im); im[fl-26:fl]=im[fl-26:fl]*.5+np.float32([40,60,78]); im[fl:fl+14]*=.45
    q=Image.fromarray(np.clip(im,0,255)[...,::-1].astype(np.uint8)); d=ImageDraw.Draw(q)
    # картина с названием
    s=Image.new("L",(W,H)); ImageDraw.Draw(s).rectangle((128,30,980,520),fill=150); q=Image.composite(Image.new("RGB",(W,H),(40,26,14)),q,Image.fromarray(cv2.GaussianBlur(np.asarray(s),(0,0),16))); d=ImageDraw.Draw(q)
    d.rectangle((120,14,968,500),fill=(18,16,18)); d.rectangle((136,30,952,484),fill=(28,24,26)); d.rectangle((150,44,938,470),outline=GOLD,width=3); d.text((544,150),"STREET.KING",font=fit("STREET.KING","Black",112,730),fill=GOLD,anchor="mm"); d.text((544,240),"СЕМЕЙ · АЯГӨЗ",font=fit("СЕМЕЙ · АЯГӨЗ","Bold",44,600),fill=(226,214,196),anchor="mm")
    # ваза с сухоцветом
    n=np.asarray(q)[...,::-1].astype(np.float32).copy()
    for i in range(11):
        a=-.42+.085*i+rng.normal()*.03; Lh=430+rng.random()*230; bx,by=112,1330; ex=bx+np.sin(a)*Lh; ey=by-np.cos(a)*Lh; cv2.line(n,(bx,by),(int(ex),int(ey)),(66,116,150),3,cv2.LINE_AA)
        for j in range(260):
            u=rng.random(); w=np.sin(np.pi*min(1,u*1.05))**.6; px=bx+(ex-bx)*(.52+.5*u); py=by+(ey-by)*(.52+.5*u); th=a+rng.choice([-1,1])*(.35+rng.random()*.35); l=(16+26*rng.random())*w; col=np.float32([92,152,196])*(.72+.5*rng.random()); cv2.line(n,(int(px),int(py)),(int(px+np.sin(th)*l),int(py-np.cos(th)*l*.8)),col.tolist(),1,cv2.LINE_AA)
    yy=np.arange(1300,1690); prof=np.interp(yy,[1300,1330,1380,1500,1600,1690],[40,34,58,92,84,52]); sh=np.clip(1-np.abs(x[0]-112)/1,0,1)
    for Y,w in zip(yy,prof): xs=np.arange(max(0,int(112-w)),int(112+w)); u=(xs-112)/w; n[Y,xs]=np.float32([226,232,236])*(.98-.40*np.clip(u,0,1)**2-.14*np.clip(-u,0,1)**2)[:,None]*(1-.06*(np.sin(Y/9.)>.4))
    n[1684:1712,20:215]*=.6; return n
def belt(im,t):
    top,bot=1560,1838; hw=lambda y:178+104*(y-top)/(bot-top); P4=lambda e,a,b:np.int32([[560-hw(a)-e,a],[560+hw(a)+e,a],[560+hw(b)+e*1.3,b],[560-hw(b)-e*1.3,b]])
    cv2.fillPoly(im,[P4(60,top+30,bot+70)],(26,16,34)); cv2.fillPoly(im,[P4(40,top,bot)],(52,50,50),cv2.LINE_AA); cv2.fillPoly(im,[P4(0,top,bot)],(27,26,26),cv2.LINE_AA)
    for i in range(3):
        v=((i+t*1.1)%3)/3; y=top+(bot-top)*v**1.25; cv2.line(im,(int(560-hw(y)),int(y)),(int(560+hw(y)),int(y)),(38,37,37),2,cv2.LINE_AA)
    cv2.fillPoly(im,[np.int32([[560-hw(bot)-52,bot],[560+hw(bot)+52,bot],[560+hw(bot)+48,bot+46],[560-hw(bot)-48,bot+46]])],(38,36,36),cv2.LINE_AA); cv2.rectangle(im,(420,bot+14),(520,bot+32),(210,210,214),-1)
CR=dict.fromkeys(("dene","aq","qara","kok"),646); CR["al"]=766; IN={"dene":74,"aq":34,"qara":80,"kok":80,"al":34}
Y,Xx=np.mgrid[:SH,:SW].astype(np.float32); U=Xx-500
def walk(s,t,n):
    """Ноги — отдельные слои: передняя идёт по центру и ниже, задняя поднимается и уходит в тень; таз и плечи качаются навстречу."""
    ph=2*np.pi*t*.90; yh=640.; k=np.clip((Y-yh)/560,0,1.25); hip=np.exp(-((Y-650)/140)**2); up=1-np.clip((Y-500)/240,0,1); sw=np.sin(ph)
    gx=-(sw*15*hip+(sw*5)*up+sw*9*k*(1-hip)*0); gy=np.cos(2*ph)*10*(1-k.clip(0,1)*.6)-sw*U*.06*np.exp(-((Y-300)/110)**2)*(np.abs(U)<230)+sw*U*.05*np.exp(-((Y-640)/90)**2)
    out=None; pm=s.copy(); order=(1,-1) if np.cos(ph)>0 else (-1,1); L={}
    for q in(-1,1):
        c=np.cos(ph+(0 if q>0 else np.pi)); z=np.sin(ph+(0 if q>0 else np.pi)); f=c   # c=+1 нога впереди, −1 сзади; z>0 — перенос
        lift=np.clip(z,0,1)*56; fore=46*f; mx=Xx+gx.copy(); my=Y+gy.copy(); my+=k**1.35*(lift-fore+14); mx+=q*k*(IN[n]*(1-.55*np.clip(z,0,1)))-q*np.clip(z,0,1)*15*np.exp(-((Y-930)/140)**2); sc=1+.09*f*k; cx=500+q*(125-IN[n]*k); mx=np.where(k>0,cx+(mx-q*IN[n]*k-(cx-0)+0)/sc+q*IN[n]*k,mx)
        a=(n!="al")*np.clip((np.abs(U)-120)/60,0,1)*np.clip((Y-300)/320,0,1)*(1-np.clip((Y-770)/50,0,1)); sg=np.sign(U); sa=np.sin(ph)*sg; my+=-a*(-sa)*58*(n!="aq")+a*sa*14*(n=="aq"); mx+=a*sg*np.abs(sa)*10
        m=pm.copy(); m[...,3]*=1-np.clip((Y-CR[n])/6,0,1)*(U*q<0) if n!="al" else np.where(Y>CR[n],U*q>0,U*q>-45); m[...,:3]*=m[...,3:]; o=cv2.remap(m.astype(np.float32),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR)
        o[...,:3]*=(1-np.clip(-f,0,1)*.38*np.clip((Y-760)/260,0,1)-.10*np.clip(z,0,1)*np.clip((Y-900)/200,0,1))[...,None]; L[q]=(f,o)
    b,f=sorted(L.values(),key=lambda v:v[0]); b,f=b[1],f[1]; return b*(1-f[...,3:])+f
def body3(L,t):
    """Слоистая фигура: шаг ног из walk(), плечи навстречу тазу, руки машут от плеча в противофазе с ногами."""
    o=walk(L["l"],t,"al"); ph=2*np.pi*t*.90; sw=np.sin(ph); up=1-np.clip((Y-500)/240,0,1); hip=np.exp(-((Y-650)/140)**2)
    gx=-(sw*15*hip+sw*5*up); gy=np.cos(2*ph)*10*(1-np.clip((Y-640)/560,0,1)*.6)-sw*U*.06*np.exp(-((Y-300)/110)**2)*(np.abs(U)<230)+sw*U*.05*np.exp(-((Y-640)/90)**2)
    def add(o,s,M=None,sh=1):
        q=s.copy(); q[...,:3]*=q[...,3:]*sh
        if M is not None: q=cv2.warpAffine(q.astype(np.float32),M,(SW,SH),flags=cv2.INTER_LINEAR)
        q=cv2.remap(q.astype(np.float32),(Xx+gx-20*np.clip((640-Y)/560,0,1)).astype(np.float32),(Y+gy).astype(np.float32),cv2.INTER_LINEAR); return o*(1-q[...,3:])+q
    A=[]
    for q,(px,py) in((-1,(345,290)),(1,(632,290))):
        fw=-np.cos(ph+(0 if q>0 else np.pi)); rot=np.deg2rad(q*(3.6*fw-.8)); ys=1-.075*max(fw,0)-.05*max(-fw,0); xs=1+.05*fw; c,s=np.cos(rot),np.sin(rot); R2=np.float32([[c,-s],[s,c]])@np.diag([xs,ys]).astype(np.float32); A.append((fw,L[q],np.float32(np.c_[R2,np.float32([px,py])-R2@np.float32([px,py])])))
    A.sort(key=lambda v:v[0]); o=add(o,L["t"])
    for fw,l,M in A: o=add(o,l,M,1+.10*fw)
    return o
F=ST=None
def frame(t):
    global F,ST
    if F is None: F=figures(); F["al"]=__import__("aldy").layers(D+"/img/aldy-qiylgan.png",F["dene"]); ST=stage()
    c=next((c for c in p["clips"] if c["at"]<=t+1e-6<c["end"]),None)
    if c is None: return np.asarray(logo(t-p["logo_at"],p["logo_lines"]).convert("RGB"))[...,::-1]
    im=ST.copy(); belt(im,t); z=1.13; sp=cv2.warpAffine(body3(F["al"],t) if c["look"]=="al" else walk(F[c["look"]],t,c["look"]),np.float32([[z,0,560-500*z],[0,z,1768-1240*z]]),(W,H),flags=cv2.INTER_LINEAR)
    sd=cv2.GaussianBlur(np.clip(cv2.warpAffine(sp[...,3],np.float32([[1,0,0],[0,.10,1755-.10*1768]]),(W,H)),0,1),(0,0),13); im*=(1-.55*sd)[...,None]; wl=cv2.GaussianBlur(cv2.resize(sp[...,3],(270,480)),(0,0),14); im*=(1-.16*cv2.resize(wl,(W,H)))[...,None]
    a=sp[...,3:]; lit=1.05+.22*np.clip((560-np.arange(W))/500,-1,1); im=im*(1-a)+sp[...,:3]*lit[None,:,None]+a*np.float32([5,7,9])
    e=c["end"]-t
    if c["look"]=="dene" and e<.2 or c["look"]=="aq" and t-c["at"]<.13:   # короткий вертикальный смаз, как в примере
        h=int(60+520*(1-e/.2)) if c["look"]=="dene" else int(420*(1-(t-c["at"])/.13))+1; im=cv2.blur(im.astype(np.float32),(1,h|1))
    im=Image.fromarray(np.clip(im+rng.normal(size=(H,W,1)).astype(np.float32)*1.2,0,255)[...,::-1].astype(np.uint8))
    if "text" in c: d=ImageDraw.Draw(im); y=960+int(30*np.exp(-t/.08)); d.text((540,y),c["text"],font=fit(c["text"],"Black",62,900),fill="white",anchor="mm",stroke_width=2,stroke_fill=(30,30,30))
    return np.asarray(im)[...,::-1]
R.frame=frame
if __name__=="__main__":
    m,out=sys.argv[1:3]
    if m=="board": T=[.3,.57,.84,1.1,4.3,5.2,6.7,6.98,7.26,7.54,7.82,8.2,10.4,10.9,13.8]; cv2.imwrite(out,np.vstack([np.hstack([cv2.copyMakeBorder(cv2.resize(frame(t),(360,640),interpolation=cv2.INTER_AREA),7,7,7,7,0) for t in T[i:i+5]]) for i in(0,5,10)]),[1,92])
    if m=="part":
        a,b=map(int,sys.argv[3:5]); cv2.setNumThreads(1); e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(a,b): e.stdin.write(np.ascontiguousarray(frame(i/30)).tobytes())
        e.stdin.close(); sys.exit(e.wait())
    if m=="render":
        N=int(p["duration"]*30); T=tempfile.mkdtemp(); q=[subprocess.Popen([sys.executable,__file__,"part",f"{T}/{i}.mp4",str(N*i//4),str(N*(i+1)//4)]) for i in range(4)]
        if any([z.wait() for z in q]): sys.exit("рендер не удался")
        open(T+"/l","w").write("".join(f"file {i}.mp4\n" for i in range(4))); subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",T+"/l","-i",sys.argv[3],"-map","0:v","-map","1:a","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-c:v","libx264","-preset","veryfast","-b:v","10M","-maxrate","13M","-bufsize","20M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("видео ->",out)
