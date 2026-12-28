"""Сборка: python3 sobrat.py ПАПКА ЗВУК.wav ВЫХОД.mp4 [кадр ...] — 1080x1920, 24 к/с, субтитры, финал."""
import sys,json,os,subprocess,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
K,snd,out=sys.argv[1:4]; only=sys.argv[4:]; H=os.path.dirname(os.path.abspath(__file__)); SK=H+"/../../.claude/skills/"
F=lambda s:ImageFont.truetype(SK+"montazh-pro/fonts/Montserrat-Black.ttf",s); W,HH,FPS=1080,1920,24
LOGO=Image.open(SK+"street-king-reels/assets/logo_black.png").convert("RGB").resize((W,HH))
P=json.load(open(H+"/plan.json")); ACC={"нан","ақша","тек","күртешені","стиль","маған","қайда?!","street.king!","street.king"}
def chunks(s):
    w=s["text"].split(); g=[];c=[]
    for x in w:
        c.append(x)
        if len(c)==3 or x[-1] in ".!?,": g.append(c);c=[]
    if c: g.append(c)
    n=sum(len("".join(x))+2 for x in g); t=s["v0"]; r=[]
    for x in g:
        d=(s["v1"]-s["v0"])*(len("".join(x))+2)/n; r.append((t,t+d,x)); t+=d
    return r
def label(words,size=88):
    f=F(size); im=Image.new("RGBA",(W,260)); d=ImageDraw.Draw(im); T=[x.strip(",.").upper() for x in words]
    sp=d.textlength(" ",font=f); tw=sum(d.textlength(x,font=f) for x in T)+sp*(len(T)-1)
    if tw>W-150: return label(words,size-6)
    x=(W-tw)/2
    for a,b in zip(words,T):
        c="#FFD60A" if a.lower().strip(",.!") in ACC or a.lower() in ACC else "white"
        d.text((x,130),b,font=f,fill=c,stroke_width=9,stroke_fill="black",anchor="lm"); x+=d.textlength(b,font=f)+sp
    return im
def small(t,y,size,col="white"):
    im=Image.new("RGBA",(W,HH)); ImageDraw.Draw(im).text((W/2,y),t,font=F(size),fill=col,stroke_width=5,stroke_fill="black",anchor="mm"); return im
SHOP=small("STREET.KING",200,110,"#E8B04B"); END=[small("Шәкәрім 1, Семей",1480,62),small("@street.king.semey",1575,54,"#E8B04B")]
def frames(k):
    w,h=map(int,subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",f"{K}/{k}.mp4"],text=True).strip().split(",")[:2])
    b=subprocess.check_output(["ffmpeg","-v","error","-i",f"{K}/{k}.mp4","-f","rawvideo","-pix_fmt","rgb24","-"]); v=np.frombuffer(b,np.uint8).reshape(-1,h,w,3)
    # модель завышает контраст и насыщенность после первого кадра: возвращаем цвет исходного кадра на 75 %, первые 4 кадра (скачок) убираем
    r=v[0].reshape(-1,3).astype(np.float32); m=v[8::8,::4,::4].reshape(-1,3).astype(np.float32)
    qs=np.linspace(0,100,33); lut=np.stack([np.interp(np.arange(256),np.maximum.accumulate(np.percentile(m[:,c],qs))+np.arange(33)*1e-3,np.percentile(r[:,c],qs)) for c in range(3)],1)
    lut=(.75*lut+.25*np.arange(256)[:,None]).clip(0,255).astype(np.uint8)
    return np.stack([lut[:,c][v[4:,...,c]] for c in range(3)],-1)
P=[s for s in P if not only or s["k"] in only]; T0=P[0]["t0"]; dur=P[-1]["t0"]+P[-1]["d"]-T0
e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{HH}","-r",str(FPS),"-i","-","-ss",str(T0),"-t",str(dur),"-i",snd,"-c:v","libx264","-preset","fast","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-af","loudnorm=I=-15:TP=-1.5","-ar","44100","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
for s in P:
    fr=None if s["k"]=="F" else frames(s["k"]); n=round((s["t0"]+s["d"])*FPS)-round(s["t0"]*FPS); ch=[(a,b,label(x)) for a,b,x in chunks(s)] if s["text"] and s["k"]!="F" else []
    for i in range(n):
        u=i/FPS; t=s["t0"]+u
        if fr is None:
            z=1+.03*u/3; a=min(1,u/.35); im=LOGO.resize((int(W*z),int(HH*z)),Image.BICUBIC); x=(im.width-W)//2;y=(im.height-HH)//2
            im=im.crop((x,y,x+W,y+HH)).point(lambda p:int(p*a))
            for j,l in enumerate(END):
                if u>.5+.25*j: im.paste(l,(0,0),l)
        else:
            im=Image.fromarray(fr[min(i,len(fr)-1)])
            z=1.0+(.10*math.exp(-u*9) if s["k"] in "457" else 0)+(.05*u if s["k"]=="4" else 0)
            w,h=im.width/z,im.height/z; x,y=(im.width-w)/2,(im.height-h)/2
            im=im.resize((W,HH),Image.LANCZOS,box=(x,y,x+w,y+h))
            if s["k"]=="4": im.paste(SHOP,(0,0),SHOP)
            for a,b,l in ch:
                if a<=t<b:
                    q=min(1,(t-a)/.1); q=.75+.25*q; l2=l.resize((int(W*q),int(260*q)),Image.BICUBIC); im.paste(l2,((W-l2.width)//2,(1110 if s["k"]=="8" else 1330)+(260-l2.height)//2),l2)
        e.stdin.write(im.tobytes())
e.stdin.close(); sys.exit(e.wait())
