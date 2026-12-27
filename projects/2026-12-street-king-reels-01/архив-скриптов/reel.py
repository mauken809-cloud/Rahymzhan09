import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
F="/root/.claude/uploads/da789c26-4bf5-5ba5-a6a8-e186e7125e4d/bae35c16-IMG_8935.mp4"
FD="/home/user/Rahymzhan09/.claude/skills/montazh-pro/fonts/"
W,H=1080,1920
# out_start,out_end,src_start,src_end, zoom0,zoom1, cx,cy (0..1 centre), caption-safe
C=[(0,1.0,34.32,34.80,1.45,1.7,.33,.56,0,"Кроссовки крупно, наезд"),
(1.0,2.25,14.42,15.1,1.0,1.12,.5,.35,1,"Удар бита: образ целиком"),
(2.25,3.25,20.0,21.0,1.17,1.3,.4,.4,1,"Куртки"),
(3.25,3.75,24.2,25.0,1.0,1.1,.5,.5,0,"Кардиган, взмах"),
(3.75,4.5,30.0,30.55,1.25,1.4,.3,.75,0,"Двойки"),
(4.5,5.25,38.0,38.6,1.9,2.1,.3,.62,0,"Полка с обувью"),
(5.25,7.0,15.3,16.8,1.17,1.3,.5,.35,1,"Полный образ, посадка"),
(7.0,9.0,36.0,37.2,1.7,2.0,.72,.8,0,"Фактура куртки"),
(9.0,10.25,22.6,23.9,1.17,1.25,.7,.4,1,"Стойки с одеждой"),
(10.25,11.5,37.7,39.2,1.0,1.12,.5,.4,0,"Худи и обувь"),
(11.5,13.0,39.75,40.75,1.0,1.03,.55,.4,0,"Вывеска Street King"),
(13.0,17.0,None,None,1,1,0,0,0,"Логотип, адрес, доставка")]
T=[(.1,2.25,["СЕМЕЙ,","ПОРА ОБНОВИТЬ","ГАРДЕРОБ!"]),(5.4,8.8,["СОБЕРИ","СВОЙ ОБРАЗ","В ОДНОМ МЕСТЕ"]),(9.2,11.5,["МУЖСКАЯ ОДЕЖДА","ОБУВЬ","НОВАЯ КОЛЛЕКЦИЯ"])]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VG=(1-.42*np.clip((((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.68))**2),0,1))[...,None]
SH=(1-.62*np.clip((yy-1100)/420,0,1))[...,None]
def grade(im):
    x=im.astype(np.float32)/255
    l=x@np.array([.114,.587,.299],np.float32)[...,None] if 0 else (x*np.array([.114,.587,.299],np.float32)).sum(2,keepdims=True)
    x=l+(x-l)*.72
    x=np.clip(x,0,1); x=x*x*(3-2*x)*.55+x*.45; x=x**1.12
    x=x*(np.array([.90,.98,1.05],np.float32)*l+np.array([1.03,.98,.95],np.float32)*(1-l))
    return np.clip(x,0,1)*255
def crop(fr,z,cx,cy,safe):
    h,w=fr.shape[:2]; lim=int(h*.855) if safe else h
    ch=min(h/z,lim); cw=ch*W/H
    x0=np.clip(cx*w-cw/2,0,w-cw); y0=np.clip(cy*h-ch/2,0,lim-ch)
    M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]])
    o=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    b=cv2.GaussianBlur(o,(0,0),2.2); return cv2.addWeighted(o,1.45,b,-.45,0)
def font(n,s): return ImageFont.truetype(FD+n+".ttf",s)
GOLD=(232,184,86)
def fit(t,n,s,mw):
    while font(n,s).getlength(t)>mw: s-=2
    return font(n,s)
def title(im,lines,p):
    a=min(1,p/.18); L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    fs=[fit(t,"Montserrat-Black",120,880) for t in lines]
    y=1190+int((1-a)*50)
    for i,(t,f) in enumerate(zip(lines,fs)):
        d.text((80,y),t,font=f,fill=(GOLD if i==len(lines)-1 else (255,255,255))+(int(255*a),)); y+=int(f.size*1.08)
    return Image.alpha_composite(im.convert("RGBA"),L).convert("RGB")
LG=cv2.imread("logo_black.png")
def final(p):
    a=min(1,p/.7); x=LG.astype(np.float32)
    s=1.12-.12*(1-(1-min(1,p/1.2))**3); M=cv2.getRotationMatrix2D((540,800),0,s*.86); M[1,2]-=110
    x=cv2.warpAffine(x,M,(W,H))
    sx=-300+p*900; sw=np.exp(-((xx+yy*.35-sx-300)/130)**2)[...,None]
    x=np.clip(x*a*(1+.9*sw),0,255)
    im=Image.fromarray(x[...,::-1].astype(np.uint8)); b=max(0,min(1,(p-.7)/.35))
    if b>0:
        L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
        for t,n,s,y,c in (("Семей, Шакарима 1","Montserrat-Black",82,1235,(255,255,255)),("Доставка по Казахстану","Montserrat-Bold",54,1350,(225,225,225)),("@street.king.semey","Montserrat-Bold",58,1450,GOLD)):
            d.text((540,y),t,font=fit(t,n,s,900),fill=c+(int(255*b),),anchor="ma")
        im=Image.alpha_composite(im.convert("RGBA"),L).convert("RGB")
    return im
def src(c,t):
    u=(t-c[0])/(c[1]-c[0]); r=u+.12*np.sin(2*np.pi*u)   # speed ramp: fast-slow-fast
    return c[2]+(c[3]-c[2])*r,u
def clip(t): return next(c for c in C if c[0]<=t<c[1])
def compose(fr,c,u,t):
    if c[2] is None: return final(t-c[0])
    x=grade(crop(fr,c[4]+(c[5]-c[4])*u,c[6],c[7],c[8]))*VG
    tt=next((k for k in T if k[0]<=t<k[1]),None)
    if tt: x=x*SH
    im=Image.fromarray(np.clip(x,0,255)[...,::-1].astype(np.uint8))
    return title(im,tt[2],t-tt[0]) if tt else im
