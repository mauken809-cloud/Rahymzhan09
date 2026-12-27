import cv2,numpy as np
def toon(f):
    """Комикс: сглаженные плоскости цвета, мягкая ступенчатая светотень, чернильный контур."""
    s=f
    for _ in range(4): s=cv2.bilateralFilter(s,7,28,5)
    lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype(np.float32); L=lab[...,0]
    q=255/9; b=np.floor(L/q); r=L/q-b; L2=(b+1/(1+np.exp(-(r-.5)*11)))*q
    L2=np.clip((L*.25+L2*.75)*1.08+6,0,255); lab[...,0]=L2; lab[...,1:]=np.clip((lab[...,1:]-128)*1.45+128,0,255)
    c=cv2.cvtColor(lab.astype(np.uint8),cv2.COLOR_LAB2BGR).astype(np.float32)
    g=cv2.cvtColor(cv2.bilateralFilter(f,7,22,4),cv2.COLOR_BGR2GRAY).astype(np.float32)
    d=cv2.GaussianBlur(g,(0,0),1.1)-.985*cv2.GaussianBlur(g,(0,0),2.4)
    e=np.clip(1+np.tanh((d-g*.0+.2)*.55),0,1); e=np.where(d>-.2,1,e)
    return np.clip(c*(.12+.88*cv2.GaussianBlur(e.astype(np.float32),(0,0),.6)[...,None]),0,255).astype(np.uint8)
"""komiks.py board plan.json ВЫХОД.jpg | komiks.py render plan.json ВЫХОД.mp4 [ДО_СЕКУНДЫ]
Видео → комикс: рисованная картинка, панели вместо вшитых субтитров, счётчик, финал с логотипом. Звук исходника сохраняется."""
import json,os,subprocess,sys,tempfile
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from reel import font,fit,logo,cfr,W,H,GOLD
INK=(14,14,14)
def green(f):   # подсветка слова во вшитых субтитрах
    r=f[960:1095].astype(int); return int(((r[...,1]>200)&(r[...,0]<90)&(r[...,2]>120)&(r[...,1]-r[...,2]>25)).sum())
def scan(p):
    c=cv2.VideoCapture(p["source"]); a=[]
    while True:
        ok,f=c.read()
        if not ok: break
        a.append(green(f)>60)
    a=np.array(a); return np.convolve(a,np.ones(9),"same")>0
def panel(d,box,fill,w=8):
    x0,y0,x1,y1=box; d.rectangle((x0+12,y0+12,x1+12,y1+12),fill=INK); d.rectangle(box,fill=fill,outline=INK,width=w)
def wrap(t):
    s=t.split(); 
    if len(t)<=17: return [t]
    k=min(range(1,len(s)),key=lambda i:abs(len(" ".join(s[:i]))-len(" ".join(s[i:])))); return [" ".join(s[:k])," ".join(s[k:])]
def comp(p,f,t,on):
    x=cv2.resize(toon(f),(W,H),interpolation=cv2.INTER_CUBIC); im=Image.fromarray(x[...,::-1]); d=ImageDraw.Draw(im)
    panel(d,(130,240,950,452),(255,255,255))
    for i,l in enumerate(p["title"]): d.text((540,258+i*90),l,font=fit(l,"Black",82,770),fill=INK,anchor="ma")
    n=sum(t+1e-6>=c for c in p["counts"]); q=t-p["counts"][n-1]; k=1+.35*max(0,1-q/.18); F=font("Black",56*k); s=p["badge"]+str(n); w=F.getlength(s)/2+34; h=48*k
    panel(d,(540-w,170-h,540+w,170+h),GOLD); d.text((540,170),s,font=F,fill=INK,anchor="mm")
    if on:
        s=[a for a in p["subs"] if a[0]<=t+1e-6][-1][1]; g=s[0]=="*"; ls=wrap(s.strip("*")); panel(d,(140,1438,940,1645),GOLD if g else (255,255,255))
        fs=[fit(l,"Black",96 if len(ls)==1 else 72,740) for l in ls]
        for i,(l,F) in enumerate(zip(ls,fs)): d.text((540,1541+(i-(len(ls)-1)/2)*84),l,font=F,fill=INK,anchor="mm")
    return im
def pops(p,dur):
    N=int(dur*48000); a=np.zeros(N); t=np.arange(int(.14*48000))/48000; s=np.sin(2*np.pi*(520*t+1500*t*t))*np.exp(-t/.035)*np.minimum(1,t/.003)
    for c in p["counts"][1:]: i=int(c*48000); a[i:i+len(s)]+=s[:N-i]*.35
    f=tempfile.mktemp(".wav"); import wave; w=wave.open(f,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((a*32767).astype(np.int16).tobytes()); w.close(); return f
def part(p,a,b,out,total):
    cv2.setNumThreads(1); on=scan(p); c=cv2.VideoCapture(p["source"]); c.set(cv2.CAP_PROP_POS_FRAMES,a)
    e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","fast","-crf","15","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    for i in range(a,b):
        if i<len(on): im=comp(p,c.read()[1],i/30,on[i])
        else: im=logo((i-len(on))/30,p["logo_lines"],p.get("logo_file","logo_black.png"))
        e.stdin.write(np.asarray(im).tobytes())
    e.stdin.close(); sys.exit(e.wait())
if __name__=="__main__":
    m,pl=sys.argv[1:3]; p=json.load(open(pl,encoding="utf-8"))
    if m=="part": part(p,int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],0)
    on=scan(p); n=len(on)
    if m=="board":
        T=[.7,1.7,3.6,6.0,8.8,11.9,15.2,19.0,24.3]; B=Image.new("RGB",(5*320+20,2*580+20),(12,12,12)); c=cv2.VideoCapture(p["source"])
        for i,t in enumerate(T+[None]):
            if t is None: im=logo(1.5,p["logo_lines"])
            else: c.set(cv2.CAP_PROP_POS_FRAMES,int(t*30)); im=comp(p,c.read()[1],t,on[int(t*30)])
            B.paste(im.resize((300,533),Image.LANCZOS),(20+i%5*320,20+i//5*580))
        B.save(sys.argv[3],quality=92)
    if m=="render":
        lim=float(sys.argv[4]) if len(sys.argv)>4 else n/30+p["tail"]; N=int(lim*30); k=min(4,os.cpu_count()); E=[N*i//k for i in range(k+1)]; T=tempfile.mkdtemp()
        q=[subprocess.Popen([sys.executable,__file__,"part",pl,str(E[i]),str(E[i+1]),f"{T}/{i}.mp4"]) for i in range(k)]
        if any([z.wait() for z in q]): sys.exit("рендер не удался")
        open(T+"/l","w").write("".join(f"file {i}.mp4\n" for i in range(k)))
        subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",T+"/l","-i",p["source"],"-i",pops(p,lim),"-filter_complex",f"[1:a]aresample=48000,afade=t=out:st={n/30-.15}:d=0.15,apad[a];[a][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[o]","-map","0:v","-map","[o]","-ar","48000","-c:v","libx264","-preset","medium","-crf","19","-maxrate","14M","-bufsize","28M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-t",str(lim),"-movflags","+faststart",sys.argv[3]],check=True); print("видео ->",sys.argv[3])
