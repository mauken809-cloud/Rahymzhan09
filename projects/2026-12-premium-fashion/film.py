"""Монтаж. film.py still W ВЫХОД.jpg t1,t2,..  |  film.py board ВЫХОД.jpg  |  film.py render W ЗВУК.wav ВЫХОД.mp4 [черновик]
SRC=папка с исходниками street-king-01.mp4 и korobka.mp4 (переменная окружения). Только реальные съёмки."""
import cv2,numpy as np,sys,os,subprocess,tempfile
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); SRC=os.environ["SRC"]; FPS=24; DUR=24.0; END=16.0; FIN=20.5
LOGO=os.path.join(D,"../../.claude/skills/street-king-reels/assets/logo_black.png")
# начало, конец, исходник, секунда, зум от/до, центр от/до, описание, скорость
S,B,M,N="street-king-01.mp4","podarok-korobka.mp4","magazin-obzor.mov","vyveska-novaya.jpg"
E=[(0,2,N,0,1.0,1.14,(.487,.485),(.487,.485),"Новая вывеска загорается",0),
(2,3.5,M,.1,1.26,1.32,(.50,.36),(.46,.38),"Стена с обувью",1),
(3.5,5,S,34.22,1.9,1.95,(.38,.445),(.27,.42),"Кроссовки крупно",.5),
(5,6.5,S,35.7,2.35,2.1,(.80,.78),(.79,.74),"Чёрная куртка, фактура",.85),
(6.5,8.5,M,7.5,1.26,1.32,(.50,.40),(.50,.40),"Худи и толстовки",1),
(8.5,10,S,38.15,2.1,1.95,(.33,.36),(.35,.36),"Графитовое худи",.75),
(10,12,B,30.6,2.0,1.85,(.47,.57),(.46,.56),"Кардиган на молнии",.9),
(12,13.5,B,1.0,2.0,1.87,(.53,.50),(.50,.50),"Фирменная коробка",.85),
(13.5,16,S,12.93,1.36,1.46,(.56,.44),(.62,.42),"Дверь магазина, входим",.43),
(16,20.5,None,0,1,1,(.5,.5),(.5,.5),"Адрес и часы",1),(20.5,24,None,0,1,1,(.5,.5),(.5,.5),"Финальная фраза",1)]
SWEEP=(5,10)                             # переход полосой золотого света
EXP={1:.95,2:.95,3:1.0,4:.92,5:1.12,6:.95,7:1.12,8:1.02}
TITLES=[(2.15,4.9,"КРОССОВКИ",0),(5.35,6.5,"КУРТКИ",0),(6.75,9.9,"ХУДИ",0),(10.35,11.95,"КАРДИГАНЫ",0)]
GX=.93     # где открывается дверь
W=H=K=None
def setw(w):
    global W,H,K,YY,XX,VG
    W=w; H=w*16//9; K=w/1080; YY,XX=np.mgrid[0:H,0:W].astype(np.float32); YY/=H; XX/=W
    VG=(1-.55*np.clip(((XX-.5)**2*1.7+(YY-.5)**2*1.5)*1.6,0,1))[...,None]
ease=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1)); out3=lambda x:1-(1-np.clip(x,0,1))**3
_rc={}
def real(k,s):
    c,pos,fr=_rc.get(k,(None,-9,None))
    if c is None: c=cv2.VideoCapture(os.path.join(SRC,k[0]))
    ms=s*1000
    if ms<pos or ms-pos>1500: c.set(cv2.CAP_PROP_POS_MSEC,max(0,ms-300)); pos=-9; fr=None
    while pos<ms or fr is None:
        r,f=c.read()
        if not r: break
        fr=f; pos=c.get(cv2.CAP_PROP_POS_MSEC)
    _rc[k]=(c,pos,fr); return fr
