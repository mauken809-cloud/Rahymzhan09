"""v3: манекен повторяет движение из присланного видео. qozgalys.npz — координаты суставов по кадрам (MediaPipe Pose), чужих кадров в ролике нет.
Каждая фигура разрезана на торс, руки, ноги; слои сгибаются по костям. Команды: board | part | render, как у rolik2.py."""
import json,os,subprocess,sys,tempfile
import cv2,numpy as np
import rolik2 as R2, rolik as R, aldy
from rolik import W,H,SW,SH,D,logo,font,fit
from PIL import Image,ImageDraw
p=R.p=json.load(open(D+"/plan3.json",encoding="utf-8")); Q=np.load(D+"/qozgalys.npz"); LEN=Q["len"]; SL,SWD=1.22,1.15
v2=lambda *a:np.array(a,np.float32)
# суставы на исходных фигурах: ухо-середина, плечи, локти, кисти, таз, колени, щиколотки (право экрана, лево экрана)
J={"dene":dict(e=(500,130),s=((622,276),(378,276)),l=((670,456),(330,458)),w=((690,611),(310,611)),h=((562,611),(438,611)),k=((590,883),(410,886)),a=((604,1152),(396,1153))),
"aq":dict(e=(500,108),s=((622,262),(385,240)),l=((655,427),(341,387)),w=((660,585),(400,429)),h=((562,612),(438,612)),k=((571,882),(429,884)),a=((573,1161),(427,1162))),
"al":dict(e=(476,118),s=((612,280),(364,300)),l=((643,456),(322,476)),w=((641,618),(352,655)),h=((560,655),(428,655)),k=((577,895),(410,905)),a=((562,1105),(430,1120))),
"kok":dict(e=(500,130),s=((632,270),(368,270)),l=((676,455),(324,455)),w=((668,640),(332,640)),h=((570,640),(430,640)),k=((598,900),(402,900)),a=((632,1160),(368,1160)))}
Y,X=np.mgrid[:SH,:SW].astype(np.float32); pm=aldy.pm; mir=lambda P:[(1000-x,y) for x,y in P]
def split():
    F=R.figures(); A=aldy.layers(D+"/img/aldy-qiylgan.png",F["dene"]); G={}
    arm={"dene":[(322,290),(336,262),(352,252),(366,275),(376,330),(385,396),(381,440),(373,480),(364,560),(352,640),(352,740),(200,740),(200,225)],"kok":[(372,222),(352,300),(363,340),(363,400),(353,540),(352,640),(342,664),(336,700),(326,740),(200,740),(200,222)]}
    raq=[(652,222),(618,300),(612,350),(611,430),(620,520),(626,560),(628,700),(740,700),(740,222)]
    for n in J:
        cr={"dene":684,"aq":742,"al":766,"kok":684}[n]; hem={"dene":560,"aq":596,"al":640,"kok":655}[n]
        if n=="al": T,B={1:A[1],-1:A[-1]},A["l"]; t=A["t"]
        else:
            f=F[n]; T={}
            if n=="dene": f[...,:3]=np.minimum(f[...,:3],62); f[...,3]=np.clip((f[...,3]-.25)/.75,0,1)
            if n=="kok": z=(Y>656)&(Y<1125); f[...,:3]=np.where(z[...,None],np.minimum(f[...,:3],np.float32([92,70,54])),f[...,:3])
            if n=="aq": f[:196,:,:3]=np.minimum(f[:196,:,:3],58); z=(Y>606)&(Y<1125)&(np.abs(X-500)<136); f[...,:3]=np.where(z[...,None],np.minimum(f[...,:3],58),f[...,:3])
            cut=np.zeros((SH,SW),np.float32)
            for q,poly in((1,raq if n=="aq" else mir(arm[n])),(-1,None if n=="aq" else arm[n])):
                if poly is None: continue
                m=pm(poly); cp={"dene":[(330,300),(350,330),(383,397),(381,440),(373,480),(364,560),(352,640),(352,740),(200,740),(200,300)]}.get(n); cut=np.maximum(cut,m*np.clip((Y-300)/60,0,1) if n=="aq" else pm(cp if q<0 else mir(cp)) if cp else m); ka=[(396,222),(372,300),(383,340),(381,400),(362,540),(353,625),(342,664),(336,700),(326,740),(200,740),(200,222)]; mm=m if n!="kok" else pm(ka if q<0 else mir(ka)); T[q]=np.dstack([f[...,:3],np.clip((f[...,3]-.3)/.7,0,1)*mm])
            t=np.dstack([f[...,:3],f[...,3]*(1-cut)*np.clip((hem-Y)/2,0,1)]); B=np.dstack([f[...,:3],f[...,3]*(1-(cut>.5)*1.)*np.clip((Y-hem+70)/4,0,1)])
            if n=="kok":   # под худи продлеваем пояс брюк вверх
                for y in range(560,662): B[y]=f[668]
                lm=146+.15*(Y-655); B[...,3]*=np.where(Y<778,np.clip(lm-np.abs(X-500),0,1),1)
            if n=="aq":
                for y in range(526,604): B[y]=f[608]; B[y,:,3]*=(np.abs(X[y]-505)<114)
        g={"t":t,"T":T}
        for q in(1,-1): g["leg",q]=np.dstack([B[...,:3],B[...,3]*np.clip(((X-500)*q+np.where(Y<cr,7,1))/1.5,0,1)])
        pf=np.clip((cr-8-Y)/40,0,1)*np.clip((78-np.abs(X-500))/26,0,1); g["p"]=np.dstack([B[...,:3],B[...,3]*pf]); G[n]=g
    for g in G.values():
        for k,s in list(g.items())+list(g["T"].items()):
            if k!="T": s[...,:3]*=s[...,3:]
    return G
