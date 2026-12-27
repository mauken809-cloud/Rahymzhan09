"""python3 oblozhka.py КАДР.png ВЫХОД.jpg"""
import sys,os
from PIL import Image,ImageDraw,ImageFont
F=os.path.dirname(os.path.abspath(__file__))+"/../../.claude/skills/montazh-pro/fonts/Montserrat-Black.ttf"
im=Image.open(sys.argv[1]).convert("RGB").resize((1080,1920),Image.LANCZOS); d=ImageDraw.Draw(im)
for t,y,s,c in (("НАНҒА",1130,170,"#FFD60A"),("ЖІБЕРІП ЕДІМ...",1280,108,"white"),("STREET.KING",1410,72,"#E8B04B")):
    d.text((540,y),t,font=ImageFont.truetype(F,s),fill=c,stroke_width=12,stroke_fill="black",anchor="mm")
im.save(sys.argv[2],quality=92)
