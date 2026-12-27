"""Раскадровка: python3 board.py ПАПКА_КАДРОВ ВЫХОД.jpg"""
import sys,json,os
from PIL import Image,ImageDraw,ImageFont
K,out=sys.argv[1:3]; H=os.path.dirname(os.path.abspath(__file__)); RT=H+"/../.."
import glob
fp=[f for f in glob.glob(RT+"/.claude/skills/**/*.ttf",recursive=True)]
bold=next((f for f in fp if "Montserrat" in f and ("Bold" in f or "Black" in f)),fp[0]); F=lambda s:ImageFont.truetype(bold,s)
LOGO=RT+"/.claude/skills/street-king-reels/assets/logo_black.png"
note={"1":"Нан таусылды","2":"«Тек нан!»","3":"Дүкеннің жарығы","4":"Жаңа образ, бит","5":"Ашу","6":"Панчлайн","7":"Тәпішкемен қуу","8":"Екеуі де киінді","F":"Логотип, мекенжай"}
def wrap(d,t,f,w):
    L=[""]
    for x in t.split():
        if d.textlength((L[-1]+" "+x).strip(),font=f)<=w: L[-1]=(L[-1]+" "+x).strip()
        else: L.append(x)
    return L
P=json.load(open(H+"/plan.json")); w,h=432,768; pad=24; top=70
C=Image.new("RGB",(5*(w+pad)+pad,2*(h+top+pad)+pad),"#0d0d0d"); d=ImageDraw.Draw(C)
for i,s in enumerate(P):
    x=pad+(i%5)*(w+pad); y=pad+(i//5)*(h+top+pad)
    im=Image.open(LOGO if s["k"]=="F" else f"{K}/{s['k']}.png").convert("RGB").resize((w,h),Image.LANCZOS); C.paste(im,(x,y+top))
    d.text((x,y+4),f"{i+1}. {note[s['k']]}",font=F(24),fill="#E8B04B"); d.text((x,y+36),f"{s['t0']:.1f}–{s['t0']+s['d']:.1f} с",font=F(20),fill="#aaa")
    t=(s["text"] if s["k"]!="F" else "") or {"4":"STREET.KING","F":"Шәкәрім 1, Семей  @street.king.semey"}[s["k"]]
    f=F(30); L=wrap(d,t,f,w-50); yy=y+top+h-60-40*len(L)
    for l in L: d.text((x+w/2,yy),l,font=f,fill="white" if s["who"]!="A" else "#FFD60A",stroke_width=4,stroke_fill="black",anchor="ma"); yy+=40
C.save(out,quality=90)
