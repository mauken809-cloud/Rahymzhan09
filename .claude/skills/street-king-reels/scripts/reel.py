#!/usr/bin/env python3
"""reel.py board plan.json ВЫХОД.jpg | reel.py render plan.json ЗВУК.wav ВЫХОД.mp4   (запускать из корня репозитория)"""
import functools,json,os,re,subprocess,sys,tempfile
import cv2,numpy as np
from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); FD=os.path.join(HERE,"../../montazh-pro/fonts/")
W,H=1080,1920; GOLD=(232,184,86); WHITE=(255,255,255); FPS=30
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def shade(y): return (1-.45*np.exp(-((yy-y)/210)**2))[...,None]
@functools.lru_cache
def load_logo(f): return cv2.imread(os.path.join(HERE,"../assets",f)).astype(np.float32)
def font(n,s):
    own=os.path.join(HERE,"../assets/fonts",n+".ttf")  # Yeseva, Lora-It; иначе Montserrat
    return ImageFont.truetype(own if os.path.exists(own) else f"{FD}Montserrat-{n}.ttf",int(s))
def fit(t,n,s,mw):
    while font(n,s).getlength(t)>mw: s-=2
    return font(n,s)
def grade(im):
    x=im.astype(np.float32)/255; l=(x*np.array([.114,.587,.299],np.float32)).sum(2,keepdims=True)
    x=np.clip(l+(x-l)*.98,0,1); x=x*x*(3-2*x)*.28+x*.72
    return np.clip(x*np.array([.97,1.,1.025],np.float32),0,1)*255
def crop(fr,z,cx,cy,lim,sky=False):
    h,w=fr.shape[:2]; lim=int(h*lim); ch=min(h/z,h if sky else lim,w*H/W); cw=ch*W/H
    x0=np.clip(cx*w-cw/2,0,w-cw); y0=lim-ch if sky else np.clip(cy*h-ch/2,0,lim-ch)
    o=cv2.warpAffine(fr,np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(o,1.45,cv2.GaussianBlur(o,(0,0),2.2),-.45,0)
def over(im,draw):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); draw(ImageDraw.Draw(L)); return Image.alpha_composite(im.convert("RGBA"),L).convert("RGB")
def sub(im,lines,p,yc=1290):
    e=min(1,p/.12); k=.9+.1*e
    def dr(d):
        ls=[(t.strip("*"),t.startswith("*")) for t in lines]; fs=[fit(t,"Black",int(112*k),int(900*k)) for t,_ in ls]; y=yc-sum(f.size*1.1 for f in fs)/2
        for (t,g),f in zip(ls,fs):
            d.text((540,y+5),t,font=f,fill=(0,0,0,int(120*e)),anchor="ma"); d.text((540,y),t,font=f,fill=(GOLD if g else WHITE)+(int(255*e),),anchor="ma"); y+=f.size*1.1
    return over(im,dr)
def logo(p,lines,file="logo_black.png"):
    LG=load_logo(file); a=min(1,p/.4); M=cv2.getRotationMatrix2D((540,800),0,.84+.06*np.exp(-p/.5)+.022*p); M[1,2]-=110
    x=cv2.warpAffine(LG,M,(W,H)); sw=np.exp(-((xx+yy*.35-(p%2)*1100+100)/130)**2)[...,None]
    im=Image.fromarray(np.clip(x*a*(1+.7*sw),0,255)[...,::-1].astype(np.uint8)); b=max(0,min(1,(p-.3)/.3))
    st=(("Black",88,1225,WHITE),("Bold",54,1350,(225,225,225)),("Bold",58,1445,GOLD))
    def dr(d):
        for t,(n,z,y,c) in zip(lines,st): d.text((540,y),t,font=fit(t,n,z,900),fill=c+(int(255*b),),anchor="ma")
    return over(im,dr)
@functools.lru_cache
def titles_layer(js):
    """Постоянные надписи на весь ролик: [{"text","y","size","font","color"}], эмодзи цветные."""
    L=Image.new("RGBA",(W,H),(0,0,0,0)); em=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
    for k in json.loads(js):
        m=re.match(r"(.*?)\s*([\U0001F000-\U0001FFFF\u2600-\u27BF]*)$",k["text"]); t,e=m[1],m[2]; f=fit(t,k.get("font","ExtraBold"),k["size"],900); z=int(f.size*1.02)
        w=f.getlength(t)+len(e)*(z+22); x=(W-w)/2; ImageDraw.Draw(L).text((x,k["y"]),t,font=f,fill=tuple(k.get("color",WHITE))+(255,),anchor="ls"); x+=f.getlength(t)+22
        for c in e:
            png=os.path.join(HERE,"../assets/emoji",f"{ord(c):x}.png")  # айфоновские; нет файла -> Noto
            if os.path.exists(png): L.alpha_composite(Image.open(png).convert("RGBA").resize((z,z),Image.LANCZOS),(int(x),int(k["y"]-z*.84))); x+=z+12; continue
            q=Image.new("RGBA",(136,128),(0,0,0,0)); ImageDraw.Draw(q).text((0,0),c,font=em,embedded_color=True); q=q.crop(q.getbbox()).resize((z,z),Image.LANCZOS); L.alpha_composite(q,(int(x),int(k["y"]-z*.86))); x+=z+12
    a=L.getchannel("A"); sh=Image.new("RGBA",(W,H),(0,0,0,0)); B=ImageFilter.GaussianBlur
    sh.putalpha(ImageChops.lighter(a.filter(B(4)).point(lambda v:min(255,int(v*1.15))),a.filter(B(14)).point(lambda v:min(255,int(v*1.5)))))
    return Image.alpha_composite(sh,L)