def bone(a,b,A,B,ws,ls=None):
    """обратное отображение: точка кадра → точка исходника; кость a→b стала A→B"""
    a,b,A,B=map(lambda q:np.asarray(q,np.float32),(a,b,A,B)); l=np.linalg.norm(b-a); d=(b-a)/l; L=max(np.linalg.norm(B-A),1.); E=(B-A)/L; ls=ls or L/l
    M=np.outer(d,E)/ls+np.outer(v2(-d[1],d[0]),v2(-E[1],E[0]))/ws; return M.astype(np.float32),(a-M@A).astype(np.float32),E
def draw(o,s,ch,jt,r,dark=1.,shadow=0,ext=170,neck=0):
    """ch — цепочка костей, jt — суставы между ними в кадре"""
    P=np.array([q for q in jt]+[ch["end"]]); x0,y0=np.maximum(P.min(0)-ext,0).astype(int); x1,y1=(P.max(0)+ext).astype(int); x1,y1=min(x1,W),min(y1,H); y,x=np.mgrid[y0:y1,x0:x1].astype(np.float32); C=ch["c"]; mx=my=None
    for i,(M,c,E) in enumerate(C):
        X_=M[0,0]*x+M[0,1]*y+c[0]; Y_=M[1,0]*x+M[1,1]*y+c[1]
        if mx is None: mx,my=X_,Y_
        else:
            n=C[i-1][2]+E; n=n/max(np.linalg.norm(n),.2); j=jt[i-1]; w=np.clip(((x-j[0])*n[0]+(y-j[1])*n[1])/(2*r[i-1])+.5,0,1); w=w*w*(3-2*w)
            if neck: T=C[0][2]; h=(x-j[0])*T[0]+(y-j[1])*T[1]; w=w*np.clip((neck+np.maximum(h,0)*1.3-np.abs((y-j[1])*T[0]-(x-j[0])*T[1]))/45,0,1)
            mx=mx*(1-w)+X_*w; my=my*(1-w)+Y_*w
    q=cv2.remap(s.astype(np.float32),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR)
    if not np.isscalar(dark): q[...,:3]*=(1-(1-dark[0])*np.clip((y-dark[1])/dark[2],0,1))[...,None]
    z=o[y0:y1,x0:x1]
    if shadow: z[...,:3]*=1-shadow*cv2.GaussianBlur(q[...,3],(0,0),13)[...,None]
    z[:]=z*(1-q[...,3:])+q