@lru_cache(1)
def photo(): return cv2.imread(os.path.join(SRC,N)).astype(np.float32)/255
def sign(i,t):
    """Фото вывески: стена уходит в темноту, золотая подсветка букв загорается"""
    a,b,_,_,z0,z1,(cx,cy),_,_,_=E[i]; p=t-a; z=z0+(z1-z0)*ease(p/(b-a+.3)); im=photo(); h,w=im.shape[:2]; cw=1190/z; f=W/cw
    x=cv2.warpAffine(im,np.float32([[f,0,W/2-cx*w*f],[0,f,H*.46-cy*h*f]]),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
    l=(x*np.float32([.114,.587,.299])).sum(2,keepdims=True); g=ease((x[...,2:3]-x[...,0:1]-.05)/.45)
    on=ease((p-.35)/.9)*(1-.35*np.exp(-((p-.62)/.05)**2)); d=np.exp(-((XX-.5)**2/.30+(YY-.47)**2/.055))[...,None]
    wall=np.clip(l,0,1)**2.1*(.05+.50*d*(.35+.65*on)); warm=np.float32([.72,.93,1.05])
    return (wall*(1+(warm-1)*on*d)*(1-g)+x*np.float32([.85,.95,1.05])*g*(.10+.95*on))*ease((p+.05)/.5)
def shot(i,t):
    a,b,k,o,z0,z1,c0,c1,_,rate=E[i]
    if k is None: return None
    if k==N: return sign(i,t)
    im=real((k,i),max(0,o+(t-a)*rate)); u=np.clip((t-a)/(b-a),-.15,1.15); z=z0+(z1-z0)*u; cx,cy=[c0[n]+(c1[n]-c0[n])*u for n in(0,1)]
    h,w=im.shape[:2]; lim=h*(.855 if k==S else 1); cw=min(w,h*9/16)/z; ch=cw*16/9; x0=np.clip(cx*w-cw/2,0,w-cw); y0=np.clip(cy*h-ch/2,0,lim-ch)
    x=cv2.warpAffine(im,np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=1)
    x=cv2.addWeighted(x,1.45,cv2.GaussianBlur(x,(0,0),2.2*K),-.45,0); return grade(x.astype(np.float32)/255,i)
def grade(x,i):
    """Общая плёночная коррекция: светлое уходит в графит, цвет вещей, кожи и золота настоящий. Без масок по краям."""
    x=np.clip(x,0,1); l=(x*np.float32([.114,.587,.299])).sum(2,keepdims=True); mx=x.max(2,keepdims=True); sat=(mx-x.min(2,keepdims=True))/(mx+.05)
    k=.55+.42*ease((sat-.12)/.25)                                    # почти серое делаем чисто серым
    if E[i][2]==B: k=.25+.6*ease((x[...,0:1]-x[...,2:3]+.02)/.08)+.5*ease((sat-.40)/.12)*(x[...,2:3]>x[...,0:1])    # бежевый диван в графит
    x=l+(x-l)*np.clip(k,0,1); g=EXP.get(i,.74); y=np.clip(x,0,1)**1.42*g; x=y*(1-.12*y)+.0
    x=x*np.float32([.86,.97,1.05] if i==7 else [.96,.985,1.03]); return x*VG
def bloom(x):
    s=cv2.resize(np.clip(x-.55,0,1),(W//4,H//4),interpolation=3); g=cv2.GaussianBlur(s,(0,0),16*K); return x+cv2.resize(g,(W,H))*np.float32([.28,.42,.58])
GR=[(np.random.default_rng(i).normal(size=(640,360))).astype(np.float32) for i in range(7)]
def grain(x,n): g=cv2.resize(GR[n%7][:,::(1 if n%2 else -1)],(W,H),interpolation=2)[...,None]; return x+g*.013*(1-.5*x)
# ---------- типографика
def font(n,s):
    f=ImageFont.truetype(f"{D}/fonts/{dict(B='BodoniModa',J='Jost',C='Cormorant-SemiBold')[n[0]]}.ttf",max(4,int(round(s*K))))
    if n[0]=='C': return f
    ax=f.get_variation_axes(); wt=int(n[1:]); f.set_variation_by_axes([wt] if len(ax)==1 else [28,wt]); return f
@lru_cache(None)
def glyph(c,n,s):
    f=font(n,s); a,d=f.getmetrics(); im=Image.new("L",(int(f.getlength(c)+s*K*.5)+2,a+d),0); ImageDraw.Draw(im).text((s*K*.2,0),c,font=f,fill=255); return np.asarray(im,np.float32)/255,f.getlength(c),a
GA,GB,GC=np.float32([.40,.68,.90]),np.float32([.72,.92,1.0]),np.float32([.22,.46,.70])
def paint(x,M,gold,t,a=1):
    if gold:
        q=np.clip(.5+.5*np.sin(XX*3.2-YY*9+t*.9),0,1)[...,None]; col=GC*(1-q)+GA*q; sh=np.exp(-((XX*1.0+YY*.35-(.1+t*.42)%2.2)/.07)**2)[...,None]; col=col*(1-.7*sh)+GB*.7*sh
    else: col=np.float32([.90,.94,.96])
    M=M[...,None]*a; return x*(1-M)+col*M
def text(x,s,n,size,y,track,p,q=0,gold=0,t=0,dur=.75,st=.05,rise=.75,x0=None):
    """Буквы выходят из-под невидимой линии по одной; p — секунд с начала, q — уход 0..1"""
    if p<=0: return x
    G=[glyph(c,n,size) for c in s]; tr=track*size*K; w=sum(g[1] for g in G)+tr*(len(s)-1); X=(W-w)/2 if x0 is None else x0*K; M=np.zeros((H,W),np.float32); base=y*K
    for i,(m,ad,asc) in enumerate(G):
        e=out3((p-i*st)/dur); a=ease((p-i*st)/(dur*.7))
        if a>0:
            h,wg=m.shape; dy=(1-e)*size*K*rise*.5; T=np.float32([[1,0,X-size*K*.2],[0,1,base-asc+dy]]); g=cv2.warpAffine(m,T,(W,H))
            if rise>.5: g[int(base+size*K*.32):]=0
            M=np.maximum(M,g*a)
        X+=ad+tr
    if q>0: M=cv2.GaussianBlur(M,(0,0),.1+9*q*K)*(1-ease(q))
    return paint(x,np.clip(M,0,1),gold,t)
def rule(x,y,w,p,t,q=0):
    e=out3(p/.9)*w*K/2
    if e<1: return x
    m=np.clip((e-np.abs(XX*W-W/2))/(60*K),0,1)*(np.abs(YY*H-y*K)<max(.8,1.0*K)); return paint(x,m.astype(np.float32),1,t,(1-ease(q)))
def icon(kind,x,cx,cy,p,t,q=0):
    if p<=0: return x
    S=4; r=int(34*K*S); im=Image.new("L",(2*r,2*r)); d=ImageDraw.Draw(im); u=K*S; w=max(1,int(2.2*u)); c=r
    if kind=="pin":
        R=13*u; cyy=c-6*u; a=np.radians(np.linspace(150,390,60)); pts=[(c+R*np.cos(v),cyy+R*np.sin(v)) for v in a]; pts+=[(c,c+23*u),pts[0]]; d.line(pts,fill=255,width=w,joint="curve"); d.ellipse([c-4.5*u,cyy-4.5*u,c+4.5*u,cyy+4.5*u],outline=255,width=w)
    else:
        R=18*u; d.ellipse([c-R,c-R,c+R,c+R],outline=255,width=w)
        for ang,L in((-90,12),(-150,8.5)): v=np.radians(ang); d.line([(c,c),(c+L*u*np.cos(v),c+L*u*np.sin(v))],fill=255,width=w)   # 10:00
    m=np.asarray(im.resize((2*r//S,2*r//S),Image.LANCZOS),np.float32)/255; h=m.shape[0]; M=cv2.warpAffine(m,np.float32([[1,0,cx*K-h/2],[0,1,cy*K-h/2]]),(W,H)); return paint(x,M,1,t,ease(p/.7)*(1-ease(q)))
@lru_cache(1)
def logo(): return cv2.imread(LOGO).astype(np.float32)/255
RG=np.random.default_rng(4); DU=RG.random((46,5))
def dust(x,t,a):
    o=np.zeros((H//2,W//2),np.float32)
    for u,v,s,f,g in DU:
        X=(u+.02*np.sin(t*.5+f*6)+.01*t*(f-.5))%1; Y=(v-t*(.008+.02*s))%1; cv2.circle(o,(int(X*W/2*16),int(Y*H/2*16)),int((.5+1.5*s)*K*16),float((.15+.6*g)*(.6+.4*np.sin(t*1.3+f*9))),-1,cv2.LINE_AA,4)
    o=cv2.GaussianBlur(o,(0,0),1.1*K+.3); return x+cv2.resize(o,(W,H))[...,None]*np.float32([.35,.62,.85])*a*.55
@lru_cache(1)
def last(): return frame(END-1e-3,0).astype(np.float32)/255
def endcard(t):
    p=t-END; x=np.zeros((H,W,3),np.float32); q=np.clip((t-(FIN-.55))/.55,0,1); f=t-FIN
    gl=np.exp(-((XX-.5)**2/.10+(YY-.36)**2/.05))[...,None]; x+=gl*np.float32([.012,.022,.034])*ease(p/1.5)
    if p<.75: k=1-ease(p/.75); x=x*(1-k)+cv2.GaussianBlur(last(),(0,0),(2+60*p)*K)*np.float32([k**2.1,k**1.5,k])      # свет плавно гаснет
    x=dust(x,t,ease(p/1.5))
    if q<1:
        s=(.60+.03*out3(p/2)+.006*p)*K; L=logo(); im=cv2.warpAffine(L,np.float32([[s,0,W/2-545*s],[0,s,600*K-810*s]]),(W,H),flags=cv2.INTER_AREA if K<.8 else cv2.INTER_CUBIC)
        im=np.clip(im-.045,0,1)*1.05; sh=np.exp(-((XX+YY*.6-(p-.5)*.75)/.10)**2)[...,None]; rv=np.clip((ease(p/1.3)*1.5-YY/.55)/.5+.0,0,1)[...,None]; x+=im*(1+1.1*sh)*rv*(1-ease(q))
        x=text(x,"STREET.KING.SEMEY","J500",62,1122,.13,p-.75,q,0,t,.8,.03)
        x=rule(x,1190,560,p-1.25,t,q)
        for kind,s2,y,dl in(("pin","Шакарима, 1",1290,1.45),("clock","Режим работы: 10:00–19:00",1384,1.7)):
            fz=50; wd=sum(glyph(c,"J400",fz)[1] for c in s2)/K+.03*fz*(len(s2)-1); tot=wd+66; X0=540-tot/2; x=icon(kind,x,X0+18,y-15,p-dl,t,q); x=text(x,s2,"J400",fz,y,.03,p-dl-.05,q,0,t,.8,.012,.4,X0+66)
    if f>0:
        z=0
        x=text(x,"WE ARE","B500",150,800,.05,f-.05,0,0,t,1.0,.04); x=text(x,"WAITING","B500",150,966,.05,f-.3,0,0,t,1.0,.04); x=text(x,"FOR YOU.","B500",150,1132,.05,f-.6,0,1,t,1.0,.04)
        x=rule(x,1222,300,f-1.0,t); x=text(x,"STREET.KING.SEMEY","J500",32,1290,.28,f-1.1,0,1,t,.9,.015,.4)
    return x*(1-ease((t-(DUR-.45))/.4))
def frame(t,n=0):
    i=next(j for j,e in enumerate(E) if e[0]<=t<e[1] or j==len(E)-1)
    if t>=END: x=endcard(t)
    else:
        x=shot(i,t); a,b=E[i][:2]; d=.17                              # наплыв ±4 кадра
        nb=i+1 if b-t<d and i<8 else i-1 if t-a<d and i>0 else None
        if nb is not None:
            c=max(a,E[nb][0]); sw=any(abs(c-s)<.01 for s in SWEEP); u=(t-c+(.0)); y=shot(nb,t); A,Bb=(y,x) if nb<i else (x,y)
            if not sw: m=ease((u+d)/(2*d)); x=A*(1-m)+Bb*m
        for s in SWEEP:                                              # вертикальная полоса света проводит следующий кадр
            u=(t-s+.42)/.84
            if 0<u<1:
                k=next(j for j,e in enumerate(E) if abs(e[0]-s)<.01); A=shot(k-1,t); Bb=shot(k,t); pos=-.15+1.3*ease(u); m=np.clip((pos-XX)/.10+.5,0,1)[...,None]; m=ease(m); x=A*(1-m)+Bb*m
                g=np.exp(-((XX-pos)/.006)**2)*.9+np.exp(-((XX-pos)/.07)**2)*.22; x=x+g[...,None]*np.float32([.42,.72,.96])*(np.sin(np.pi*u)**.5)
        if t<.9: x=x*ease(t/.9)
        for a0,b0,s,gold in TITLES:
            if a0<t<b0:
                sc=np.exp(-((YY-.76)/.075)**2)[...,None]*.45*ease((t-a0)/.5)*ease((b0-t)/.5); x=x*(1-sc); p=t-a0
                x=text(x,s,"C",132 if len(s)<7 else 112,1500,.14+.015*p,p,np.clip((t-b0+.45)/.45,0,1),gold,t,.7,.03)
        if t>END-.7: u=ease((t-END+.7)/.7); gl=np.exp(-((XX-GX)**2/(.012+.5*u)+(YY-.40)**2/(.06+.6*u)))[...,None]; x=x*(1-.45*u)+gl*np.float32([.50,.68,.92])*(u**1.5)*.95
    return (np.clip(grain(bloom(x),n),0,1)*255).astype(np.uint8)
def board(o):
    setw(540); cw,ch,G,TT=310,551,18,74; R=2; C=6; B=Image.new("RGB",(C*(cw+G)+G,R*(ch+TT)+110+G),(10,10,11)); d=ImageDraw.Draw(B); global K; k0=K; K=1
    F1,F2,F3=font("J500",40),font("J500",23),font("J400",22); K=k0; d.text((G,28),"STREET.KING.SEMEY · Premium Men's Fashion · раскадровка 3, новая вывеска и магазин, 24 секунды",font=F1,fill=(222,178,106))
    for i,e in enumerate(E):
        t=e[0]+(e[1]-e[0])*(.62 if i<9 else .8); X=G+i%C*(cw+G); Y=110+i//C*(ch+TT); B.paste(Image.fromarray(frame(t,i)[...,::-1]).resize((cw,ch),Image.LANCZOS),(X,Y)); d.text((X,Y+ch+6),f"{i+1} · {e[0]:.1f}–{e[1]:.1f} с".replace(".",","),font=F2,fill=(222,178,106)); d.text((X,Y+ch+34),e[8],font=F3,fill=(225,225,225))
    B.save(o,quality=92)
if __name__=="__main__":
    m=sys.argv[1]
    if m=="board": board(sys.argv[2])
    elif m=="still":
        setw(int(sys.argv[2])); cv2.imwrite(sys.argv[3],np.hstack([frame(float(t),i) for i,t in enumerate(sys.argv[4].split(","))]),[1,92])
    elif m=="part":
        cv2.setNumThreads(1); setw(int(sys.argv[2])); a,b=int(sys.argv[3]),int(sys.argv[4]); f=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","fast","-crf","12","-pix_fmt","yuv420p",sys.argv[5]],stdin=subprocess.PIPE)
        for n in range(a,b): f.stdin.write(frame(n/FPS,n).tobytes())
        f.stdin.close(); sys.exit(f.wait())
    else:
        w,snd,o=sys.argv[2:5]; n=round(DUR*FPS); k=4; T=tempfile.mkdtemp(); Q=[n*i//k for i in range(k+1)]
        ps=[subprocess.Popen([sys.executable,__file__,"part",w,str(Q[i]),str(Q[i+1]),f"{T}/{i}.mp4"]) for i in range(k)]
        if any([p.wait() for p in ps]): sys.exit("рендер не удался")
        open(T+"/l","w").write("".join(f"file {i}.mp4\n" for i in range(k)))
        crf="23" if int(w)<1080 else "17"
        subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",T+"/l","-i",snd,"-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-c:v","libx264","-preset","slow","-crf",crf,"-maxrate","16M","-bufsize","32M","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",o],check=True)
