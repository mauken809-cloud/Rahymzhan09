import reel
from reel import *
def grade2(im):
    x=im.astype(np.float32)/255; l=(x*np.array([.114,.587,.299],np.float32)).sum(2,keepdims=True)
    x=l+(x-l)*.98; x=np.clip(x,0,1); x=(x*x*(3-2*x))*.28+x*.72
    return np.clip(x*np.array([.97,1.,1.025],np.float32),0,1)*255
# out0,out1,src0,rate,z0,z1,cx,cy,safe,label
V=[(0,.6,34.36,.75,1.3,1.4,.35,.55,0,"Хук: кроссовки"),
(.6,3.0,.45,1,1.17,1.27,.5,.4,1,"Парень говорит, вечерний город"),
(3.0,3.7,19.25,1,1.17,1.2,.5,.4,1,"Куртки"),
(3.7,5.5,20.28,1,1.3,1.38,.45,.35,1,"Куртки, ближе"),
(5.5,7.75,22.6,1,1.17,1.22,.5,.4,1,"Кардиганы"),
(7.75,9.25,27.4,1,1.17,1.2,.5,.4,1,"Двойки"),
(9.25,10.25,29.4,1,1.35,1.45,.4,.5,1,"Двойки, ближе"),
(10.25,10.75,30.8,1,1.17,1.18,.5,.4,1,"Переход к обуви"),
(10.75,13.75,31.85,1,1.25,1.4,.45,.42,1,"Зимние кроссовки"),
(13.75,14.5,36.0,1,1.6,1.7,.72,.75,0,"Фактура куртки"),
(14.5,15.25,38.0,1,1.0,1.05,.5,.4,0,"Ассортимент"),
(15.25,16.75,39.75,.8,1.0,1.03,.55,.4,0,"Вывеска Street King"),
(16.75,20.0,None,1,1,1,0,0,0,"Логотип, адрес, доставка")]
G=1
S=[(.12,.75,[("ИӘ, ДОСТАР!",G)]),(.75,2.05,[("БҮГІН БІЗ",0),("STREET KING-КЕ",G)]),(2.05,3.0,[("ШОУ ЖАСАЙМЫЗ!",G)]),
(3.7,4.5,[("ТИІМДІ БАҒАДА",G)]),(4.5,5.5,[("ЗИМНИЙ",0),("КУРТКАЛАР",G)]),(5.5,7.4,[("МІНЕ,",0),("КАРДИГАНДАР",G)]),
(7.85,9.25,[("ӘДЕМІ САПАДАҒЫ",0)]),(9.25,10.25,[("ДВОЙКАЛАР",G)]),(10.9,11.7,[("МЫҚТЫ-МЫҚТЫ",0)]),(11.7,13.4,[("ЗИМНИЙ",0),("КРОССОВКАЛАР",G)])]
SG=(1-.45*np.exp(-((yy-1290)/210)**2))[...,None]
def sub(im,ls,p):
    e=min(1,p/.12); L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); k=.9+.1*e
    fs=[fit(t,"Montserrat-Black",int(112*k),int(900*k)) for t,_ in ls]; y=1290-sum(f.size*1.1 for f in fs)/2
    for (t,g),f in zip(ls,fs):
        d.text((540,y+5),t,font=f,fill=(0,0,0,int(120*e)),anchor="ma"); d.text((540,y),t,font=f,fill=(GOLD if g else (255,255,255))+(int(255*e),),anchor="ma"); y+=f.size*1.1
    return Image.alpha_composite(im.convert("RGBA"),L).convert("RGB")
def vclip(t): return next(c for c in V if c[0]<=t+1e-6<c[1])
def comp(fr,c,t):
    if c[2] is None: return fin(t-c[0])
    u=(t-c[0])/(c[1]-c[0]); x=grade2(crop(fr,c[4]+(c[5]-c[4])*u,c[6],c[7],c[8])); s=next((k for k in S if k[0]<=t<k[1]),None)
    if s: x=x*SG
    im=Image.fromarray(np.clip(x,0,255)[...,::-1].astype(np.uint8)); return sub(im,s[2],t-s[0]) if s else im
def fin(p):
    a=min(1,p/.4); s=.86+.06*np.exp(-p/.5); M=cv2.getRotationMatrix2D((540,800),0,s); M[1,2]-=110
    x=cv2.warpAffine(LG.astype(np.float32),M,(W,H)); sw=np.exp(-((xx+yy*.35-(p*700-300)-300)/130)**2)[...,None]
    im=Image.fromarray(np.clip(x*a*(1+.7*sw),0,255)[...,::-1].astype(np.uint8)); b=max(0,min(1,(p-.3)/.3))
    if b>0:
        L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
        for t,n,z,y,c in (("Семей, Шәкәрім 1","Montserrat-Black",88,1225,(255,255,255)),("Қазақстан бойынша жеткізу","Montserrat-Bold",54,1350,(225,225,225)),("@street.king.semey","Montserrat-Bold",58,1445,GOLD)): d.text((540,y),t,font=fit(t,n,z,900),fill=c+(int(255*b),),anchor="ma")
        im=Image.alpha_composite(im.convert("RGBA"),L).convert("RGB")
    return im