def pose(n,u):
    """координаты суставов примера в момент u (0…1), подогнанные под пропорции фигуры"""
    m=Q[n]; f=u*(len(m)-1); i=int(f); i=min(i,len(m)-2); g=m[i]+(m[i+1]-m[i])*(f-i); j=J[n]; c=lambda q:np.asarray(q,np.float32)
    ref=dict(e=(g[0]+g[1])/2,s=(g[2],g[3]),l=(g[4],g[5]),w=(g[6],g[7]),h=(g[8],g[9]),k=(g[10],g[11]),a=(g[12],g[13]))
    ms,mh=(ref["s"][0]+ref["s"][1])/2,(ref["h"][0]+ref["h"][1])/2; rs,rh=(c(j["s"][0])+c(j["s"][1]))/2,(c(j["h"][0])+c(j["h"][1]))/2; rh=v2(500,rh[1]); rs=v2((500+rs[0])/2 if n=="al" else 500,rs[1])
    def go(A,a,b,ra,rb,L,lo): d=rb-ra; q=np.linalg.norm(d); return A+d/max(q,1)*np.linalg.norm(c(b)-c(a))*SL*np.clip(q/L,lo,1.06)
    hip=mh.copy(); S=go(hip,rh,rs,mh,ms,LEN[4],.9); tb=bone(rh,rs,hip,S,SWD); ti=np.linalg.inv(tb[0]); at=lambda q:ti@(c(q)-tb[1]); o=dict(hip=hip,S=S,tb=tb,rs=rs,rh=rh)
    for k in(0,1):
        s=at(j["s"][k])+v2(0,(ref["s"][k]-ms)[1]*0-(at(j["s"][k])-S)[1]*.0); l=go(s,j["s"][k],j["l"][k],ref["s"][k],ref["l"][k],LEN[0],.55); w=go(l,j["l"][k],j["w"][k],ref["l"][k],ref["w"][k],LEN[1],.45); h=at(j["h"][k])+v2(0,(ref["h"][k]-mh)[1]*.3)
        kn=go(h,j["h"][k],j["k"][k],ref["h"][k],ref["k"][k],LEN[2],.6); an=go(kn,j["k"][k],j["a"][k],ref["k"][k],ref["a"][k],LEN[3],.4); o[k]=[s,l,w,h,kn,an]
    low=max(ref["a"][0][1],ref["a"][1][1]); dy=low-max(o[0][5][1],o[1][5][1]); lead=0 if ref["a"][0][1]>ref["a"][1][1] else 1; dx=(ref["a"][lead][0]-o[lead][5][0])*.5; sh=v2(dx,dy); o["hip"]=hip+sh; o["S"]=S+sh; o["tb"]=bone(rh,rs,hip+sh,S+sh,SWD)
    for k in(0,1): o[k]=[q+sh for q in o[k]]
    e=ref["e"]-ms; r=c(j["e"])-rs; o["e"]=o["S"]+e/np.linalg.norm(e)*np.linalg.norm(r)*SL*np.clip(np.linalg.norm(e)/LEN[5],.80,1.05); o["dz"]=ref["a"][0][1]-ref["a"][1][1]; return o
def body(n,u):
    g=G[n]; j=J[n]; o=np.zeros((H,W,4),np.float32); q=pose(n,u); tb=q["tb"]; dn=(tb[0],tb[1],-tb[2]); neck=q["S"]+(q["e"]-q["S"])*.42; nr=q["rs"]+(np.float32(j["e"])-q["rs"])*.42
    order=(1,0) if q["dz"]>0 else (0,1)   # дальняя нога первой
    def leg(k,far):
        s,l,w,h,kn,an=q[k]; sg=1 if k==0 else -1; t=bone(j["h"][k],j["k"][k],h,kn,SWD); b=bone(j["k"][k],j["a"][k],kn,an,SWD); d=b[2]; f=d*.35+v2(0,.65); f/=np.linalg.norm(f); a=np.float32(j["a"][k]); ft=bone(a,a+v2(0,60),an,an+f*60*1.12,SWD)
        amt=min(abs(q["dz"])/90,1) if far else 0; draw(o,g["leg",sg],dict(c=[dn,t,b,ft],end=an),[h,kn,an-d*14],[95 if n=='dene' else 46,40,16],(1-.42*amt,kn[1]-160,260))
    def arm(k):
        sg=1 if k==0 else -1
        if sg not in g["T"]: return
        s,l,w=q[k][:3]; U=bone(j["s"][k],j["l"][k],s,l,SWD); V=bone(j["l"][k],j["w"][k],l,w,SWD); draw(o,g["T"][sg],dict(c=[dn,U,V],end=w),[s,l],[56,36],1.,0 if n=="kok" else .30,190)
    if n=="kok": arm(0); arm(1)
    leg(order[0],1); leg(order[1],0); draw(o,g["p"],dict(c=[tb],end=q["hip"]),[q["S"]],[],1.,0,240)
    hd=bone(q["rs"],j["e"],q["S"],q["e"],SWD); draw(o,g["t"],dict(c=[tb,(hd[0],hd[1],hd[2])],end=q["hip"]),[neck],[30],1.,0,330,115 if n in('dene','aq') else 165)
    if n!="kok": arm(0); arm(1)
    return o,q