def titled(p,im): return Image.alpha_composite(im.convert("RGBA"),titles_layer(json.dumps(p["titles"]))).convert("RGB") if p.get("titles") else im
def at(p,t): return next((c for c in p["clips"] if c["at"]<=t+1e-6<c["end"]),p["clips"][-1])
def comp(p,fr,c,t):
    if c.get("logo"): return logo(t-c["at"],p["logo_lines"],p.get("logo_file","logo_black.png"))
    u=(t-c["at"])/(c["end"]-c["at"]); z0,z1=c.get("zoom",[1,1.05]); cx,cy=c.get("center",[.5,.4]); ex,ey=c.get("center_to",[cx,cy]); cx+=(ex-cx)*u; cy+=(ey-cy)*u
    x=grade(crop(fr,z0+(z1-z0)*u,cx,cy,c.get("keep_top",1),c.get("sky",False))); s=next((k for k in p["subs"] if k["at"]<=t<k["end"]),None)
    if s: x=x*shade(s.get('y',1290))
    im=Image.fromarray(np.clip(x,0,255)[...,::-1].astype(np.uint8)); return titled(p,sub(im,s["lines"],t-s["at"],s.get("y",1290)) if s else im)
def cfr(path):
    """Телефонное видео идёт с плавающей частотой: приводим к ровным 60 к/с, иначе движение дёргается."""
    out=os.path.join(".montazh/cfr",os.path.splitext(os.path.basename(path))[0]+f"-{os.path.getsize(path)}.mp4")
    if not os.path.exists(out):
        os.makedirs(".montazh/cfr",exist_ok=True); tmp=f"{out}.{os.getpid()}.mp4"
        subprocess.run(["ffmpeg","-v","error","-y","-i",path,"-an","-vf","fps=60","-c:v","libx264","-preset","veryfast","-crf","12","-g","30","-pix_fmt","yuv420p",tmp],check=True); os.replace(tmp,out)
    return out
class Src:
    def __init__(s): s.f=None
    def get(s,path,sec):
        if path!=s.f:
            s.cap=cv2.VideoCapture(cfr(path)); assert s.cap.isOpened(),"нет файла: "+path; s.f=path; s.fps=s.cap.get(5); s.pos=None; s.fr=None
        j=round(sec*s.fps)
        if s.pos is None or j<s.pos or j-s.pos>40: s.cap.set(cv2.CAP_PROP_POS_FRAMES,j); s.pos=j-1
        while s.pos<j:
            ok,f=s.cap.read(); s.fr=f if ok else s.fr; s.pos+=1
        return s.fr
def frame(p,src,t):
    c=at(p,t); fr=None if c.get("logo") else src.get(c.get("file",p["source"]),c["from"]+(t-c["at"])*c.get("rate",1)); return comp(p,fr,c,t)
def board(p,out):
    src=Src(); cw,ch,P,TH,C=300,533,20,84,5; V=p["clips"]; R=-(-len(V)//C)
    B=Image.new("RGB",(C*(cw+P)+P,R*(ch+TH+P)+100),(12,12,12)); d=ImageDraw.Draw(B); d.text((P,26),p["title"],font=fit(p["title"],"Black",40,C*(cw+P)-P),fill=GOLD)
    for i,c in enumerate(V):
        t=c["at"]+(c["end"]-c["at"])*.72; x=P+i%C*(cw+P); y=100+i//C*(ch+TH+P); B.paste(frame(p,src,t).resize((cw,ch),Image.LANCZOS),(x,y))
        d.text((x,y+ch+6),f"{i+1}.  {c['at']:g}–{c['end']:g} с",font=font("Bold",24),fill=GOLD); d.text((x,y+ch+38),c["label"],font=fit(c["label"],"Medium",24,cw),fill=(235,235,235))
    B.save(out,quality=90); print("раскадровка ->",out)
def part(p,a,b,out):
    cv2.setNumThreads(1); src=Src()
    f=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","fast","-crf","14","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    for i in range(a,b): f.stdin.write(np.asarray(frame(p,src,i/FPS)).tobytes())
    f.stdin.close(); sys.exit(f.wait())
def render(plan,p,snd,out):  # snd "-" = без звуковой дорожки
    n=round(p["duration"]*FPS); k=min(4,os.cpu_count() or 1); T=tempfile.mkdtemp(); E=[n*i//k for i in range(k+1)]
    [cfr(x) for x in {c.get("file",p["source"]) for c in p["clips"] if not c.get("logo")}]
    ps=[subprocess.Popen([sys.executable,__file__,"part",plan,str(E[i]),str(E[i+1]),f"{T}/{i}.mp4"]) for i in range(k)]
    if any([q.wait() for q in ps]): sys.exit("рендер не удался")
    open(T+"/l.txt","w").write("".join(f"file {i}.mp4\n" for i in range(k)))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",T+"/l.txt",*(["-an"] if snd=="-" else ["-i",snd,"-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-c:a","aac","-b:a","256k"]),"-c:v","libx264","-preset","medium","-crf","18","-maxrate","14M","-bufsize","28M","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-t",str(p["duration"]),"-movflags","+faststart",out],check=True); print("видео ->",out)
if __name__=="__main__":
    m,plan=sys.argv[1:3]; p=json.load(open(plan,encoding="utf-8"))
    if m=="board": board(p,sys.argv[3])
    elif m=="render": render(plan,p,*sys.argv[3:5])
    elif m=="part": part(p,int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
