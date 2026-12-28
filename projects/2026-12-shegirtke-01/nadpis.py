"""Правка надписей: python3 nadpis.py ПАПКА — 3_i.mp4→3.mp4 (лишняя вывеска закрашена), 4_i.mp4→4.mp4 (STREET.KING на пакете), 8_i.mp4→8.mp4."""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
K=sys.argv[1]; W,H,Z=512,896,4
F=os.path.dirname(os.path.abspath(__file__))+"/../../.claude/skills/montazh-pro/fonts/Montserrat-Black.ttf"
def poly(p,ox,oy):
    m=Image.new("L",(W*Z,H*Z),0); ImageDraw.Draw(m).polygon([(x+ox*Z,y+oy*Z) for x,y in p],fill=255)
    return m.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))
sign=poly([(115,5),(225,5),(530,320),(520,470),(455,465),(115,205)],50,0)
bag=poly([(60,400),(450,295),(475,385),(500,505),(270,519),(70,500)],342,520)
t=Image.new("L",(W*Z,H*Z),0); ImageDraw.Draw(t).text((408*Z,621*Z),"STREET.KING",font=ImageFont.truetype(F,50),fill=255,anchor="mm")
t=t.rotate(16.5,Image.BICUBIC,center=(408*Z,621*Z)).resize((W,H),Image.LANCZOS)
def run(a,b,layers):
    v=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",a,"-f","rawvideo","-pix_fmt","rgb24","-"]),np.uint8).reshape(-1,H,W,3).astype(np.float32)
    for m,c in layers:
        m=np.asarray(m,np.float32)[...,None]/255; v=v*(1-m)+m*np.array(c,np.float32)
    subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-crf","12","-pix_fmt","yuv420p",b],input=v.clip(0,255).astype(np.uint8).tobytes(),check=True)
run(f"{K}/3_i.mp4",f"{K}/3.mp4",[(sign,(4,3,3))]); run(f"{K}/4_i.mp4",f"{K}/4.mp4",[(bag,(4,4,6)),(t,(232,176,75))])
# кадр 8: камера наезжает, поэтому место надписи ищем по жёлтым буквам в каждом кадре и сглаживаем
v=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",f"{K}/8_i.mp4","-f","rawvideo","-pix_fmt","rgb24","-"]),np.uint8).reshape(-1,H,W,3).copy(); B=[]
q=[254,652,320,693]
for f in v:  # окно идёт за надписью от кадра к кадру
    X0,Y0,X1,Y1=[int(z) for z in (q[0]-7,q[1]-7,q[2]+8,q[3]+8)]; r=f[Y0:Y1,X0:X1].astype(int)
    m=(r[...,0]>120)&(r[...,1]>95)&(r[...,0]-r[...,2]>80); ys,xs=np.nonzero(m)
    q=[np.percentile(xs,1)+X0,np.percentile(ys,1)+Y0,np.percentile(xs,99)+X0,np.percentile(ys,99)+Y0]; B.append(q)
B=np.array(B); i=np.arange(len(B)); print(B[::10].round())
P=np.stack([np.polyval(np.polyfit(i,B[:,c],4),i) for c in range(4)],1); print("ошибка",np.abs(P-B).max(0).round(1))
for n,f in enumerate(v):  # меняем только верхнюю строку, KING модель написала верно
    x0,y0,x1,y1=P[n]; Q=4; h=y1-y0; w=x1-x0; im=Image.fromarray(f)
    row=f[int(y0)-9:int(y0)-6].astype(np.float32).mean(0); row=np.stack([np.convolve(row[:,c],np.ones(9)/9,"same") for c in range(3)],1)
    bg=Image.fromarray(np.repeat(row[None],H,0).clip(0,255).astype(np.uint8))
    sl=-.06*w  # строка чуть поднимается вправо
    m=Image.new("L",(W*Q,H*Q),0); ImageDraw.Draw(m).polygon([(a*Q,b*Q) for a,b in ((x0-3,y0+1),(x1+8,y0-5),(x1+8,y0+.44*h+sl/2),(x0-3,y0+.50*h+1))],fill=255)
    im.paste(bg,(0,0),m.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8)))
    t=Image.new("L",(W*Q,H*Q),0); cx,cy=(x0+x1)/2*Q,(y0+.27*h)*Q; ft=ImageFont.truetype(F,int(w*Q*.232)); ImageDraw.Draw(t).text((cx,cy),"STREET",font=ft,fill=255,anchor="mm"); t=t.rotate(3,Image.BICUBIC,center=(cx,cy))
    im.paste((236,214,30),(0,0,W,H),t.resize((W,H),Image.LANCZOS)); v[n]=np.asarray(im)
subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-crf","12","-pix_fmt","yuv420p",f"{K}/8.mp4"],input=v.tobytes(),check=True)