def belt(im,t):
    TL,TR,BR,BL=map(np.float32,((392,1618),(748,1610),(664,1850),(232,1842))); at=lambda u,v:(TL*(1-u)+TR*u)*(1-v)+(BL*(1-u)+BR*u)*v; sh=np.zeros((H,W),np.float32); cv2.fillPoly(sh,[np.int32([TL-(30,0),TR+(36,0),BR+(60,66),BL+(-50,66)])],1.); im*=(1-.6*cv2.GaussianBlur(sh,(0,0),14))[...,None]
    cv2.fillPoly(im,[np.int32([TL,TR,BR,BL])],(52,50,50),cv2.LINE_AA); cv2.fillPoly(im,[np.int32([at(.09,.03),at(.91,.03),at(.91,.98),at(.09,.98)])],(27,26,26),cv2.LINE_AA)
    for i in range(3): v=(((i+t*1.1)%3)/3)**1.25; cv2.line(im,tuple(at(.09,v).astype(int)),tuple(at(.91,v).astype(int)),(38,37,37),2,cv2.LINE_AA)
    cv2.fillPoly(im,[np.int32([BL,BR,BR+(-2,46),BL+(0,46)])],(36,34,34),cv2.LINE_AA); cv2.fillPoly(im,[np.int32([BL+(46,14),BL+(146,16),BL+(146,34),BL+(46,32)])],(210,210,214),cv2.LINE_AA)
G=ST=None; rng=R2.rng
def frame(t):
    global G,ST
    if G is None: G=split(); ST=R2.stage()
    c=next((c for c in p["clips"] if c["at"]<=t+1e-6<c["end"]),None)
    if c is None: return np.asarray(logo(t-p["logo_at"],p["logo_lines"]).convert("RGB"))[...,::-1]
    im=ST.copy(); belt(im,t); sp,q=body(c["look"],(t-c["at"])/(c["end"]-c["at"]-1/30))
    fy=max(q[0][5][1],q[1][5][1])+92; sd=cv2.GaussianBlur(np.clip(cv2.warpAffine(sp[...,3],np.float32([[1,0,0],[0,.10,fy-14-.10*fy]]),(W,H)),0,1),(0,0),13); sd*=np.clip((np.arange(H)-1606)/20,0,1)[:,None]; im*=(1-.55*sd)[...,None]; wl=cv2.GaussianBlur(cv2.resize(sp[...,3],(270,480)),(0,0),14); im*=(1-.16*cv2.resize(wl,(W,H)))[...,None]
    a=sp[...,3:]; lit=1.05+.22*np.clip((q["hip"][0]-np.arange(W))/500,-1,1); im=im*(1-a)+sp[...,:3]*lit[None,:,None]+a*np.float32([5,7,9])
    e=c["end"]-t; b=t-c["at"]
    if e<.1 or (b<.13 and c["at"]): h=int(520*(1-e/.1))+1 if e<.1 else int(420*(1-b/.13))+1; im=cv2.blur(im.astype(np.float32),(1,h|1))
    im=Image.fromarray(np.clip(im+rng.normal(size=(H,W,1)).astype(np.float32)*1.2,0,255)[...,::-1].astype(np.uint8))
    if "text" in c: d=ImageDraw.Draw(im); y=960+int(30*np.exp(-t/.08)); d.text((540,y),c["text"],font=fit(c["text"],"Black",62,900),fill="white",anchor="mm",stroke_width=2,stroke_fill=(30,30,30))
    return np.asarray(im)[...,::-1]
if __name__=="__main__":
    m,out=sys.argv[1:3]
    if m=="board":
        T=[float(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 else [0,.33,.8,1.33,1.8,2.33,3,3.8,4.5,5.2,5.9,6.9,7.6,8.3,9.3,9.8,10.3,10.7]; n=6; I=[cv2.copyMakeBorder(cv2.resize(frame(t),(320,569),interpolation=cv2.INTER_AREA),5,5,5,5,0) for t in T]; I+=[I[0]*0]*(-len(I)%n)
        cv2.imwrite(out,np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,92])
    if m=="part":
        a,b=map(int,sys.argv[3:5]); cv2.setNumThreads(1); e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        for i in range(a,b): e.stdin.write(np.ascontiguousarray(frame(i/30)).tobytes())
        e.stdin.close(); sys.exit(e.wait())
    if m=="render":
        N=int(p["duration"]*30); T=tempfile.mkdtemp(); q=[subprocess.Popen([sys.executable,__file__,"part",f"{T}/{i}.mp4",str(N*i//4),str(N*(i+1)//4)]) for i in range(4)]
        if any([z.wait() for z in q]): sys.exit("рендер не удался")
        open(T+"/l","w").write("".join(f"file {i}.mp4\n" for i in range(4))); subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",T+"/l","-i",sys.argv[3],"-map","0:v","-map","1:a","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-c:v","libx264","-preset","veryfast","-b:v","10M","-maxrate","13M","-bufsize","20M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True); print("видео ->",out)
